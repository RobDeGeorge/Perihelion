//! Pressure doors of the big halls. Two leaves close every doorway; they slide into the wall as you walk up and shut again behind you.
//! All of them are in one small model, `interior_gates.glb`: `Gate_<number>_<A|B>`, each leaf with `slide`, `width` and `height` in its extras. source/build_gates.py makes it.
use crate::walk::{DynamicSolids, Solid, WalkSet, Walker};
use bevy::{gltf::GltfExtras, prelude::*, world_serialization::WorldAssetRoot};
use serde_json::Value;

const OPENS_AT: f32 = 3.4;
/// The doors of a lock stand 3.4 m apart, so they open for somebody closer.
const LOCK_OPENS_AT: f32 = 2.2;

/// A leaf stands with its lower inner corner at `shut` and slides along its own X. A leaf in one piece begins at `from` beside that point instead. `lock` is 0, or the number of an air lock: of its two doors
/// (`door` 0 and 1) only the one nearer to you opens, and only while the other is shut. With `swing` a leaf turns about its hinge, the corner at `shut`, by that angle.
#[derive(Component, Default)]
struct Leaf { shut: Vec3, rest: Quat, slide: f32, swing: f32, from: f32, width: f32, height: f32, open: f32, lock: usize, door: usize }

#[derive(Component)]
struct Gates;

pub struct GatePlugin;

impl Plugin for GatePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Update, (load, find_leaves)).add_systems(Update, gates.after(crate::interior::lift_doors).before(WalkSet));
    }
}

/// Nobody sees the doors before walking inside, so they load then.
fn load(mut commands: Commands, assets: Res<AssetServer>, walker: Query<(), With<Walker>>, there: Query<(), With<Gates>>) {
    if !walker.is_empty() && there.is_empty() {
        commands.spawn((Gates, WorldAssetRoot(assets.load(GltfAssetLabel::Scene(0).from_asset("ships/interior_gates.glb"))), Transform::default(), Visibility::default()));
    }
}

fn find_leaves(mut commands: Commands, new: Query<(Entity, &Name, &Transform, &GltfExtras), Added<GltfExtras>>) {
    for (entity, name, transform, extras) in &new {
        if !name.starts_with("Gate_") { continue }
        let Ok(x) = serde_json::from_str::<Value>(&extras.value) else { continue };
        let number = |k: &str| x[k].as_f64().unwrap_or_default() as f32;
        commands.entity(entity).insert(Leaf { shut: transform.translation, rest: transform.rotation, slide: number("slide"), swing: number("swing"), from: number("from"), width: number("width"), height: number("height"), open: 0.0, lock: number("lock") as usize, door: number("door") as usize });
    }
}

fn gates(time: Res<Time>, walker: Option<Single<&Walker>>, mut solids: ResMut<DynamicSolids>, mut leaves: Query<(&mut Transform, &mut Leaf)>) {
    let Some(walker) = walker else { return };
    let mut locks = [[(f32::MAX, 0.0f32); 2]; 8];          // of each door: how far you are, how far it is open
    for (_, leaf) in &leaves {
        if leaf.lock > 0 { let door = &mut locks[leaf.lock % 8][leaf.door % 2]; *door = ((walker.feet - leaf.shut).length(), door.1.max(leaf.open)) }
    }
    for (mut transform, mut leaf) in &mut leaves {
        let d = walker.feet - leaf.shut;
        let far = d.xz().length();
        let free = leaf.lock == 0 || {
            let doors = locks[leaf.lock % 8];
            let (mine, other) = (doors[leaf.door % 2], doors[1 - leaf.door % 2]);
            far < LOCK_OPENS_AT && mine.0 <= other.0 && other.1 == 0.0
        };
        let near = free && far < OPENS_AT && d.y.abs() < 1.5;
        let open = (leaf.open + if near { 1.6 } else { -1.1 } * time.delta_secs().min(0.05)).clamp(0.0, 1.0);
        if open != leaf.open {
            leaf.open = open;
            let eased = open * open * (3.0 - 2.0 * open);
            transform.rotation = leaf.rest * Quat::from_rotation_y(leaf.swing * eased);
            transform.translation = leaf.shut + leaf.rest * Vec3::X * leaf.slide * eased;
        }
        if leaf.open < 0.8 {
            let centre = transform.translation + leaf.rest * Vec3::X * (leaf.from + leaf.width / 2.0) + Vec3::Y * leaf.height / 2.0;
            solids.boxes.push(Solid { centre, rotation: leaf.rest, half: Vec3::new(leaf.width / 2.0, leaf.height / 2.0, 0.07) });
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::time::TimeUpdateStrategy;
    use std::time::Duration;

    #[test]
    fn opens_for_a_visitor_and_shuts_behind() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins).insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_millis(16))).init_resource::<DynamicSolids>()
            .add_systems(Update, ((|mut s: ResMut<DynamicSolids>| s.boxes.clear()), gates).chain());
        let turned = Transform::from_xyz(5.0, 8.0, 0.0).with_rotation(Quat::from_rotation_y(std::f32::consts::PI));
        let [a, b] = [Transform::from_xyz(5.0, 8.0, 0.0), turned].map(|t| app.world_mut().spawn((t, Leaf { shut: t.translation, rest: t.rotation, slide: 0.9, width: 0.95, height: 2.44, ..default() })).id());
        let me = app.world_mut().spawn(Walker { feet: Vec3::new(5.0, 8.0, 9.0), yaw: 0.0, pitch: 0.0 }).id();
        let x = |app: &App, e| app.world().get::<Transform>(e).unwrap().translation.x;
        for (z, y, open) in [(9.0, 8.0, false), (3.0, 8.0, true), (0.0, 8.0, true), (-3.0, 8.0, true), (-9.0, 8.0, false), (1.0, 4.0, false)] {
            app.world_mut().get_mut::<Walker>(me).unwrap().feet = Vec3::new(5.0, y, z);
            for _ in 0..90 { app.update(); }
            let out = if open { 0.9 } else { 0.0 };
            assert!((x(&app, a) - 5.0 - out).abs() < 1e-4 && (x(&app, b) - 5.0 + out).abs() < 1e-4, "at z {z}");
            assert_eq!(app.world().resource::<DynamicSolids>().boxes.is_empty(), open);
        }
    }

    #[test]
    fn a_hinged_door_swings_out_and_back() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins).insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_millis(16))).init_resource::<DynamicSolids>()
            .add_systems(Update, ((|mut s: ResMut<DynamicSolids>| s.boxes.clear()), gates).chain());
        let rest = Quat::from_rotation_y(0.7);
        let leaf = app.world_mut().spawn((Transform::from_rotation(rest), Leaf { rest, swing: 1.75, width: 1.15, height: 2.16, ..default() })).id();
        let me = app.world_mut().spawn(Walker { feet: Vec3::Z * 9.0, yaw: 0.0, pitch: 0.0 }).id();
        for (z, angle) in [(9.0, 0.0), (2.0, 1.75), (9.0, 0.0)] {
            app.world_mut().get_mut::<Walker>(me).unwrap().feet.z = z;
            for _ in 0..90 { app.update(); }
            let now = app.world().get::<Transform>(leaf).unwrap();
            assert!(now.rotation.angle_between(rest * Quat::from_rotation_y(angle)) < 1e-3 && now.translation == Vec3::ZERO, "at z {z}");
            assert_eq!(app.world().resource::<DynamicSolids>().boxes.is_empty(), angle != 0.0);
        }
    }

    #[test]
    fn a_lock_never_opens_both_doors() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins).insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_millis(16))).init_resource::<DynamicSolids>()
            .add_systems(Update, ((|mut s: ResMut<DynamicSolids>| s.boxes.clear()), gates).chain());
        let doors = [0.0, 3.4].map(|z| Vec3::new(0.0, 0.0, z)).into_iter().enumerate().map(|(door, shut)| app.world_mut().spawn((Transform::from_translation(shut), Leaf { shut, slide: 0.5, width: 0.57, height: 2.1, lock: 1, door, ..default() })).id()).collect::<Vec<_>>();
        let me = app.world_mut().spawn(Walker { feet: Vec3::new(0.0, 0.0, -4.0), yaw: 0.0, pitch: 0.0 }).id();
        let open = |app: &App, i: usize| app.world().get::<Leaf>(doors[i]).unwrap().open;
        let mut passed = [false; 2];
        for step in 0..1200 {                              // walk through at 0.5 m/s
            app.world_mut().get_mut::<Walker>(me).unwrap().feet.z = -4.0 + step as f32 * 0.01;
            app.update();
            assert!(open(&app, 0) == 0.0 || open(&app, 1) == 0.0, "both open at step {step}");
            for i in 0..2 { passed[i] |= open(&app, i) == 1.0; }
        }
        assert!(passed[0] && passed[1] && open(&app, 1) == 0.0);
    }
}
