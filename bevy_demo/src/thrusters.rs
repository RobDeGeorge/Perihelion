//! Two kinds of thruster. The five bells of the engineering block hold 18 fixed engines, whose light follows the
//! throttle. The two main bells close behind their engines with an iris, and the engines light only when it stands
//! wide open. The two nacelles have iris nozzles that follow the throttle. Each iris has 14 leaves named `Iris_<thruster>_<nn>`, each with its
//! origin on its hinge. Turning a leaf about its local Z swings it into the opening.
//! Set `Throttle` (0 = shut, 1 = wide open) from your own flight code.
use bevy::{gltf::GltfMaterialName, prelude::*};

/// Leaf angle at which the iris is almost closed (opening 0.07 of the bell radius).
const CLOSED: f32 = 0.757;
/// How fast the real opening follows the throttle, per second.
const RESPONSE: f32 = 2.5;
/// Opening at which the irises of the main bells stand wide open and the engines before them may light.
const CLEAR: f32 = 0.12;

#[derive(Resource)]
pub struct Throttle(pub f32);

/// Actual opening, which lags behind the throttle. 0 = shut, 1 = open.
#[derive(Resource, Default)]
struct Opening(Option<f32>);

#[derive(Component)]
struct IrisLeaf { rest: Quat, before_engines: bool }

/// A light behind one bell. Holds its full-thrust intensity in lumens, and whether it belongs to the fixed engines.
#[derive(Component)]
pub struct ThrusterLight(f32, bool);

/// Glowing material, its full-thrust emissive colour, and whether it belongs to the fixed engines.
#[derive(Component)]
struct CoreGlow(LinearRgba, bool);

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
            commands.entity(entity).insert(IrisLeaf { rest: transform.rotation, before_engines: name.starts_with("Iris_Main_") });
        } else if name.starts_with("Socket_Thruster_") && lit.insert(name.to_string()) {
            // The LODs share socket names, so each thruster gets one light
            let bell = ["Main", "Lower", "Upper"].iter().any(|k| name.contains(k));
            let full = if name.contains("Main") { 3.5e8 } else { 1.2e8 };
            commands.entity(entity).with_child((
                ThrusterLight(full, bell),
                PointLight { color: Color::srgb(0.4, 0.68, 1.0), intensity: full, range: 220.0, radius: 8.0, ..default() },
                Transform::from_xyz(0.0, 0.0, 14.0),
            ));
        }
    }
    for (entity, name, material) in &cores {
        let engines = match name.0.as_str() { "EngineCore" => false, "JetCore" | "EngineGlow" => true, _ => continue };
        if let Some(m) = materials.get(&material.0) {
            commands.entity(entity).insert(CoreGlow(m.emissive, engines));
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
    let fire = ((open - CLEAR) / (1.0 - CLEAR)).max(0.0);
    for (mut transform, leaf) in &mut leaves {
        transform.rotation = leaf.rest * Quat::from_rotation_z(-CLOSED * (1.0 - if leaf.before_engines { (open / CLEAR).min(1.0) } else { open }));
    }
    for (mut light, full) in &mut lights {
        let on = if full.1 { fire } else { open };
        light.intensity = full.0 * on * on;
    }
    for (material, full) in &cores {
        if let Some(mut m) = materials.get_mut(&material.0) {
            // The nacelle irises close over their cores. The jets and the gas in the bells go out.
            m.emissive = full.0 * if full.1 { fire } else { 0.25 + 0.75 * open };
            if m.alpha_mode == AlphaMode::Blend { m.base_color.set_alpha(fire.sqrt()); }
        }
    }
}
