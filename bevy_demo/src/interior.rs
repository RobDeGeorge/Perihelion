//! Corridors, stairs and lifts. Sections stream in around someone on foot, the nearest corridor lamps are lit,
//! and the lifts run. All sections share the ship's origin. Assumes the ship is not moving while you walk in it.
use crate::hangar::{HallLight, SpaceFill};
use crate::rooms::InRoom;
use crate::thrusters::ThrusterLight;
use crate::walk::{DynamicSolids, Solid, WalkCollider, WalkSet, Walker};
use bevy::{gltf::{GltfExtras, GltfMaterialName}, post_process::bloom::Bloom, prelude::*};
use serde_json::Value;

const LOAD_WITHIN: f32 = 60.0;
const DROP_BEYOND: f32 = 120.0;
/// Corridor lamps are drawn from this pool, nearest first. Raise it if your hardware allows.
const LAMPS: usize = 14;
const LAMP_LUMENS: f32 = 7.0e4;
const LAMP_REACH: f32 = 12.0;
/// The lamps of a hall are at full strength up to 2 m outside it and fade out over this distance.
const HALL_FADE: f32 = 6.0;
const LIFT_SPEED: f32 = 6.0;
const LIFT_ACCEL: f32 = 2.0;
/// Inside half-width and depth of an ordinary lift car. A lift node can give its own as `half` and `depth`.
const CAR: Vec2 = Vec2::new(1.0, 2.1);

/// `label` replaces the deck's name on screen while the walker is inside the bounds. `under`: half the width and the height of the corridor
/// that passes below the hall within those bounds, where the deck's name stays. A lamp's `w` is its strength: more than 1 where few lamps light a big room.
struct Section { file: String, label: String, under: Vec2, bounds: (Vec3, Vec3), lamps: Vec<Vec4> }

#[derive(Resource)]
struct Interiors { sections: Vec<Section>, decks: Value, shaped: Vec<(f32, Vec<Vec2>)> }

impl Interiors {
    /// Whether the feet stand in one of the rooms that follow the shape of the hull (the `shells_*` files).
    fn in_shaped_room(&self, feet: Vec3) -> bool {
        let p = feet.xz();
        self.shaped.iter().any(|(floor, f)| (feet.y - floor).abs() < 1.5 && f.iter().zip(f.iter().cycle().skip(1)).filter(|(a, b)| (a.y > p.y) != (b.y > p.y) && p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x).count() % 2 == 1)
    }

    /// Name of the place the feet stand in: a labelled hall, otherwise the deck.
    fn place(&self, feet: Vec3, deck: i32) -> &str {
        let p = feet + Vec3::Y * 0.5;
        let hall = self.sections.iter().find(|s| !s.label.is_empty() && s.bounds.0.cmple(p).all() && p.cmple(s.bounds.1).all() && !(p.x.abs() < s.under.x && p.y < s.under.y));
        hall.map_or_else(|| self.decks[deck.to_string()].as_str().unwrap_or_default(), |s| &s.label)
    }
}

/// Section index, and frames since its nodes appeared.
#[derive(Component)]
struct LoadedSection(usize, u8);

#[derive(Component)]
struct Lamp;

#[derive(Component)]
struct Hud;

/// A corridor door. `slide` is 0 while the room behind it is not built; otherwise rooms.rs opens it along its local X.
/// One that is `held` stands open by day: it opens as soon as the room is there.
/// With a `swing` it hangs on a hinge at its origin instead and turns by that angle.
#[derive(Component)]
pub struct RoomDoor { pub room: String, pub kind: String, pub shut: Vec3, pub slide: f32, pub swing: f32, pub rest: Quat, pub open: f32, pub held: bool }

/// A lift car. Heights are floor levels in ship space. `open` runs from 0 to 1.
#[derive(Component)]
pub struct Lift { pub name: String, pub size: Vec2, pub stops: Vec<f32>, pub target: f32, pub speed: f32, pub open: f32 }

#[derive(Component)]
pub struct LiftDoor { lift: String, shut: Vec3, slide: f32, half: f32 }

pub struct InteriorPlugin;

impl Plugin for InteriorPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup)
            .add_systems(Update, (find_parts, dull_floors, stream.before(WalkSet), lamps.after(WalkSet), hall_lights.after(WalkSet), daylight, hud.after(WalkSet)))
            .add_systems(Update, (lifts, lift_doors).chain().before(WalkSet));
    }
}

/// Spawn every section's collision mesh under the ship. They are small, so they all stay loaded.
pub fn spawn(ship: &mut ChildSpawnerCommands, assets: &AssetServer) {
    for s in read().sections {
        let file = s.file.replace(".glb", "_collider.glb");
        ship.spawn((WalkCollider, WorldAssetRoot(assets.load(GltfAssetLabel::Scene(0).from_asset(file))), Visibility::Hidden));
    }
}

fn read() -> Interiors {
    let json: Value = serde_json::from_str(include_str!("../assets/ships/interiors.json")).expect("interiors.json");
    let vec = |v: &Value| Vec3::from_array([0, 1, 2].map(|i| v[i].as_f64().unwrap_or_default() as f32));
    let sections = json["sections"].as_array().into_iter().flatten().map(|s| Section {
        file: format!("ships/{}", s["file"].as_str().unwrap_or_default()),
        label: s["label"].as_str().unwrap_or_default().to_string(),
        under: Vec2::from_array([0, 1].map(|i| s["under"][i].as_f64().unwrap_or_default() as f32)),
        bounds: (vec(&s["min"]), vec(&s["max"])),
        lamps: s["lights"].as_array().into_iter().flatten().map(|v| vec(v).extend(v[3].as_f64().unwrap_or(1.0) as f32)).collect(),
    });
    let plan: Value = serde_json::from_str(include_str!("../assets/ships/deck_plan.json")).expect("deck_plan.json");
    let shaped = plan["rooms"].as_array().into_iter().flatten().filter(|r| r["shaped"] == true).map(|r| (r["floor_y"].as_f64().unwrap_or_default() as f32, r["footprint"].as_array().into_iter().flatten().map(|p| vec(p).xz()).collect()));
    Interiors { sections: sections.collect(), decks: json["decks"].clone(), shaped: shaped.collect() }
}

fn setup(mut commands: Commands) {
    commands.insert_resource(read());
    for _ in 0..LAMPS {
        commands.spawn((Lamp, PointLight { color: Color::srgb(1.0, 0.9, 0.77), intensity: 0.0, range: LAMP_REACH, radius: 0.15, ..default() }));
    }
    commands.spawn((Hud, Text::default(), TextFont { font_size: FontSize::Px(18.0), ..default() }, TextShadow::default(),
        Node { position_type: PositionType::Absolute, left: px(24), bottom: px(20), ..default() }));
}

fn stream(mut commands: Commands, assets: Res<AssetServer>, interiors: Res<Interiors>, walker: Option<Single<&Walker>>, mut loaded: Query<(Entity, &mut LoadedSection, Has<Children>)>, mut solids: ResMut<DynamicSolids>) {
    solids.loading = false;
    for (_, mut l, spawned) in &mut loaded { if spawned && l.1 < 5 { l.1 += 1 } }
    for (i, s) in interiors.sections.iter().enumerate() {
        let distance = walker.as_ref().map_or(f32::MAX, |w| w.feet.distance(w.feet.clamp(s.bounds.0, s.bounds.1)));
        let here = loaded.iter().find(|(_, l, _)| l.0 == i);
        // a few frames' grace lets the lifts and their doors register before anyone moves
        if distance < 6.0 && here.is_none_or(|h| h.1.1 < 5) { solids.loading = true }
        if here.is_none() && distance < LOAD_WITHIN {
            commands.spawn((LoadedSection(i, 0), WorldAssetRoot(assets.load(GltfAssetLabel::Scene(0).from_asset(s.file.clone()))), Transform::default(), Visibility::default()));
        } else if let Some((e, ..)) = here && distance > DROP_BEYOND {
            commands.entity(e).despawn();
        }
    }
}

fn find_parts(mut commands: Commands, new: Query<(Entity, &Name, &Transform, &GltfExtras), Added<GltfExtras>>) {
    for (entity, name, transform, extras) in &new {
        let Ok(x) = serde_json::from_str::<Value>(&extras.value) else { continue };
        let text = |k: &str| x[k].as_str().unwrap_or_default().to_string();
        if name.starts_with("RoomDoor_") {
            commands.entity(entity).insert(RoomDoor { room: text("room"), kind: text("type"), shut: transform.translation, slide: x["slide"].as_f64().unwrap_or_default() as f32, swing: x["swing"].as_f64().unwrap_or_default() as f32, rest: transform.rotation, open: 0.0, held: x["held"].as_bool().unwrap_or(false) });
        } else if name.starts_with("LiftDoor_") {
            commands.entity(entity).insert(LiftDoor { lift: text("lift"), shut: transform.translation, slide: x["slide"].as_f64().unwrap_or_default() as f32, half: x["half"].as_f64().unwrap_or(0.34) as f32 });
        } else if name.starts_with("Lift_") {
            let stops = x["stops"].as_array().into_iter().flatten().filter_map(|v| v.as_f64()).map(|v| v as f32).collect();
            let size = Vec2::new(x["half"].as_f64().map_or(CAR.x, |v| v as f32), x["depth"].as_f64().map_or(CAR.y, |v| v as f32));
            commands.entity(entity).insert(Lift { name: name.to_string(), size, stops, target: transform.translation.y, speed: 0.0, open: 0.0 });
        }
    }
}

/// Position of `p` relative to a car's front edge: x across, z into the car.
fn in_car(p: Vec3, car: Vec3, size: Vec2) -> bool {
    let d = p - car;
    d.x.abs() < size.x && d.z > 0.0 && d.z < size.y && d.y.abs() < 0.5
}

fn lifts(time: Res<Time>, keys: Res<ButtonInput<KeyCode>>, walker: Option<Single<&Walker>>, mut lifts: Query<(&mut Transform, &mut Lift)>) {
    let Some(walker) = walker else { return };
    let dt = time.delta_secs().min(0.05);
    for (mut transform, mut lift) in &mut lifts {
        let car = transform.translation;
        let d = walker.feet - car;
        let inside = in_car(walker.feet, car, lift.size);
        // a car this wide is an open platform with gates on both sides; people wait up to 5 m from either
        let platform = lift.size.x > 2.0;
        let size = lift.size;
        let near = |ahead: f32, behind: f32| if platform { d.x.abs() < size.x + 0.5 && d.z > -5.0 && d.z < size.y + 6.5 } else { d.x.abs() < 1.2 && d.z > -ahead && d.z < behind };
        if inside {
            // each press picks the next deck in that direction, so several presses go further
            let from = lift.target;
            let next = if keys.just_pressed(KeyCode::KeyE) { lift.stops.iter().copied().filter(|s| *s > from + 0.1).min_by(f32::total_cmp) }
                else if keys.just_pressed(KeyCode::KeyQ) { lift.stops.iter().copied().filter(|s| *s < from - 0.1).max_by(f32::total_cmp) }
                else { None };
            if let Some(s) = next { lift.target = s }
        } else if near(2.6, 0.5) && lift.speed == 0.0
            && let Some(s) = lift.stops.iter().copied().find(|s| (s - walker.feet.y).abs() < 1.0) {
            lift.target = s; // waiting at a landing calls the car
        }
        let gap = lift.target - car.y;
        let waiting = !inside && near(2.8, 2.8) && d.y.abs() < 1.0;
        if gap.abs() < 0.002 {
            lift.speed = 0.0;
            if car.y != lift.target { transform.translation.y = lift.target }
            lift.open = (lift.open + if inside || waiting { 1.6 } else { -1.2 } * dt).clamp(0.0, 1.0);
        } else if lift.open > 0.0 {
            lift.open = (lift.open - 1.6 * dt).max(0.0); // shut before moving
        } else {
            lift.speed = (lift.speed + LIFT_ACCEL * dt).min(LIFT_SPEED).min((2.0 * LIFT_ACCEL * gap.abs()).sqrt().max(0.05));
            transform.translation.y += gap.signum() * (lift.speed * dt).min(gap.abs());
        }
    }
}

pub fn lift_doors(lifts: Query<(&Transform, &Lift), Without<LiftDoor>>, mut doors: Query<(&mut Transform, &LiftDoor)>, mut solids: ResMut<DynamicSolids>) {
    solids.boxes.clear();
    for (t, l) in &lifts {
        // car floor, reaching just past the sill
        solids.boxes.push(Solid { centre: t.translation + Vec3::new(0.0, -0.1, l.size.y / 2.0 - 0.015), rotation: Quat::IDENTITY, half: Vec3::new(l.size.x + 0.1, 0.1, l.size.y / 2.0 + 0.015) });
    }
    for (mut transform, door) in &mut doors {
        let car = lifts.iter().find(|(_, l)| l.name == door.lift);
        let open = car.map_or(0.0, |(t, l)| if (t.translation.y - door.shut.y).abs() < 0.01 { l.open } else { 0.0 });
        let place = door.shut + Vec3::X * door.slide * open * open * (3.0 - 2.0 * open);
        if transform.translation != place { transform.translation = place }
        if open < 0.7 { solids.boxes.push(Solid { centre: door.shut + Vec3::Y * 1.2, rotation: Quat::IDENTITY, half: Vec3::new(door.half, 1.2, 0.06) }) }
    }
}

/// Give the lamp pool to the nearest fittings, fading at the edge so none pops on.
fn lamps(walker: Option<Single<&Walker>>, room: Res<InRoom>, interiors: Res<Interiors>, mut lamps: Query<(&mut Transform, &mut PointLight), With<Lamp>>) {
    let mut near: Vec<(f32, Vec4)> = Vec::new();
    if let Some(w) = walker {
        let eye = w.feet + Vec3::Y * 2.0;
        // lamps on other decks count as further away
        near = interiors.sections.iter().flat_map(|s| &s.lamps).map(|p| (((p.truncate() - eye) * Vec3::new(1.0, 5.0, 1.0)).length(), *p)).filter(|n| n.0 < 45.0).collect();
        near.sort_by(|a, b| a.0.total_cmp(&b.0));
    }
    let edge = near.get(LAMPS).map_or(45.0, |n| n.0);
    for (i, (mut transform, mut light)) in lamps.iter_mut().enumerate() {
        let Some((d, p)) = near.get(i) else { unlit_unless(&mut light, 0.0); continue };
        transform.translation = p.truncate();
        if light.range != LAMP_REACH * p.w.sqrt() { light.range = LAMP_REACH * p.w.sqrt() }
        // from inside a room the corridor is lit only through its open door
        unlit_unless(&mut light, LAMP_LUMENS * p.w * ((edge - d) / 6.0).clamp(0.0, 1.0) * room.door.unwrap_or(1.0));
    }
}

/// The lamps of the big halls reach far and cast no shadows, so they would shine through the walls into the rooms around.
/// Each hall is lit while someone walks in it or close by. From inside a room it shows only through the open door.
fn hall_lights(walker: Option<Single<&Walker>>, room: Res<InRoom>, interiors: Res<Interiors>, loaded: Query<&LoadedSection>, parents: Query<&ChildOf>, mut lights: Query<(Entity, &mut PointLight, &mut Visibility, &HallLight)>) {
    let Some(walker) = walker else { return };
    let shut = if interiors.in_shaped_room(walker.feet) { 0.0 } else { room.door.unwrap_or(1.0) };
    for (e, mut light, mut visibility, full) in &mut lights {
        let Some(l) = parents.iter_ancestors(e).find_map(|a| loaded.get(a).ok()) else { continue }; // the hangar's own
        let b = &interiors.sections[l.0].bounds;
        let away = walker.feet.distance(walker.feet.clamp(b.0, b.1));
        let share = ((HALL_FADE + 2.0 - away) / HALL_FADE).clamp(0.0, 1.0) * shut;
        unlit_unless(&mut light, full.0 * share * share);
        visibility.set_if_neq(if share > 0.0 { Visibility::Inherited } else { Visibility::Hidden });
    }
}

/// Set a lamp without marking it changed when nothing is different.
pub fn unlit_unless(light: &mut Mut<PointLight>, intensity: f32) {
    if light.intensity != intensity { light.intensity = intensity }
}

/// Floor plates duller than their picture says, or every lamp leaves a white patch on them. The same number as in web/src/viewer.js.
fn dull_floors(new: Query<(&GltfMaterialName, &MeshMaterial3d<StandardMaterial>), Added<GltfMaterialName>>, mut materials: ResMut<Assets<StandardMaterial>>) {
    for (name, handle) in &new {
        if name.0 == "Deck" && materials.get(handle).is_some_and(|m| m.perceptual_roughness != 1.5) && let Some(mut m) = materials.get_mut(handle) { m.perceptual_roughness = 1.5 }
    }
}

/// The inside surfaces are one-sided and stop no sunlight, so the sun is off in corridors and rooms. The hangar keeps its own lighting (see hangar.rs).
fn daylight(mut commands: Commands, cam: Single<(Entity, Option<&Walker>, Has<AmbientLight>, Option<&mut Bloom>), With<Camera3d>>, mut suns: Query<&mut Visibility, (With<DirectionalLight>, Without<SpaceFill>)>, mut engines: Query<&mut Visibility, (With<ThrusterLight>, Without<DirectionalLight>)>) {
    let (entity, walker, lit, bloom) = cam.into_inner();
    // the engines' glow reaches 220 m and casts no shadows, so it would shine through the rooms aft
    for mut v in &mut engines { v.set_if_neq(if walker.is_some() { Visibility::Hidden } else { Visibility::Inherited }); }
    let indoors = walker.is_some_and(|w| !crate::hangar::contains(w.feet));
    // the glow of the lamps would lie over a room like fog
    let glow = Bloom::NATURAL.intensity * if indoors { 0.35 } else { 1.0 };
    if let Some(mut b) = bloom && b.intensity != glow { b.intensity = glow }
    if indoors && !lit { commands.entity(entity).insert(AmbientLight { color: Color::srgb(1.0, 0.95, 0.88), brightness: 260.0, ..default() }); }
    if !indoors && lit { commands.entity(entity).remove::<AmbientLight>(); }
    for mut v in &mut suns { v.set_if_neq(if indoors { Visibility::Hidden } else { Visibility::Inherited }); }
}

fn hud(walker: Option<Single<&Walker>>, room: Res<InRoom>, interiors: Res<Interiors>, lifts: Query<(&Transform, &Lift)>, doors: Query<&RoomDoor>, mut text: Single<&mut Text, With<Hud>>) {
    let deck = |y: f32| ((92.0 - y) / 4.0).round() as i32;
    let line = walker.map_or_else(|| "F  walk inside".to_string(), |w| {
        let n = deck(w.feet.y);
        let mut s = format!("Deck {n}  {}", interiors.place(w.feet, n));
        if let Some((t, l)) = lifts.iter().find(|(t, l)| in_car(w.feet, t.translation, l.size)) {
            s = if (t.translation.y - l.target).abs() > 0.01 { format!("{s}\nLift to deck {}   E  higher   Q  lower", deck(l.target)) } else { format!("{s}\nE  up   Q  down") };
        } else if room.door.is_some() {
            s = format!("{s}\n{}", room.label);
        } else if let Some(d) = doors.iter().find(|d| d.shut.distance(w.feet) < 1.9) {
            s = format!("{s}\n{} {}{}", d.room, d.kind, if d.slide == 0.0 { " (not built yet)" } else { "" });
        }
        s
    });
    if text.0 != line { text.0 = line }
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy::time::TimeUpdateStrategy;
    use std::time::Duration;

    /// Ride from the hangar deck to the one above, then call the car back from outside.
    #[test]
    fn lift_carries_and_answers_calls() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins).insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_millis(16)))
            .init_resource::<ButtonInput<KeyCode>>().init_resource::<DynamicSolids>().add_systems(Update, (lifts, lift_doors).chain());
        let car = app.world_mut().spawn((Transform::from_xyz(0.0, -52.0, 0.0), Lift { name: "Lift_T_1".into(), size: CAR, stops: vec![-52.0, -48.0, 0.0], target: -52.0, speed: 0.0, open: 0.0 })).id();
        let me = app.world_mut().spawn(Walker { feet: Vec3::new(0.0, -52.0, 1.0), yaw: 0.0, pitch: 0.0 }).id();
        for _ in 0..80 { app.update(); }
        assert_eq!(app.world().get::<Lift>(car).unwrap().open, 1.0);
        app.world_mut().resource_mut::<ButtonInput<KeyCode>>().press(KeyCode::KeyE);
        for _ in 0..400 {
            app.update();
            app.world_mut().resource_mut::<ButtonInput<KeyCode>>().clear();
            let (y, open) = (app.world().get::<Transform>(car).unwrap().translation.y, app.world().get::<Lift>(car).unwrap().open);
            assert!(open == 0.0 || y == -52.0 || y == -48.0, "moved with the doors open");
            app.world_mut().get_mut::<Walker>(me).unwrap().feet.y = y;
        }
        assert_eq!(app.world().get::<Transform>(car).unwrap().translation.y, -48.0);
        app.world_mut().get_mut::<Walker>(me).unwrap().feet = Vec3::new(0.0, 0.0, -1.5);
        for _ in 0..1500 { app.update(); }
        assert_eq!(app.world().get::<Transform>(car).unwrap().translation.y, 0.0);
        assert_eq!(app.world().get::<Lift>(car).unwrap().open, 1.0);
    }

    /// The freight platform is called from either side, by the shaft as well as across it, and carries someone standing anywhere on it.
    #[test]
    fn freight_platform_comes_and_carries() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins).insert_resource(TimeUpdateStrategy::ManualDuration(Duration::from_millis(16)))
            .init_resource::<ButtonInput<KeyCode>>().init_resource::<DynamicSolids>().add_systems(Update, (lifts, lift_doors).chain());
        let car = app.world_mut().spawn((Transform::from_xyz(0.0, 4.0, 0.0), Lift { name: "Lift_F".into(), size: Vec2::new(6.8, 9.8), stops: vec![-24.0, 4.0], target: 4.0, speed: 0.0, open: 0.0 })).id();
        let me = app.world_mut().spawn(Walker { feet: Vec3::new(5.0, -24.0, 14.0), yaw: 0.0, pitch: 0.0 }).id();
        for _ in 0..1000 { app.update(); }
        assert_eq!(app.world().get::<Transform>(car).unwrap().translation.y, -24.0);
        assert_eq!(app.world().get::<Lift>(car).unwrap().open, 1.0);
        app.world_mut().get_mut::<Walker>(me).unwrap().feet = Vec3::new(-6.0, -24.0, 9.0);
        app.world_mut().resource_mut::<ButtonInput<KeyCode>>().press(KeyCode::KeyE);
        for _ in 0..1000 {
            app.update();
            app.world_mut().resource_mut::<ButtonInput<KeyCode>>().clear();
            let y = app.world().get::<Transform>(car).unwrap().translation.y;
            app.world_mut().get_mut::<Walker>(me).unwrap().feet.y = y;
        }
        assert_eq!(app.world().get::<Transform>(car).unwrap().translation.y, 4.0);
    }

    #[test]
    fn sections_are_listed() {
        let i = read();
        assert_eq!(i.sections.len(), 70);
        assert!(i.sections.iter().all(|s| s.bounds.0.cmplt(s.bounds.1).all()));
        // The big halls carry their own lights as `Socket_Light_` nodes, everything else is lit from this list.
        assert!(i.sections.iter().all(|s| s.lamps.is_empty() == s.file.contains("interior_")));
        assert!(i.in_shaped_room(Vec3::new(60.0, 0.0, -190.0)) || i.in_shaped_room(Vec3::new(-72.0, 0.0, -190.0)));
        assert!(!i.in_shaped_room(Vec3::new(0.0, 0.0, -230.0)));
        assert_eq!(i.decks["38"], "Hangar");
        assert_eq!(i.place(Vec3::new(0.0, -24.0, -166.0), 29), "Fore stores");
        assert_eq!(i.place(Vec3::new(30.0, -24.0, -220.0), 29), "Vehicle hold");
        assert_eq!(i.place(Vec3::new(30.0, 0.0, -230.0), 23), "Garden");
        assert_eq!(i.place(Vec3::new(0.0, 0.0, -230.0), 23), "Main deck");
        assert_eq!(i.place(Vec3::new(60.0, 0.0, 309.0), 23), "Heat exchanger hall, starboard");
    }
}
