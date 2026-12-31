//! Hangar interior: loads the detailed model over the shell, lights it, opens doors, runs the cranes.
//! The interior shares the ship's origin, so it is spawned as a plain child of the ship.
use crate::walk::{WalkCollider, Walker};
use bevy::prelude::*;

/// Hangar centre in ship space.
const CENTRE: Vec3 = Vec3::new(0.0, -50.0, -217.0);
/// Beyond this distance the shell's simple stand-in is shown instead.
const SHOW_WITHIN: f32 = 900.0;
const DOOR_TRAVEL: f32 = 0.76;
const DOOR_OPENS_AT: f32 = 3.5;

#[derive(Component)]
pub struct HangarInterior;

/// Put this on shadowless lights that belong outside. They would shine straight through the hull,
/// so they are switched off while the camera is inside the ship.
#[derive(Component)]
pub struct SpaceFill;

/// The shell's low-detail hangar contents, one per LOD.
#[derive(Component)]
struct StandIn;

/// A lamp of a hall, with its full strength in lumens. Shadowless too: interior.rs lights it only near its own hall.
#[derive(Component)]
pub struct HallLight(pub f32);

#[derive(Component)]
struct Door { shut: Vec3, open: f32 }

#[derive(Component)]
struct Crane { rest: Vec3, phase: f32, trolley: bool }

pub struct HangarPlugin;

impl Plugin for HangarPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Update, (find_parts, swap_detail, block_space_light, doors, cranes));
    }
}

/// Spawn the interior and its collision mesh under the ship.
pub fn spawn(ship: &mut ChildSpawnerCommands, assets: &AssetServer) {
    let scene = |file: &'static str| WorldAssetRoot(assets.load(GltfAssetLabel::Scene(0).from_asset(file)));
    ship.spawn((HangarInterior, scene("ships/interior_hangar.glb"), Visibility::Hidden));
    ship.spawn((WalkCollider, scene("ships/interior_hangar_collider.glb"), Visibility::Hidden));
}

fn find_parts(mut commands: Commands, names: Query<(Entity, &Name, &Transform), Added<Name>>, meshes: Query<(), With<Mesh3d>>) {
    for (entity, name, transform) in &names {
        // Nodes only: the mesh primitives below a node repeat its name
        if meshes.contains(entity) { continue }
        let rest = transform.translation;
        if name.as_str() == "HangarDressing" {
            commands.entity(entity).insert(StandIn);
        } else if name.starts_with("Door_") {
            commands.entity(entity).insert(Door { shut: rest, open: 0.0 });
        } else if name.starts_with("CraneTrolley_") {
            commands.entity(entity).insert(Crane { rest, phase: 0.0, trolley: true });
        } else if name.starts_with("Crane_") {
            commands.entity(entity).insert(Crane { rest, phase: if name.ends_with('A') { 0.0 } else { 2.1 }, trolley: false });
        } else if let Some(kind) = name.strip_prefix("Socket_Light_") {
            let warm = Color::srgb(1.0, 0.9, 0.77);
            let (intensity, range, color) = match kind.split('_').next() {
                Some("Bay" | "Store") => (8.0e6, 48.0, warm),
                Some("Sun") => (2.2e7, 80.0, Color::srgb(1.0, 0.95, 0.85)), // the garden
                Some("Hall") => (2.6e7, 75.0, warm), // the reactor hall, 64 m high
                Some("Core") => (2.6e7, 70.0, Color::srgb(0.16, 0.45, 1.0)), // the reactor
                Some("Hot") => (1.6e6, 26.0, Color::srgb(1.0, 0.45, 0.15)), // glowing steel in the fabrication hall
                Some("Night") => (2.6e6, 40.0, Color::srgb(0.55, 0.70, 1.0)), // the observatory
                Some("Cold") => (9.0e6, 46.0, Color::srgb(0.78, 0.90, 1.0)), // the cold store
                Some("Water") => (7.0e6, 40.0, Color::srgb(0.35, 0.85, 0.95)), // inside the water tanks
                Some("Soft") => (3.0e6, 40.0, warm), // 6 to 10 m over a floor
                Some("Work") => (1.4e6, 30.0, warm), // 4 to 6 m
                Some("Room") => (4.5e5, 20.0, warm),
                Some("Niche") => (1.2e5, 8.0, warm), // refuges and other small places
                _ => (1.6e5, 18.0, warm), // control room, kept dim so the bays read through the glass
            };
            commands.entity(entity).with_child((HallLight(intensity), PointLight { color, intensity, range, radius: 0.4, ..default() }));
        }
    }
}

fn swap_detail(
    camera: Single<&GlobalTransform, With<Camera3d>>,
    mut interior: Single<(&mut Visibility, &GlobalTransform, &Children), With<HangarInterior>>,
    mut stand_ins: Query<&mut Visibility, (With<StandIn>, Without<HangarInterior>)>,
) {
    let (visibility, transform, children) = &mut *interior;
    let near = !children.is_empty() && camera.translation().distance(transform.transform_point(CENTRE)) < SHOW_WITHIN;
    visibility.set_if_neq(if near { Visibility::Inherited } else { Visibility::Hidden });
    for mut v in &mut stand_ins {
        v.set_if_neq(if near { Visibility::Hidden } else { Visibility::Inherited });
    }
}

/// True for points in the hangar itself, in ship space.
pub fn contains(p: Vec3) -> bool {
    let p = p - CENTRE;
    p.x.abs() < 46.0 && p.y.abs() < 13.0 && p.z.abs() < 31.2
}

fn block_space_light(
    camera: Single<&GlobalTransform, With<Camera3d>>,
    interior: Option<Single<&GlobalTransform, With<HangarInterior>>>,
    walkers: Query<(), With<Walker>>,
    mut fills: Query<&mut Visibility, With<SpaceFill>>,
) {
    let inside = !walkers.is_empty() || interior.is_some_and(|i| contains(i.affine().inverse().transform_point3(camera.translation())));
    for mut v in &mut fills { v.set_if_neq(if inside { Visibility::Hidden } else { Visibility::Inherited }); }
}

fn doors(time: Res<Time>, camera: Single<&GlobalTransform, With<Camera3d>>, mut doors: Query<(&mut Transform, &GlobalTransform, &mut Door)>) {
    for (mut transform, global, mut door) in &mut doors {
        let d = global.translation() - camera.translation();
        let near = d.xz().length() < DOOR_OPENS_AT && d.y.abs() < 3.0;
        door.open = (door.open + if near { 1.8 } else { -1.2 } * time.delta_secs()).clamp(0.0, 1.0);
        let t = door.open * door.open * (3.0 - 2.0 * door.open);
        // each leaf slides along its own local +Z, away from the middle
        let translation = door.shut + transform.rotation * Vec3::Z * DOOR_TRAVEL * t;
        if transform.translation != translation { transform.translation = translation }
    }
}

fn cranes(time: Res<Time>, mut cranes: Query<(&mut Transform, &Crane)>) {
    for (mut transform, crane) in &mut cranes {
        let t = time.elapsed_secs() * 0.09 + crane.phase;
        // ease in and out with a pause at each end
        let s = (t.sin() * 1.6).clamp(-1.0, 1.0);
        transform.translation = crane.rest + if crane.trolley { Vec3::X * 7.0 * (t * 0.6).cos() } else { Vec3::Z * 13.0 * s };
    }
}
