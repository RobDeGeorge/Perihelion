//! Two kinds of thruster. The five bells of the engineering block hold 18 fixed engines, whose light follows the
//! throttle. The two nacelles have camera-style iris nozzles. Each of those has 14 leaves named `Iris_<thruster>_<nn>`, each with its
//! origin on its hinge. Turning a leaf about its local Z swings it into the opening.
//! Set `Throttle` (0 = shut, 1 = wide open) from your own flight code.
use bevy::{gltf::GltfMaterialName, prelude::*};

/// Leaf angle at which the iris is almost closed (opening 0.07 of the bell radius).
const CLOSED: f32 = 0.757;
/// How fast the real opening follows the throttle, per second.
const RESPONSE: f32 = 2.5;

#[derive(Resource)]
pub struct Throttle(pub f32);

/// Actual opening, which lags behind the throttle. 0 = shut, 1 = open.
#[derive(Resource, Default)]
struct Opening(Option<f32>);

#[derive(Component)]
struct IrisLeaf { rest: Quat }

/// A light behind one bell. Holds its full-thrust intensity in lumens.
#[derive(Component)]
pub struct ThrusterLight(f32);

/// Glowing material, its full-thrust emissive colour, and how much of it is left at zero throttle.
#[derive(Component)]
struct CoreGlow(LinearRgba, f32);

pub struct ThrusterPlugin;

impl Plugin for ThrusterPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(Throttle(0.7))
            .init_resource::<Opening>()
            .add_systems(Update, (find_parts, throttle_keys.run_if(crate::walk::not_walking), drive).chain());
    }
}

fn find_parts(
    mut commands: Commands,
    names: Query<(Entity, &Name, &Transform), Added<Name>>,
    cores: Query<(Entity, &GltfMaterialName, &MeshMaterial3d<StandardMaterial>), Added<GltfMaterialName>>,
    materials: Res<Assets<StandardMaterial>>,
    mut lit: Local<bevy::platform::collections::HashSet<String>>,
) {
    for (entity, name, transform) in &names {
        // Mesh primitives under a leaf repeat its name with a suffix, so only take the ones with a hinge offset.
        if name.starts_with("Iris_") && transform.translation != Vec3::ZERO {
            commands.entity(entity).insert(IrisLeaf { rest: transform.rotation });
        } else if name.starts_with("Socket_Thruster_") && lit.insert(name.to_string()) {
            // The LODs share socket names, so each thruster gets one light
            let full = if name.contains("Main") { 3.5e8 } else { 1.2e8 };
            commands.entity(entity).with_child((
                ThrusterLight(full),
                PointLight { color: Color::srgb(0.4, 0.68, 1.0), intensity: full, range: 220.0, radius: 8.0, ..default() },
                Transform::from_xyz(0.0, 0.0, 14.0),
            ));
        }
    }
    for (entity, name, material) in &cores {
        // The irises close over their cores. The jets and the gas in the open bells go out.
        let idle = match name.0.as_str() { "EngineCore" => 0.25, "JetCore" | "EngineGlow" => 0.0, _ => continue };
        if let Some(m) = materials.get(&material.0) {
            commands.entity(entity).insert(CoreGlow(m.emissive, idle));
        }
    }
}

fn throttle_keys(keys: Res<ButtonInput<KeyCode>>, time: Res<Time>, mut throttle: ResMut<Throttle>) {
    let change = keys.pressed(KeyCode::KeyW) as i8 - keys.pressed(KeyCode::KeyS) as i8;
    throttle.0 = (throttle.0 + change as f32 * 0.6 * time.delta_secs()).clamp(0.0, 1.0);
}

fn drive(
    time: Res<Time>,
    throttle: Res<Throttle>,
    mut opening: ResMut<Opening>,
    mut leaves: Query<(&mut Transform, &IrisLeaf)>,
    mut lights: Query<(&mut PointLight, &ThrusterLight)>,
    cores: Query<(&MeshMaterial3d<StandardMaterial>, &CoreGlow)>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    let current = opening.0.unwrap_or(throttle.0);
    let open = current + (throttle.0 - current) * (1.0 - (-RESPONSE * time.delta_secs()).exp());
    opening.0 = Some(open);
    let angle = CLOSED * (1.0 - open);
    for (mut transform, leaf) in &mut leaves {
        transform.rotation = leaf.rest * Quat::from_rotation_z(-angle);
    }
    for (mut light, full) in &mut lights {
        light.intensity = full.0 * open * open;
    }
    for (material, full) in &cores {
        if let Some(mut m) = materials.get_mut(&material.0) {
            m.emissive = full.0 * (full.1 + (1.0 - full.1) * open);
            if m.alpha_mode == AlphaMode::Blend { m.base_color.set_alpha(open.sqrt()); }
        }
    }
}
