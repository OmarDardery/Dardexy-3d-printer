// Draws the site's pictures from the CAD: the whole printer, one picture per build stage, the toolhead and belt
// close-ups, and a thumbnail per printed part. Soft shadows come from averaging many light directions.
// Driven by render.cjs; not shipped with the site.
import * as T from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { buildModel, vec } from '../../model.js';

const STAGES = ['frame', 'z', 'gantry', 'toolhead', 'belts'];
const stageOf = (name, group) =>
  /^belt/.test(name) ? 'belts'
    : /^(Own|Hotend|M12|Fan|Blower)/.test(name) ? 'toolhead'
      : /^PZ/.test(name) ? 'z'
        : name === 'profile' && group === 'shop' ? 'frame' : 'gantry';
const isPrinted = name => /^(Own|PZPrinted|PZCarriage|PZFeet|Stop|XStop|XJoint_|XJointSpacers)|Tower$|^(Left|Right)Plate$|Motor(Left|Right)(Bottom|Top)$/.test(name);
const std = (color, metalness, roughness) => new T.MeshStandardMaterial({ color, metalness, roughness, side: T.DoubleSide });
const M = {
  alu: std('#c3ccd8', .6, .36), steel: std('#aeb8c4', .8, .3), rail: std('#8d99a8', .8, .3),
  dark: std('#3b4757', .3, .5), plate: std('#64748a', .35, .5),
  print: std('#3f78ee', 0, .52), printOld: std('#8fa3bd', 0, .62), belt: std('#f4eee1', 0, .7), beltB: std('#4d86ff', 0, .6),
  ghost: std('#52647b', .1, .8), clamp: std('#a9c4ff', 0, .52), cover: std('#f4eee1', 0, .55), duct: std('#7fa6fa', 0, .52),
};
const hw = name => /Nema17|PZMotors|Fan_|Blower/.test(name) ? M.dark : name === 'PZBed' ? M.dark : name === 'PZCarMetal' ? M.plate
  : name === 'profile' ? M.alu : name === 'rail' || name === 'MGN12H_carriage' ? M.rail : M.steel;

const canvas = document.createElement('canvas');
const gl = new T.WebGLRenderer({ canvas, antialias: false, alpha: true, preserveDrawingBuffer: true });
gl.setClearColor(0, 0);
gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFShadowMap;
const scene = new T.Scene();
scene.environment = new T.PMREMGenerator(gl).fromScene(new RoomEnvironment(gl), .04).texture;
const sun = new T.DirectionalLight('#fff', 1);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = .6;
scene.add(sun, sun.target);

const quadCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quadScene = new T.Scene();
const quad = new T.Mesh(new T.PlaneGeometry(2, 2)); quadScene.add(quad);
const pass = (frag, extra) => new T.ShaderMaterial({ uniforms: { t: { value: null }, k: { value: 1 } }, depthTest: false, depthWrite: false,
  vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 v;uniform sampler2D t;uniform float k;' + frag, ...extra });
const add = pass('void main(){gl_FragColor=texture2D(t,v)*k;}', { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor });
const out = pass(`vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec4 c=texture2D(t,v);vec3 l=c.a>0.?c.rgb/c.a:vec3(0.);l=aces(l*.92);l=mix(l*12.92,1.055*pow(l,vec3(1./2.4))-.055,step(.0031308,l));gl_FragColor=vec4(l*c.a,c.a);}`);

/** Render `scene` with `passes` light directions and sub-pixel jitter, return a WebP data URL. */
function shoot(camera, w, h, { passes = 20, quality = .86 } = {}) {
  gl.setSize(w, h, false);
  const one = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType });
  const acc = new T.WebGLRenderTarget(w, h, { type: T.FloatType, depthBuffer: false });
  const box = new T.Box3();
  scene.traverseVisible(o => o.isMesh && box.expandByObject(o));
  const s = box.getBoundingSphere(new T.Sphere()), r = s.radius;
  Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: r * .5, far: r * 6 }); sun.shadow.camera.updateProjectionMatrix();
  sun.target.position.copy(s.center); sun.target.updateMatrixWorld();
  gl.autoClear = true; gl.setRenderTarget(acc); gl.clear();
  for (let i = 0; i < passes; i++) {
    // a third of the passes share the key light, the rest cover the sky (golden-angle spiral)
    const key = i % 3 === 0, a = i * 2.39996, z = 1 - .85 * (i + .5) / passes, q = Math.sqrt(1 - z * z);
    const d = key ? vec(.75 + .12 * Math.cos(a), -.85 + .12 * Math.sin(a), 1.35) : vec(q * Math.cos(a), q * Math.sin(a), z);
    sun.position.copy(s.center).addScaledVector(d.normalize(), r * 3); sun.intensity = key ? 5.2 : 2.1;
    camera.setViewOffset(w, h, ((i * .618) % 1) - .5, ((i * .7549) % 1) - .5, w, h);
    gl.setRenderTarget(one); gl.clear(); gl.render(scene, camera);
    gl.autoClear = false; gl.setRenderTarget(acc); add.uniforms.t.value = one.texture; add.uniforms.k.value = 1 / passes; quad.material = add; gl.render(quadScene, quadCam); gl.autoClear = true;
  }
  camera.clearViewOffset();
  gl.setRenderTarget(null); gl.clear(); out.uniforms.t.value = acc.texture; quad.material = out; gl.render(quadScene, quadCam);
  const url = canvas.toDataURL('image/webp', quality);
  one.dispose(); acc.dispose();
  return url;
}
scene.environmentIntensity = .5;
for (const m of Object.values(M)) m.envMapIntensity = .55;

function orbit(target, az, el, dist, fov, aspect) {
  const c = new T.PerspectiveCamera(fov, aspect, 10, 20000); c.up.set(0, 0, 1);
  c.position.copy(target).add(vec(Math.sin(az) * Math.cos(el), -Math.cos(az) * Math.cos(el), Math.sin(el)).multiplyScalar(dist));
  c.lookAt(target); c.updateMatrixWorld(); return c;
}

let model;
async function load() {
  const assembly = await (await fetch('/viewer/site/viewer/assembly.json')).json();
  model = await buildModel(assembly, (_, f) => f);
  const g = model.groups;
  scene.add(g.shop, g.beam, g.head);
  model.bed.visible = false;
  model.all = [];
  for (const [group, node] of Object.entries({ shop: g.shop, beam: g.beam, head: g.head })) node.traverse(o => {
    if (!o.isMesh || o.parent === model.bed) return;
    o.castShadow = o.receiveShadow = true;
    model.all.push({ o, stage: stageOf(o.name, group), printed: isPrinted(o.name) });
  });
  model.pose = (x, y, z, belt = 1.6) => {
    assembly.beltRouting.belt_thick = belt;   // drawn thicker where the belts are the subject
    const yb = y - assembly.travel.nozzle_y;
    g.beam.position.y = yb; g.head.position.set(x, yb, 0); model.zCar.position.z = -z; model.updateBelts(x, yb);
  };
}
const paint = (e, last) => { e.o.material = e.printed ? (last ? M.print : M.printOld) : /^belt/.test(e.o.name) ? M.belt : hw(e.o.name); };

window.shots = {
  hero() {
    model.pose(-45, -60, 118);
    for (const e of model.all) { e.o.visible = true; paint(e, true); }
    return shoot(orbit(vec(0, 0, -212), .62, .28, 2130, 23, 1500 / 1600), 1500, 1600, { passes: 30 });
  },
  stage(id) {
    const n = STAGES.indexOf(id);
    model.pose(0, -34, 118, id === 'belts' ? 3 : 1.6);
    for (const e of model.all) { const k = STAGES.indexOf(e.stage); e.o.visible = k <= n; paint(e, k === n); }
    return shoot(orbit(vec(0, 0, -212), .62, .3, 2120, 23, 1), 1000, 1000);
  },
  toolhead() {
    for (const e of model.all) e.o.visible = false;
    model.groups.head.position.set(0, 0, 0);
    const col = { OwnPlate: M.print, OwnClamp: M.clamp, OwnShroud: M.cover, OwnDuct: M.duct };
    for (const t of model.tracked) { t.mesh.visible = true; t.mesh.material = col[t.mesh.name] || hw(t.mesh.name); t.mesh.position.copy(t.spread).multiplyScalar(.62); }
    const box = new T.Box3(); model.groups.head.updateMatrixWorld(true); model.tracked.forEach(t => box.expandByObject(t.mesh));
    const s = box.getBoundingSphere(new T.Sphere());
    const url = shoot(orbit(s.center, .62, .26, s.radius * 5.2, 20, 1.25), 1250, 1000);
    model.tracked.forEach(t => t.mesh.position.set(0, 0, 0));
    return url;
  },
  belts() {   // both belt loops over a ghosted gantry; the frame below it is left out
    model.pose(-40, -20, 118, 5);
    for (const e of model.all) {
      const pos = e.o.getWorldPosition(vec());
      e.o.visible = e.stage !== 'z' && !(e.stage === 'frame' && pos.z < -60) && !/Nema17|Top$|XJoint_._Top/.test(e.o.name);
      e.o.material = e.o.name === 'beltA' ? M.belt : e.o.name === 'beltB' ? M.beltB : /Pulley|Bearing|XJointIdlers/.test(e.o.name) ? M.steel : M.ghost;
    }
    return shoot(orbit(vec(0, 14, -10), .3, .86, 2150, 17, 1.25), 1250, 1000);
  },
  async part(file) {
    for (const e of model?.all || []) e.o.visible = false;
    const raw = await new STLLoader().loadAsync('/' + file); raw.deleteAttribute('normal');
    const mesh = new T.Mesh(toCreasedNormals(raw, .35), M.print);
    mesh.castShadow = mesh.receiveShadow = true; scene.add(mesh);
    const s = new T.Box3().setFromObject(mesh).getBoundingSphere(new T.Sphere());
    const url = shoot(orbit(s.center, .65, .62, s.radius * 6.2, 20, 1), 176, 176, { passes: 14, quality: .82 });
    scene.remove(mesh); mesh.geometry.dispose(); raw.dispose();
    return url;
  },
};
window.ready = load();
