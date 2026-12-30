//! ISV Perihelion in Bevy: LODs, iris thrusters, turrets tracking two drones, walkable hangar, corridors, lifts and crew cabins.
//! Drag = orbit, wheel = zoom, W/S = throttle, F = walk inside (WASD, mouse, Shift; E/Q in a lift). Bow points along -Z (Bevy forward), 1 unit = 1 m.
mod gates;
mod hangar;
mod interior;
mod mipmaps;
mod rooms;
mod thrusters;
mod turrets;
mod walk;

use bevy::{
    camera::visibility::VisibilityRange,
    core_pipeline::tonemapping::Tonemapping,
    input::mouse::{AccumulatedMouseMotion, AccumulatedMouseScroll},
    light::CascadeShadowConfigBuilder,
    post_process::bloom::Bloom,
    prelude::*,
    render::view::screenshot::{Screenshot, save_to_disk},
};

/// (file, visible from, visible to) in metres from the ship's centre.
const LODS: [(&str, f32, f32); 3] = [
    ("ships/perihelion_lod0.glb", 0.0, 2_500.0),
    ("ships/perihelion_lod1.glb", 2_500.0, 7_000.0),
    ("ships/perihelion_lod2.glb", 7_000.0, 80_000.0),
];

#[derive(Component)]
struct Ship;

#[derive(Component)]
struct ShipLod(VisibilityRange);

#[derive(Component)]
struct Drone(f32);

#[derive(Component)]
struct Orbit {
    yaw: f32,
    pitch: f32,
    distance: f32,
    focus: Vec3,
}

fn main() {
    App::new()
        .add_plugins((DefaultPlugins, mipmaps::MipmapPlugin, thrusters::ThrusterPlugin, turrets::TurretPlugin, hangar::HangarPlugin, interior::InteriorPlugin, gates::GatePlugin, rooms::RoomPlugin, walk::WalkPlugin))
        .insert_resource(ClearColor(Color::srgb(0.004, 0.006, 0.012)))
        .add_systems(Startup, setup)
        .add_systems(Update, (apply_lod_ranges, fly_drones, orbit_camera.run_if(walk::not_walking), screenshot))
        .run();
}

fn setup(
    mut commands: Commands,
    assets: Res<AssetServer>,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
) {
    commands
        .spawn((Ship, Transform::default(), Visibility::default()))
        .with_children(|ship| {
            for (path, from, to) in LODS {
                let fade = |d: f32| if d == 0.0 { 0.0..0.0 } else { d * 0.95..d };
                ship.spawn((
                    WorldAssetRoot(assets.load(GltfAssetLabel::Scene(0).from_asset(path))),
                    ShipLod(VisibilityRange {
                        start_margin: fade(from),
                        end_margin: fade(to),
                        use_aabb: false,
                    }),
                ));
            }
            hangar::spawn(ship, &assets);
            interior::spawn(ship, &assets);
        });

    // SHOT="yaw,pitch,distance,throttle,file.png" renders one frame to disk and quits
    let shot = std::env::var("SHOT").unwrap_or_default();
    let v: Vec<f32> = shot.split(',').filter_map(|s| s.parse().ok()).collect();
    let get = |i: usize, d: f32| v.get(i).copied().unwrap_or(d);
    // LOOK="x,y,z" moves the point the camera orbits
    let look: Vec<f32> = std::env::var("LOOK").unwrap_or_default().split(',').filter_map(|s| s.parse().ok()).collect();
    let focus = if look.len() == 3 { Vec3::from_slice(&look) } else { Vec3::ZERO };
    commands.insert_resource(thrusters::Throttle(get(3, 0.7)));
    commands.spawn((
        Camera3d::default(),
        // The default far plane is 1000 m, which would clip a ship this size.
        Projection::from(PerspectiveProjection { near: 0.5, far: 100_000.0, ..default() }),
        Tonemapping::TonyMcMapface,
        Bloom::NATURAL,
        Transform::default(),
        Orbit { yaw: get(0, 2.55), pitch: get(1, 0.28), distance: get(2, 900.0), focus },
    ));

    // Key sun + dim blue fill
    commands.spawn((
        DirectionalLight { illuminance: 9_000.0, shadow_maps_enabled: true, color: Color::srgb(1.0, 0.95, 0.88), ..default() },
        CascadeShadowConfigBuilder { num_cascades: 4, first_cascade_far_bound: 250.0, maximum_distance: 3_000.0, ..default() }.build(),
        Transform::from_xyz(0.6, 0.75, -0.35).looking_at(Vec3::ZERO, Vec3::Y),
    ));
    commands.spawn((
        hangar::SpaceFill,
        DirectionalLight { illuminance: 1_100.0, color: Color::srgb(0.45, 0.6, 1.0), ..default() },
        Transform::from_xyz(-0.7, -0.35, 0.5).looking_at(Vec3::ZERO, Vec3::Y),
    ));

    // Two target drones for the turrets to track
    let body = meshes.add(Sphere::new(5.0));
    let red = materials.add(StandardMaterial { base_color: Color::BLACK, emissive: LinearRgba::rgb(9.0, 0.6, 0.3), ..default() });
    for phase in [0.6, 3.6] {
        commands.spawn((Drone(phase), turrets::TurretTarget, Mesh3d(body.clone()), MeshMaterial3d(red.clone()), Transform::default()));
    }

    // Stars
    let mesh = meshes.add(Sphere::new(1.0).mesh().ico(1).unwrap());
    let mat = materials.add(StandardMaterial { base_color: Color::WHITE, unlit: true, ..default() });
    for i in 0..1200 {
        let (a, b) = (i as f32 * 2.399_963, 1.0 - 2.0 * (i as f32 + 0.5) / 1200.0);
        let jitter = ((i * 7919) % 101) as f32 / 101.0;
        let r = (1.0 - b * b).sqrt();
        let dir = Vec3::new(r * (a + jitter).cos(), b, r * (a + jitter).sin());
        commands.spawn((
            Mesh3d(mesh.clone()),
            MeshMaterial3d(mat.clone()),
            Transform::from_translation(dir * 60_000.0).with_scale(Vec3::splat(18.0 + 45.0 * jitter * jitter)),
        ));
    }
}

/// glTF has no visibility ranges, so tag every mesh as its LOD finishes loading.
fn apply_lod_ranges(
    mut commands: Commands,
    new: Query<Entity, Added<Mesh3d>>,
    parents: Query<&ChildOf>,
    lods: Query<&ShipLod>,
) {
    for e in &new {
        if let Some(lod) = parents.iter_ancestors(e).find_map(|a| lods.get(a).ok()) {
            commands.entity(e).insert(lod.0.clone());
        }
    }
}

fn fly_drones(time: Res<Time>, mut drones: Query<(&mut Transform, &Drone)>) {
    for (mut transform, Drone(phase)) in &mut drones {
        let a = time.elapsed_secs() * 0.12 + phase;
        transform.translation = Vec3::new(420.0 * a.cos(), 130.0 * (a * 1.7 + phase).sin() + 60.0, 640.0 * a.sin());
    }
}

fn orbit_camera(
    mut cam: Single<(&mut Transform, &mut Orbit)>,
    buttons: Res<ButtonInput<MouseButton>>,
    motion: Res<AccumulatedMouseMotion>,
    scroll: Res<AccumulatedMouseScroll>,
) {
    let (transform, orbit) = &mut *cam;
    if buttons.pressed(MouseButton::Left) {
        orbit.yaw -= motion.delta.x * 0.005;
        orbit.pitch = (orbit.pitch + motion.delta.y * 0.005).clamp(-1.5, 1.5);
    }
    orbit.distance = (orbit.distance * (1.0 - scroll.delta.y.clamp(-3.0, 3.0) * 0.1)).clamp(20.0, 40_000.0);
    let rot = Quat::from_euler(EulerRot::YXZ, orbit.yaw, -orbit.pitch, 0.0);
    **transform = Transform::from_translation(orbit.focus + rot * Vec3::Z * orbit.distance).looking_at(orbit.focus, Vec3::Y);
}

fn screenshot(mut commands: Commands, mut frame: Local<u32>, meshes: Query<(), (With<Mesh3d>, With<VisibilityRange>)>, mut exit: MessageWriter<AppExit>) {
    let Ok(shot) = std::env::var("SHOT") else { return };
    if meshes.is_empty() { return }
    *frame += 1; // give shaders time to compile
    if *frame == 70 {
        info!("{} ship mesh primitives loaded", meshes.iter().count());
        let path = shot.split(',').next_back().unwrap().to_string();
        commands.spawn(Screenshot::primary_window()).observe(save_to_disk(path));
    }
    if *frame == 80 { exit.write(AppExit::Success); }
}
