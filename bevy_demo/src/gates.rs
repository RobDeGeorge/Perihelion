//! Pressure doors of the big halls. Two leaves close every doorway; they slide into the wall as you walk up and shut again behind you.
//! All of them are in one small model, `interior_gates.glb`: `Gate_<number>_<A|B>`, each leaf with `slide`, `width` and `height` in its extras. source/build_gates.py makes it.
use crate::walk::{DynamicSolids, Solid, WalkSet, Walker};
use bevy::{gltf::GltfExtras, prelude::*, world_serialization::WorldAssetRoot};
use serde_json::Value;

const OPENS_AT: f32 = 3.4;

/// A leaf stands with its lower inner corner at `shut` and slides along its own X.
#[derive(Component)]
struct Leaf { shut: Vec3, slide: f32, width: f32, height: f32, open: f32 }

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
        commands.entity(entity).insert(Leaf { shut: transform.translation, slide: number("slide"), width: number("width"), height: number("height"), open: 0.0 });
    }
}

fn gates(time: Res<Time>, walker: Option<Single<&Walker>>, mut solids: ResMut<DynamicSolids>, mut leaves: Query<(&mut Transform, &mut Leaf)>) {
    let Some(walker) = walker else { return };
    for (mut transform, mut leaf) in &mut leaves {
        let d = walker.feet - leaf.shut;
        let near = d.xz().length() < OPENS_AT && d.y.abs() < 1.5;
        let open = (leaf.open + if near { 1.6 } else { -1.1 } * time.delta_secs().min(0.05)).clamp(0.0, 1.0);
        if open != leaf.open {
            leaf.open = open;
            transform.translation = leaf.shut + transform.rotation * Vec3::X * leaf.slide * open * open * (3.0 - 2.0 * open);
        }
        if leaf.open < 0.8 {
            let centre = transform.translation + transform.rotation * Vec3::X * leaf.width / 2.0 + Vec3::Y * leaf.height / 2.0;
            solids.boxes.push(Solid { centre, rotation: transform.rotation, half: Vec3::new(leaf.width / 2.0, leaf.height / 2.0, 0.07) });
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
        let [a, b] = [Transform::from_xyz(5.0, 8.0, 0.0), turned].map(|t| app.world_mut().spawn((t, Leaf { shut: t.translation, slide: 0.9, width: 0.95, height: 2.44, open: 0.0 })).id());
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
}
