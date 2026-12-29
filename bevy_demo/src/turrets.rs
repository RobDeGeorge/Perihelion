//! Turrets that track targets without aiming through their own ship.
//! Put `TurretTarget` on anything they should track. Each gun reports `Turret::aligned` when it bears on its target,
//! and `Turret_<name>_Muzzle_A/B` nodes (forward = -Z) mark where shots leave the barrels.
use bevy::{gltf::GltfExtras, prelude::*};
use std::f32::consts::{PI, TAU};

const YAW_SPEED: f32 = 0.7; // rad/s
const PITCH_SPEED: f32 = 0.5;
const MAX_PITCH: f32 = 85.0 * PI / 180.0;
const RANGE: f32 = 4_000.0;

#[derive(Component)]
pub struct TurretTarget;

/// Lives on each `Turret_<name>_Yaw` node.
#[derive(Component)]
pub struct Turret {
    guns: Entity,
    rest: Quat,
    trunnion: Vec3,
    /// Lowest safe elevation (radians) for every 10 degrees of yaw, measured against the hull at build time.
    arc: Vec<f32>,
    pub yaw: f32,
    pub pitch: f32,
    /// True when the guns point at a target they can hit.
    pub aligned: bool,
}

pub struct TurretPlugin;

impl Plugin for TurretPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Update, (find_turrets, aim_turrets).chain());
    }
}

fn find_turrets(
    mut commands: Commands,
    new: Query<(Entity, &Name, &Transform, &GltfExtras, &Children), Added<GltfExtras>>,
    parts: Query<(&Name, &Transform)>,
) {
    for (entity, name, transform, extras, children) in &new {
        if !(name.starts_with("Turret_") && name.ends_with("_Yaw")) { continue }
        let Some((guns, guns_transform)) = children.iter().find_map(|c| {
            let (name, transform) = parts.get(c).ok()?;
            name.ends_with("_Guns").then_some((c, transform))
        }) else { continue };
        let json: serde_json::Value = serde_json::from_str(&extras.value).unwrap_or_default();
        let arc: Vec<f32> = json["arc"].as_array().into_iter().flatten()
            .filter_map(|v| v.as_f64()).map(|d| (d as f32).to_radians()).collect();
        if arc.is_empty() { warn!("{name} has no firing arc"); continue }
        commands.entity(entity).insert(Turret {
            guns, rest: transform.rotation, trunnion: guns_transform.translation, arc,
            yaw: 0.0, pitch: 0.0, aligned: false,
        });
    }
}

impl Turret {
    /// Lowest safe elevation at this yaw. Uses the worse of the two neighbouring samples.
    fn floor(&self, yaw: f32) -> f32 {
        let n = self.arc.len();
        let i = yaw.rem_euclid(TAU) / TAU * n as f32;
        self.arc[i.floor() as usize % n].max(self.arc[i.ceil() as usize % n])
    }

    /// Yaw and pitch that point the guns at `p`, a point in unrotated turret space.
    fn solve(&self, p: Vec3) -> (f32, f32) {
        let flat = p.x.hypot(p.z) + self.trunnion.z; // trunnion.z is negative: the hinge sits forward of the axis
        ((-p.x).atan2(-p.z), (p.y - self.trunnion.y).atan2(flat))
    }
}

fn aim_turrets(
    time: Res<Time>,
    targets: Query<&GlobalTransform, With<TurretTarget>>,
    parents: Query<&GlobalTransform>,
    mut turrets: Query<(&mut Turret, &mut Transform, &ChildOf)>,
    mut guns: Query<&mut Transform, Without<Turret>>,
) {
    let dt = time.delta_secs();
    for (mut turret, mut transform, parent) in &mut turrets {
        let Ok(parent) = parents.get(parent.parent()) else { continue };
        let base = (*parent * transform.with_rotation(turret.rest)).affine();
        let to_local = base.inverse();
        let here = Vec3::from(base.translation);

        // Nearest target in range that this mount can hit without firing through the ship
        let solution = targets.iter()
            .map(|t| t.translation())
            .filter(|t| t.distance(here) < RANGE)
            .map(|t| (t.distance_squared(here), turret.solve(to_local.transform_point3(t))))
            .filter(|(_, (yaw, pitch))| *pitch >= turret.floor(*yaw) && *pitch <= MAX_PITCH)
            .min_by(|a, b| a.0.total_cmp(&b.0))
            .map(|(_, s)| s);
        let (yaw, pitch) = solution.unwrap_or((0.0, 0.0)); // stow facing the bow (stern for the aft pair)

        let turn = (yaw - turret.yaw + PI).rem_euclid(TAU) - PI;
        turret.yaw += turn.clamp(-YAW_SPEED * dt, YAW_SPEED * dt);
        // While slewing, the guns lift over whatever part of the ship is in the way
        let safe = pitch.max(turret.floor(turret.yaw)).min(MAX_PITCH);
        turret.pitch += (safe - turret.pitch).clamp(-PITCH_SPEED * dt, PITCH_SPEED * dt);
        turret.aligned = solution.is_some() && turn.abs() < 0.01 && (pitch - turret.pitch).abs() < 0.01;

        transform.rotation = turret.rest * Quat::from_rotation_y(turret.yaw);
        if let Ok(mut g) = guns.get_mut(turret.guns) {
            g.rotation = Quat::from_rotation_x(turret.pitch);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn solution_points_barrels_at_target() {
        let trunnion = Vec3::new(0.0, 4.4, -3.2);
        let t = Turret { guns: Entity::PLACEHOLDER, rest: Quat::IDENTITY, trunnion, arc: vec![0.0; 36], yaw: 0.0, pitch: 0.0, aligned: false };
        for p in [Vec3::new(90.0, 60.0, -200.0), Vec3::new(-300.0, 20.0, 150.0), Vec3::new(5.0, 90.0, 40.0)] {
            let (yaw, pitch) = t.solve(p);
            let turn = Quat::from_rotation_y(yaw);
            let hinge = turn * trunnion;
            let barrel = turn * Quat::from_rotation_x(pitch) * Vec3::NEG_Z;
            assert!(barrel.dot((p - hinge).normalize()) > 0.99999, "{p} missed");
        }
    }
}
