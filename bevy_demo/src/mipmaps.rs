//! Bevy does not build mipmaps for PNG textures, which makes detailed hulls shimmer at a distance.
//! This plugin adds a mip chain and 8x anisotropic filtering to every RGBA8 texture as it loads.
use bevy::{
    asset::AssetEventSystems,
    image::{ImageSampler, ImageSamplerDescriptor},
    prelude::*,
    render::render_resource::TextureFormat,
};

pub struct MipmapPlugin;

impl Plugin for MipmapPlugin {
    fn build(&self, app: &mut App) {
        // Same frame as the load event and before render extraction. Any later and materials
        // keep the mip-less texture they already bound.
        app.add_systems(PostUpdate, generate_mipmaps.after(AssetEventSystems));
    }
}

fn generate_mipmaps(mut events: MessageReader<AssetEvent<Image>>, mut images: ResMut<Assets<Image>>) {
    for event in events.read() {
        let AssetEvent::Added { id } = event else { continue };
        let Some(image) = images.get(*id) else { continue };
        let d = &image.texture_descriptor;
        let eligible = matches!(d.format, TextureFormat::Rgba8Unorm | TextureFormat::Rgba8UnormSrgb)
            && d.mip_level_count == 1
            && d.size.depth_or_array_layers == 1
            && d.size.width.min(d.size.height) >= 64
            && image.data.is_some();
        if !eligible { continue }

        let mut image = images.get_mut(*id).unwrap();
        let (mut w, mut h) = (image.width() as usize, image.height() as usize);
        let data = image.data.as_mut().unwrap();
        let (mut start, mut levels) = (0, 1);
        while w > 1 || h > 1 {
            let (nw, nh) = ((w / 2).max(1), (h / 2).max(1));
            let next = data.len();
            data.reserve(nw * nh * 4);
            for y in 0..nh {
                for x in 0..nw {
                    let (x0, y0) = (x * 2, y * 2);
                    let (x1, y1) = ((x0 + 1).min(w - 1), (y0 + 1).min(h - 1));
                    for c in 0..4 {
                        let at = |x: usize, y: usize| data[start + (y * w + x) * 4 + c] as u16;
                        let sum = at(x0, y0) + at(x1, y0) + at(x0, y1) + at(x1, y1);
                        data.push((sum / 4) as u8);
                    }
                }
            }
            (start, w, h) = (next, nw, nh);
            levels += 1;
        }
        image.texture_descriptor.mip_level_count = levels;
        let mut sampler = match &image.sampler {
            ImageSampler::Descriptor(s) => s.clone(),
            ImageSampler::Default => ImageSamplerDescriptor::linear(),
        };
        sampler.set_filter(bevy::image::ImageFilterMode::Linear);
        sampler.set_anisotropic_filter(8);
        image.sampler = ImageSampler::Descriptor(sampler);
    }
}
