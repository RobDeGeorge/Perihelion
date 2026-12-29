//! First-person walking against the collision meshes. F toggles, WASD + mouse, Shift to run.
//! Uses ray casts only, so there is no physics engine to install; swap in your own controller when you have one.
use crate::Orbit;
use bevy::{input::mouse::AccumulatedMouseMotion, prelude::*, window::{CursorGrabMode, CursorOptions}};

/// Put this on the root of any scene the player should stand on and bump into.
#[derive(Component)]
pub struct WalkCollider;

/// Present while the camera is walking. `feet` is in world space.
#[derive(Component)]
pub struct Walker { pub feet: Vec3, pub yaw: f32, pub pitch: f32 }

pub const EYE: f32 = 1.7;
const RADIUS: f32 = 0.35;
const STEP: f32 = 0.45;
/// Hangar player start, facing the pads.
const START: Walker = Walker { feet: Vec3::new(14.0, -60.0, -208.0), yaw: -2.2, pitch: 0.0 };

/// A box that may be turned, in world space.
pub struct Solid { pub centre: Vec3, pub rotation: Quat, pub half: Vec3 }

/// Moving solids (lift cars, shut doors). Refilled every frame.
/// While something underfoot is loading, the walker holds still so nobody falls through it.
#[derive(Resource, Default)]
pub struct DynamicSolids { pub boxes: Vec<Solid>, pub loading: bool, pub room_loading: bool }

#[derive(SystemSet, Debug, Clone, PartialEq, Eq, Hash)]
pub struct WalkSet;

/// Where a ray enters a box: (distance, face normal). None if it misses or starts inside.
fn ray_box(from: Vec3, dir: Vec3, solid: &Solid) -> Option<(f32, Vec3)> {
    let turn = solid.rotation.inverse();
    let (from, dir, lo, hi) = (turn * (from - solid.centre), turn * dir, -solid.half, solid.half);
    let (mut near, mut far, mut normal) = (f32::MIN, f32::MAX, Vec3::ZERO);
    for i in 0..3 {
        if dir[i].abs() < 1e-6 {
            if from[i] < lo[i] || from[i] > hi[i] { return None }
            continue;
        }
        let (a, b) = ((lo[i] - from[i]) / dir[i], (hi[i] - from[i]) / dir[i]);
        if a.min(b) > near { near = a.min(b); normal = Vec3::ZERO; normal[i] = -dir[i].signum(); }
        far = far.min(a.max(b));
    }
    (near >= 0.0 && near <= far).then_some((near, solid.rotation * normal))
}

pub struct WalkPlugin;

impl Plugin for WalkPlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<DynamicSolids>().add_systems(Update, (toggle, walk).chain().in_set(WalkSet));
    }
}

pub fn not_walking(walkers: Query<(), With<Walker>>) -> bool { walkers.is_empty() }

fn toggle(
    mut commands: Commands,
    keys: Res<ButtonInput<KeyCode>>,
    cam: Single<(Entity, Has<Walker>, &mut Projection), With<Orbit>>,
    mut cursor: Single<&mut CursorOptions>,
    mut from_env: Local<bool>,
) {
    // WALK="x,y,z,yaw,pitch" starts on foot (used for screenshots)
    let env = if !std::mem::replace(&mut *from_env, true) { std::env::var("WALK").ok() } else { None };
    if !keys.just_pressed(KeyCode::KeyF) && env.is_none() { return }
    let (entity, walking, mut projection) = cam.into_inner();
    if walking {
        commands.entity(entity).remove::<Walker>();
    } else {
        let v: Vec<f32> = env.iter().flat_map(|s| s.split(',')).filter_map(|s| s.parse().ok()).collect();
        commands.entity(entity).insert(if v.len() == 5 { Walker { feet: Vec3::new(v[0], v[1], v[2]), yaw: v[3], pitch: v[4] } } else { START });
    }
    if let Projection::Perspective(p) = &mut *projection {
        p.near = if walking { 0.5 } else { 0.05 };
        p.fov = if walking { std::f32::consts::FRAC_PI_4 } else { 1.15 };
    }
    cursor.grab_mode = if walking { CursorGrabMode::None } else { CursorGrabMode::Locked };
    cursor.visible = walking;
}

fn walk(
    time: Res<Time>,
    keys: Res<ButtonInput<KeyCode>>,
    motion: Res<AccumulatedMouseMotion>,
    cam: Single<(&mut Transform, &mut Walker)>,
    mut ray_cast: MeshRayCast,
    colliders: Query<(), With<WalkCollider>>,
    solids: Res<DynamicSolids>,
    parents: Query<&ChildOf>,
) {
    let (mut transform, mut w) = cam.into_inner();
    w.yaw -= motion.delta.x * 0.0022;
    w.pitch = (w.pitch - motion.delta.y * 0.0022).clamp(-1.5, 1.5);

    let solid = |e: Entity| parents.iter_ancestors(e).any(|a| colliders.contains(a));
    let settings = MeshRayCastSettings { visibility: RayCastVisibility::Any, filter: &solid, early_exit_test: &|_| true };
    let mut hit = |from: Vec3, dir: Vec3, max: f32| -> Option<(f32, Vec3)> {
        let ray = Ray3d::new(from, Dir3::new(dir).ok()?);
        let fixed = ray_cast.cast_ray(ray, &settings).first().map(|(_, h)| (h.distance, h.normal));
        let moving = solids.boxes.iter().filter_map(|b| ray_box(from, dir, b));
        fixed.into_iter().chain(moving).filter(|h| h.0 <= max).min_by(|a, b| a.0.total_cmp(&b.0))
    };

    let axis = |a, b| keys.pressed(a) as i8 as f32 - keys.pressed(b) as i8 as f32;
    let input = Vec3::new(axis(KeyCode::KeyD, KeyCode::KeyA), 0.0, axis(KeyCode::KeyS, KeyCode::KeyW));
    let speed = if keys.pressed(KeyCode::ShiftLeft) { 6.0 } else { 2.4 };
    if solids.loading || solids.room_loading { *transform = view(&w); return }
    let mut step = Quat::from_rotation_y(w.yaw) * input.normalize_or_zero() * speed * time.delta_secs().min(0.05);
    let before = w.feet;
    // Two passes: stop at the first wall, then slide along it and stop at the second
    for pass in 0..2 {
        let length = step.length();
        if length < 1e-5 { break }
        let dir = step / length;
        let wall = [0.62, 1.5].iter().filter_map(|h| hit(w.feet + Vec3::Y * *h, dir, RADIUS + length)).min_by(|a, b| a.0.total_cmp(&b.0));
        let Some((_, normal)) = wall else { w.feet += step; break };
        let flat = Vec3::new(normal.x, 0.0, normal.z).normalize_or_zero();
        step = if pass == 0 { step - flat * step.dot(flat) } else { Vec3::ZERO };
    }
    // Stand on whatever is below; steps up to STEP high are climbed, otherwise fall
    match hit(w.feet + Vec3::Y * (STEP + 0.5), Vec3::NEG_Y, 60.0) {
        Some((d, _)) => {
            let ground = w.feet.y + STEP + 0.5 - d;
            if ground > w.feet.y + STEP { w.feet = before; } // too high to step onto
            else { w.feet.y = if ground >= w.feet.y - STEP { ground } else { (w.feet.y - 6.0 * time.delta_secs().min(0.05)).max(ground) }; }
        }
        None => {} // collision not loaded yet, or outside it: hold still
    }
    *transform = view(&w);
}

fn view(w: &Walker) -> Transform {
    Transform::from_translation(w.feet + Vec3::Y * EYE).with_rotation(Quat::from_euler(EulerRot::YXZ, w.yaw, w.pitch, 0.0))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn ray_hits_box_from_outside_only() {
        let b = Solid { centre: Vec3::new(0.0, -0.1, 1.0), rotation: Quat::IDENTITY, half: Vec3::new(1.0, 0.1, 1.0) };
        let (d, n) = ray_box(Vec3::new(0.0, 0.95, 1.0), Vec3::NEG_Y, &b).unwrap();
        assert!((d - 0.95).abs() < 1e-5 && n == Vec3::Y);
        assert_eq!(ray_box(Vec3::new(3.0, 0.95, 1.0), Vec3::NEG_Y, &b), None);
        assert_eq!(ray_box(Vec3::new(0.0, -0.1, 1.0), Vec3::NEG_Y, &b), None);
    }

    #[test]
    fn turned_box_is_hit_on_its_own_face() {
        // a door leaf turned 45 degrees: thin along the diagonal
        let b = Solid { centre: Vec3::ZERO, rotation: Quat::from_rotation_y(std::f32::consts::FRAC_PI_4), half: Vec3::new(0.55, 1.2, 0.06) };
        let dir = b.rotation * Vec3::NEG_Z;
        let (d, n) = ray_box(-dir * 2.0, dir, &b).unwrap();
        assert!((d - 1.94).abs() < 1e-4 && n.dot(dir) < -0.999);
    }
}
