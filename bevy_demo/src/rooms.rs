//! Furnished rooms. `rooms.json` says which model stands where; rooms load as someone on foot comes near,
//! and their corridor doors open once the room behind is ready.
use crate::interior::{RoomDoor, unlit_unless};
use crate::walk::{DynamicSolids, Solid, WalkCollider, WalkSet, Walker};
use bevy::prelude::*;
use serde_json::Value;
use std::collections::{HashMap, HashSet};

/// Distances from a room's edge, roughly: a big room loads from further off.
const LOAD_WITHIN: f32 = 17.5;
const DROP_BEYOND: f32 = 29.5;
const DOOR_OPENS_AT: f32 = 1.7;
const WASH_DOOR_OPENS_AT: f32 = 1.3;
const LAMP_LUMENS: f32 = 7.5e4;

/// `SETTING=B` in the environment shows that setting in every room, to look at the ones a room does not use itself.
fn setting() -> Option<usize> {
    let letter = std::env::var("SETTING").ok()?.to_ascii_uppercase().bytes().next()?;
    letter.is_ascii_uppercase().then(|| (letter - b'A') as usize)
}

struct Template { model: String, collider: String, half: Vec2, height: Vec2, variants: Vec<String>, lamps: Vec<Lamp> }

struct Lamp { at: Vec3, strength: f32, range: f32, colour: Vec3 }

struct Room { id: String, kind: String, place: Transform, door: f32, variant: usize, shut: Vec<usize> }

#[derive(Resource)]
struct Rooms { templates: HashMap<String, Template>, rooms: Vec<Room>, in_place: HashSet<String> }

/// The room the walker stands in: how far its corridor door is open (0 to 1), and its name.
#[derive(Resource, Default)]
pub struct InRoom { pub door: Option<f32>, pub label: String }

/// Root of a loaded room. `ready` counts frames since its model and collision both appeared.
#[derive(Component)]
struct LoadedRoom { index: usize, ready: u8 }

#[derive(Component)]
struct RoomLamp(f32);

#[derive(Component)]
struct WashDoor { shut: Vec3, slide: f32, open: f32 }

pub struct RoomPlugin;

impl Plugin for RoomPlugin {
    fn build(&self, app: &mut App) {
        app.insert_resource(read())
            .init_resource::<InRoom>()
            .add_systems(Update, (stream, arrange, wash_doors, spin, swing, slide, find_panes, panes))
            .add_systems(Update, corridor_doors.after(crate::interior::lift_doors).before(WalkSet))
            .add_systems(Update, room_lamps.after(corridor_doors));
    }
}

fn read() -> Rooms {
    let json: Value = serde_json::from_str(include_str!("../assets/ships/rooms.json")).expect("rooms.json");
    let num = |v: &Value| v.as_f64().unwrap_or_default() as f32;
    let vec = |v: &Value| Vec3::new(num(&v[0]), num(&v[1]), num(&v[2]));
    let text = |v: &Value| v.as_str().unwrap_or_default().to_string();
    let list = |v: &Value| v.as_array().cloned().unwrap_or_default();
    let templates = json["templates"].as_object().into_iter().flatten().map(|(kind, t)| (kind.clone(), Template {
        model: format!("ships/{}", text(&t["file"])),
        collider: format!("ships/{}", text(&t["collider"])),
        half: Vec2::new(num(&t["half"][0]), num(&t["half"][1])),
        height: Vec2::new(num(&t["height"][0]), num(&t["height"][1])),
        variants: list(&t["variants"]).iter().map(text).collect(),
        lamps: list(&t["lamps"]).iter().map(|l| Lamp { at: vec(&l["at"]), strength: num(&l["strength"]), range: num(&l["range"]), colour: vec(&l["colour"]) }).collect(),
    })).collect();
    let rooms = list(&json["rooms"]).iter().map(|r| Room {
        id: text(&r["id"]),
        kind: text(&r["type"]),
        place: Transform::from_translation(vec(&r["at"])).with_rotation(Quat::from_rotation_y(num(&r["yaw"]))),
        door: num(&r["door"]),
        variant: setting().unwrap_or(r["variant"].as_u64().unwrap_or_default() as usize),
        shut: list(&r["shut"]).iter().filter_map(|v| v.as_u64()).map(|v| v as usize).collect(),
    }).collect();
    // rooms that take the shape of the hull are built in place and stream in with the corridors (interior.rs)
    let shells: Value = serde_json::from_str(include_str!("../assets/ships/shells.json")).expect("shells.json");
    let in_place = shells.as_object().into_iter().flatten().flat_map(|(_, s)| s["rooms"].as_object().into_iter().flatten().map(|(id, _)| id.clone())).collect();
    Rooms { templates, rooms, in_place }
}

impl Rooms {
    fn contains(&self, room: &Room, p: Vec3) -> bool {
        let q = room.place.rotation.inverse() * (p - room.place.translation);
        let Template { half, height, .. } = &self.templates[&room.kind];
        q.x.abs() <= half.x && q.z.abs() <= half.y && (height.x..height.y).contains(&q.y)
    }
}

fn stream(mut commands: Commands, assets: Res<AssetServer>, rooms: Res<Rooms>, walker: Option<Single<&Walker>>, mut solids: ResMut<DynamicSolids>, mut loaded: Query<(Entity, &mut LoadedRoom, &Children)>, spawned: Query<(), With<Children>>) {
    for (_, mut room, parts) in &mut loaded {
        let there = parts.iter().filter(|p| spawned.contains(*p)).count() >= 2;
        if there && room.ready < 5 { room.ready += 1 }
    }
    solids.room_loading = false;
    for (index, room) in rooms.rooms.iter().enumerate() {
        let distance = walker.as_ref().map_or(f32::MAX, |w| ((w.feet - room.place.translation) * Vec3::new(1.0, 8.0, 1.0)).length());
        let here = loaded.iter().find(|(_, l, _)| l.index == index);
        // someone placed straight into a room waits for its floor
        if walker.as_ref().is_some_and(|w| rooms.contains(room, w.feet)) && here.is_none_or(|h| h.1.ready < 5) { solids.room_loading = true }
        let t = &rooms.templates[&room.kind];
        let size = t.half.max_element();
        if here.is_none() && distance < LOAD_WITHIN + size {
            let scene = |file: &String| WorldAssetRoot(assets.load(GltfAssetLabel::Scene(0).from_asset(file.clone())));
            commands.spawn((LoadedRoom { index, ready: 0 }, room.place, Visibility::default())).with_children(|r| {
                r.spawn(scene(&t.model));
                r.spawn((WalkCollider, scene(&t.collider), Visibility::Hidden));
                for l in &t.lamps {
                    r.spawn((RoomLamp(l.strength), Transform::from_translation(l.at), PointLight { color: Color::srgb(l.colour.x, l.colour.y, l.colour.z), intensity: 0.0, range: l.range, radius: 0.2, ..default() }));
                }
            });
        } else if let Some((e, ..)) = here && distance > DROP_BEYOND + size {
            commands.entity(e).despawn();
        }
    }
}

/// Fit the shared model to its place: door panel, one set of belongings, blinds over blocked windows.
fn arrange(mut commands: Commands, rooms: Res<Rooms>, loaded: Query<&LoadedRoom>, parents: Query<&ChildOf>, mut new: Query<(Entity, &Name, &mut Transform, Has<Mesh3d>), Added<Name>>) {
    for (entity, name, mut transform, primitive) in &mut new {
        if primitive { continue } // mesh primitives repeat the name of their node
        // moving parts, in rooms and big halls alike
        if let Some(rate) = spin_rate(name) { commands.entity(entity).insert(Spin(rate)); }
        if let Some(slide) = slide_rate(name) { commands.entity(entity).insert((slide, Rest(*transform))); }
        if let Some(swing) = swing_rate(name) { commands.entity(entity).insert((swing, Rest(*transform))); }
        let Some(l) = parents.iter_ancestors(entity).find_map(|a| loaded.get(a).ok()) else { continue };
        let room = &rooms.rooms[l.index];
        let variants = &rooms.templates[&room.kind].variants;
        let hide = if let Some(i) = variants.iter().position(|v| *v == name.as_str()) { i != room.variant % variants.len() }
            else if let Some(n) = name.strip_prefix("Shutter_") { !n.parse().is_ok_and(|n: usize| room.shut.contains(&n)) }
            else { false };
        if hide { commands.entity(entity).insert(Visibility::Hidden); }
        if name.as_str() == "DoorPanel" { transform.translation.x = room.door }
        if name.as_str() == "WashDoor" { commands.entity(entity).insert(WashDoor { shut: transform.translation, slide: -0.8, open: 0.0 }); }
    }
}

/// Turning machinery: radians per second about each of the part's own axes.
#[derive(Component)]
struct Spin(Vec3);

/// `Spin_X_22_Fan` turns about X at 2.2 radians per second.
fn spin_rate(name: &str) -> Option<Vec3> {
    let mut parts = name.strip_prefix("Spin_")?.split('_');
    let axis = match parts.next()? { "X" => Vec3::X, "Y" => Vec3::Y, "Z" => Vec3::Z, _ => return None };
    Some(axis * parts.next()?.parse::<f32>().ok()? / 10.0)
}

fn spin(time: Res<Time>, mut parts: Query<(&mut Transform, &Spin)>) {
    for (mut transform, spin) in &mut parts { transform.rotation = (transform.rotation * Quat::from_scaled_axis(spin.0 * time.delta_secs())).normalize(); }
}

/// Hanging things: sway to and fro about the point they hang from.
#[derive(Component, Debug, PartialEq)]
struct Swing { axis: Vec3, rate: f32, reach: f32 }

/// Travels to and fro along its own axis, about the place it was modelled in.
#[derive(Component, Debug, PartialEq)]
struct Slide { axis: Vec3, rate: f32, reach: f32 }

/// Where a moving part stood when it was loaded.
#[derive(Component)]
struct Rest(Transform);

/// `Slide_Z_2_560_Gantry` travels 5.6 m each way along Z, at 0.2 radians per second. Written like a swing, with centimetres for the reach.
fn slide_rate(name: &str) -> Option<Slide> {
    let s = swing_rate(&format!("Swing_{}", name.strip_prefix("Slide_")?))?;
    Some(Slide { axis: s.axis, rate: s.rate, reach: s.reach })
}

fn slide(time: Res<Time>, mut parts: Query<(&mut Transform, &Slide, &Rest)>) {
    for (mut transform, s, rest) in &mut parts { transform.translation = rest.0.translation + s.axis * s.reach * (time.elapsed_secs() * s.rate).sin(); }
}

/// `Swing_X_17_6_Bag` sways 0.06 radians each way about X, at 1.7 radians per second.
fn swing_rate(name: &str) -> Option<Swing> {
    let (axis, rest) = name.strip_prefix("Swing_")?.split_once('_')?;
    let axis = match axis { "X" => Vec3::X, "Y" => Vec3::Y, "Z" => Vec3::Z, _ => return None };
    let mut parts = rest.split('_');
    Some(Swing { axis, rate: parts.next()?.parse::<f32>().ok()? / 10.0, reach: parts.next()?.parse::<f32>().ok()? / 100.0 })
}

fn swing(time: Res<Time>, mut parts: Query<(&mut Transform, &Swing, &Rest)>) {
    for (mut transform, s, rest) in &mut parts { transform.rotation = rest.0.rotation * Quat::from_axis_angle(s.axis, s.reach * (time.elapsed_secs() * s.rate).sin()); }
}

fn corridor_doors(time: Res<Time>, rooms: Res<Rooms>, walker: Option<Single<&Walker>>, loaded: Query<&LoadedRoom>, mut solids: ResMut<DynamicSolids>, mut inside: ResMut<InRoom>, mut doors: Query<(&mut Transform, &mut RoomDoor)>) {
    let now = walker.as_ref().and_then(|w| rooms.rooms.iter().find(|r| rooms.contains(r, w.feet)));
    inside.door = now.map(|_| 0.0);
    let label = now.map_or_else(String::new, |r| format!("{} {}", r.id, r.kind.trim_end_matches(&r.id).trim_end()));
    if inside.label != label { inside.label = label }
    let Some(walker) = walker else { return };
    for (mut transform, mut door) in &mut doors {
        if door.slide == 0.0 { continue }
        let ready = rooms.in_place.contains(&door.room) || loaded.iter().any(|l| l.ready >= 5 && rooms.rooms[l.index].id == door.room);
        let middle = door.shut + if door.swing != 0.0 { door.rest * Vec3::X * 0.55 } else { Vec3::ZERO };
        let d = walker.feet - middle;
        let near = ready && (door.held || d.xz().length() < DOOR_OPENS_AT && d.y.abs() < 1.5);
        let open = (door.open + if near { 2.2 } else { -1.6 } * time.delta_secs().min(0.05)).clamp(0.0, 1.0);
        if open != door.open {
            door.open = open;
            let eased = open * open * (3.0 - 2.0 * open);
            if door.swing != 0.0 { transform.rotation = door.rest * Quat::from_rotation_y(door.swing * eased) } else { transform.translation = door.shut + door.rest * Vec3::X * door.slide * eased }
        }
        if door.open < 0.7 { solids.boxes.push(Solid { centre: middle + Vec3::Y * 1.2, rotation: door.rest, half: Vec3::new(0.56, 1.2, 0.06) }) }
        if now.is_some_and(|r| r.id == door.room) { inside.door = Some(door.open) }
    }
}

/// The glass of one room's windows in the hull model: `Pane_08TK01`. It shows a lit window from afar.
#[derive(Component)]
struct Pane(String);

fn find_panes(mut commands: Commands, new: Query<(Entity, &Name, Has<Mesh3d>), Added<Name>>) {
    for (entity, name, primitive) in &new {
        if let (false, Some(id)) = (primitive, name.strip_prefix("Pane_")) { commands.entity(entity).insert(Pane(id.to_string())); }
    }
}

/// Once a room is there, its painted glass goes, so that you see in and out.
fn panes(rooms: Res<Rooms>, walker: Option<Single<&Walker>>, loaded: Query<&LoadedRoom>, mut panes: Query<(&Pane, &mut Visibility)>) {
    let there: HashSet<&str> = loaded.iter().filter(|l| l.ready >= 5).map(|l| rooms.rooms[l.index].id.as_str()).collect();
    for (pane, mut visible) in &mut panes {
        let open = walker.is_some() && rooms.in_place.contains(&pane.0) || there.contains(pane.0.as_str());
        visible.set_if_neq(if open { Visibility::Hidden } else { Visibility::Inherited });
    }
}

fn wash_doors(time: Res<Time>, walker: Option<Single<&Walker>>, mut doors: Query<(&mut Transform, &GlobalTransform, &mut WashDoor)>) {
    let Some(walker) = walker else { return };
    for (mut transform, global, mut door) in &mut doors {
        // measure from the doorway, not from the moving leaf
        let way = global.translation() - global.rotation() * (transform.translation - door.shut);
        let near = way.distance(walker.feet) < WASH_DOOR_OPENS_AT;
        let open = (door.open + if near { 2.5 } else { -1.8 } * time.delta_secs().min(0.05)).clamp(0.0, 1.0);
        if open != door.open {
            door.open = open;
            transform.translation = door.shut + Vec3::Z * door.slide * open * open * (3.0 - 2.0 * open);
        }
    }
}

/// Lamps cast no shadows, so each room's are lit only while you are in it or its door stands open.
fn room_lamps(rooms: Res<Rooms>, walker: Option<Single<&Walker>>, doors: Query<&RoomDoor>, loaded: Query<&LoadedRoom>, mut lamps: Query<(&mut PointLight, &RoomLamp, &ChildOf)>) {
    for (mut light, lamp, parent) in &mut lamps {
        let Ok(l) = loaded.get(parent.parent()) else { continue };
        let room = &rooms.rooms[l.index];
        let inside = walker.as_ref().is_some_and(|w| rooms.contains(room, w.feet));
        let open = doors.iter().find(|d| d.room == room.id).map_or(0.0, |d| d.open);
        unlit_unless(&mut light, LAMP_LUMENS * lamp.0 * if inside { 1.0 } else { open });
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Parts of the big halls belong to no room, and still move from where they were modelled.
    #[test]
    fn hall_parts_move() {
        let mut app = App::new();
        app.add_plugins(MinimalPlugins).insert_resource(read()).add_systems(Update, (arrange, spin, swing, slide).chain())
            .insert_resource(bevy::time::TimeUpdateStrategy::ManualDuration(std::time::Duration::from_millis(100)));
        let at = Transform::from_xyz(3.0, 2.0, 1.0).with_rotation(Quat::from_rotation_y(1.0));
        let [slide, swing, spin] = ["Slide_Z_10_200_Gantry", "Swing_X_10_50_Arm", "Spin_Y_10_Wheel"].map(|n| app.world_mut().spawn((Name::new(n), at)).id());
        for _ in 0..11 { app.update(); }
        let now = |e| *app.world().get::<Transform>(e).unwrap();
        assert!(now(slide).translation.z > 2.0 && now(slide).translation.x == 3.0);
        assert!(now(swing).rotation.angle_between(at.rotation) < 0.51 && now(swing).rotation != at.rotation);
        assert!(now(spin).rotation.angle_between(at.rotation) > 0.8);
    }

    #[test]
    fn moving_parts_are_read_from_their_names() {
        assert_eq!(spin_rate("Spin_X_22_Fan"), Some(Vec3::X * 2.2));
        assert_eq!(spin_rate("Spin_Y_70_Pump1"), Some(Vec3::Y * 7.0));
        assert_eq!(spin_rate("Spin_Z_-31_AirFan2"), Some(Vec3::Z * -3.1));
        assert_eq!(spin_rate("Setting_A"), None);
        assert_eq!(swing_rate("Swing_X_17_6_Bag1"), Some(Swing { axis: Vec3::X, rate: 1.7, reach: 0.06 }));
        assert_eq!(swing_rate("Spin_X_22_Fan"), None);
        assert_eq!(swing_rate("Swing_X_17"), None);
        assert_eq!(slide_rate("Slide_Z_2_560_Gantry"), Some(Slide { axis: Vec3::Z, rate: 0.2, reach: 5.6 }));
        assert_eq!(slide_rate("Swing_Z_2_560_Gantry"), None);
        assert_eq!(spin_rate("Spin_Q_70_Pump1"), None);
    }

    #[test]
    fn every_room_has_a_model_and_its_own_space() {
        let r = read();
        assert!(!r.rooms.is_empty());
        assert!(!r.in_place.is_empty() && r.rooms.iter().all(|q| !r.in_place.contains(&q.id)));
        for (i, a) in r.rooms.iter().enumerate() {
            assert!(r.contains(a, a.place.translation));
            for b in &r.rooms[i + 1..] { assert!(!r.contains(a, b.place.translation), "{} and {} overlap", a.id, b.id); }
        }
    }
}
