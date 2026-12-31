import * as T from 'three'; import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'; import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js'; import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}); document.body.appendChild(r.domElement); r.toneMapping=T.ACESFilmicToneMapping; r.toneMappingExposure=1.0; const sc=new T.Scene(); sc.background=new T.Color(0x0b1018);
sc.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture; sc.environmentIntensity=.45; const sun=new T.DirectionalLight(0xfff4e6,3); sun.position.set(-.6,.8,.7); sc.add(sun);
window.S=sc; window.T=T; const add=new T.Group(); sc.add(add);
window.load=async u=>{const g=new GLTFLoader(); g.setMeshoptDecoder(MeshoptDecoder); const m=await g.loadAsync(u); sc.add(m.scene); const n=[]; m.scene.traverse(o=>{if(n.length<60)n.push(o.name)}); return n};
// ship metres x starboard, y bow, z up -> three x, z up=y, y bow=-z
const V=(x,y,z)=>new T.Vector3(x,z,-y); window.items=l=>{add.clear(); for(const q of l){const m=new T.MeshStandardMaterial({color:q.c||'#d8d4c8',roughness:.7,metalness:.1,emissive:q.e||'#000',side:T.DoubleSide}); let g;
 if(q.b){const [a,b]=q.b; g=new T.BoxGeometry(b[0]-a[0],b[2]-a[2],b[1]-a[1]); const o=new T.Mesh(g,m); o.position.copy(V((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2)); add.add(o)}
 if(q.l){const [p0,p1,w,h]=q.l; const a=V(...p0),b=V(...p1); g=new T.BoxGeometry(w,h,a.distanceTo(b)); const o=new T.Mesh(g,m); o.position.copy(a).lerp(b,.5); o.lookAt(b); add.add(o)}
 if(q.d){const [p,rad]=q.d; g=new T.CylinderGeometry(rad,rad,.25,40); const o=new T.Mesh(g,m); o.position.copy(V(...p)); add.add(o)}
 if(q.p){const P=q.p.map(p=>V(...p)); g=new T.BufferGeometry().setFromPoints(P.length==4?[P[0],P[1],P[2],P[0],P[2],P[3]]:P); g.computeVertexNormals(); add.add(new T.Mesh(g,m))}}};
window.shot=(w,h,eye,at,fov,sunp)=>{r.setSize(w,h,false); const c=new T.PerspectiveCamera(fov,w/h,1,5000); c.position.copy(V(...eye)); c.lookAt(V(...at)); if(sunp)sun.position.copy(V(...sunp)); r.render(sc,c); return r.domElement.toDataURL('image/png')};
