// A floor polished like still black water. The hall is drawn a second time, small, by a camera as far under the floor as the
// real one is above it and tilted the other way: that picture is the reflection upside down. The floor's own shader mixes it in.
// Works because the camera never rolls and because parts that face up are not drawn from below, so the floor does not stand in its own way.
import * as T from 'three';

const LAYER = 1;
/** `share` is the size of the reflection against the picture, `strength` how much of it the floor gives back seen from straight above */
export function floorMirror({ share = .45, strength = .34 } = {}) {
  const shot = new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType }), eye = new T.PerspectiveCamera(), size = new T.Vector2(), floor = new T.Box3(), sight = new T.Frustum(), m = new T.Matrix4(), floors = new Set();
  const u = { mirrorShot: { value: shot.texture }, mirrorSize: { value: size }, mirrorOn: { value: 0 } }; eye.layers.set(LAYER);
  return {
    /** Prepares a model before its shaders are built: all of it shows in the floor, and materials of this name become the floor */
    fit(tree, name, box) {
      floor.copy(box); floor.max.y = floor.min.y + .1; floors.clear();
      tree.traverse(o => { if (o.isMesh && o.material.name === name && !floors.has(o.material)) { floors.add(o.material); o.material.onBeforeCompile = s => {
        Object.assign(s.uniforms, u);
        s.fragmentShader = `uniform sampler2D mirrorShot; uniform vec2 mirrorSize; uniform float mirrorOn;\n${s.fragmentShader.replace('#include <opaque_fragment>', `
          if (mirrorOn > 0.) { vec2 at = gl_FragCoord.xy / mirrorSize; float slant = 1. - saturate(dot(normalize(vViewPosition), normal));
            outgoingLight = outgoingLight * .6 + min(texture2D(mirrorShot, vec2(at.x, 1. - at.y)).rgb, vec3(4.)) * mirrorOn * (1. + .18 * slant * slant * slant); }
          #include <opaque_fragment>`)}`;
      }; } });
    },
    reflect(node) { node.traverse(o => { if (!floors.has(o.material)) o.layers.enable(LAYER); }); },      // the floor is not in its own picture
    lights(list) { for (const l of list) l.layers.enable(LAYER); },
    draw(R, scene, cam, on) {
      const level = floor.min.y; on &&= cam.position.y > level && cam.rotation.x < cam.fov * Math.PI / 360 && sight.setFromProjectionMatrix(m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth).intersectsBox(floor);
      u.mirrorOn.value = on ? strength : 0; if (!on) return;
      R.getDrawingBufferSize(size); const w = Math.ceil(size.x * share), h = Math.ceil(size.y * share); if (shot.width !== w || shot.height !== h) shot.setSize(w, h);
      eye.fov = cam.fov; eye.aspect = cam.aspect; eye.near = cam.near; eye.far = cam.far; eye.updateProjectionMatrix();
      eye.rotation.set(-cam.rotation.x, cam.rotation.y, 0, 'YXZ'); eye.position.copy(cam.position); eye.position.y = 2 * level - cam.position.y;
      R.setRenderTarget(shot); R.render(scene, eye); R.setRenderTarget(null);
    },
    /** Gives the memory back until the floor is seen again */
    rest() { u.mirrorOn.value = 0; shot.dispose(); },
  };
}
