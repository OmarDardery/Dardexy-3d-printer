import * as T from 'three';
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js';

// Looping 3D assembly manual. Scrolling picks the step; the step's animation loops by itself.
// Every pose is a pure function of (step index, loop progress). Repeated steps are shown once:
// their parts appear as pulsing ghosts while the first one plays.
const ease = t => t * t * (3 - 2 * t);
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const data = JSON.parse(document.getElementById('manual-data').textContent);
const { parts, scenes, objects } = data;
const idx = Object.fromEntries(scenes.map((s, i) => [s.id, i]));

const canvas = document.getElementById('c');
const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new T.Scene();
const camera = new T.PerspectiveCamera(32, 1, 5, 8000);
camera.up.set(0, 0, 1);
scene.add(new T.HemisphereLight(0xffffff, 0x6b7b8f, 1.9));
const key = new T.DirectionalLight(0xffffff, 2.2); key.position.set(400, -600, 900); scene.add(key);
const fill = new T.DirectionalLight(0xffffff, .7); fill.position.set(-500, 500, 200); scene.add(fill);
const floor = new T.GridHelper(2400, 24, 0x3a5676, 0x20405f);
floor.rotation.x = Math.PI / 2; floor.material.transparent = true; floor.material.opacity = .45; scene.add(floor);

const mat = (c, extra = {}) => new T.MeshStandardMaterial({ color: c, roughness: .5, metalness: .25, transparent: true, ...extra });
const M = { alu: mat(0xdde3ea, { metalness: .15, roughness: .45 }), dim: mat(0xa3acb8, { metalness: .15 }),
  steel: mat(0x39424e, { metalness: .8, roughness: .35 }), bracket: mat(0x4a5565, { metalness: .5 }),
  tnut: mat(0xc9a227, { metalness: .7, roughness: .35 }), off: mat(0xd4707a, { metalness: .5 }), sock: mat(0x111418),
  print: mat(0x3f78ee, { metalness: .05, roughness: .6 }), metal: mat(0xaab4c0, { metalness: .3 }), gold: mat(0xc9a227, { metalness: .6 }), dark: mat(0x232a33, { metalness: .2 }) };
const clsMat = c => M[c] || M.steel;

// 2020 T-slot profile (centred, extruded along local z)
function profileShape() {
  const side = [[-3.1, -10], [-3.1, -8.2], [-5.5, -8.2], [-5.5, -5.8], [-3, -3.8], [3, -3.8], [5.5, -5.8], [5.5, -8.2], [3.1, -8.2], [3.1, -10]];
  const pts = [];
  for (let k = 0; k < 4; k++) {
    const a = k * Math.PI / 2, c = Math.cos(a), s = Math.sin(a);
    for (const [x, y] of side) pts.push(new T.Vector2(x * c - y * s, x * s + y * c));
  }
  const sh = new T.Shape(pts);
  const hole = new T.Path(); hole.absarc(0, 0, 2.1, 0, Math.PI * 2, true); sh.holes.push(hole);
  return sh;
}
const shape = profileShape();
const profileGeo = len => { const g = new T.ExtrudeGeometry(shape, { depth: len, bevelEnabled: false, curveSegments: 10 }); g.translate(0, 0, -len / 2); return g; };

function screwParts(spec) {
  const m = /M(\d)×(\d+)/.exec(spec) || [0, 5, 8], d = +m[1], L = +m[2];
  const head = new T.CylinderGeometry(d * .85, d * .85, d, 28).rotateX(Math.PI / 2).translate(0, 0, d / 2);
  const shank = new T.CylinderGeometry(d / 2, d / 2, L, 20).rotateX(Math.PI / 2).translate(0, 0, -L / 2);
  const sock = new T.CylinderGeometry(d * .4, d * .4, .3, 6).rotateX(Math.PI / 2).translate(0, 0, d + .1);
  return [[head, M.steel], [shank, M.steel], [sock, M.sock]];
}
function ringGeo(d, z0, z1, hole, hex) {
  if (!hole && !hex) return new T.CylinderGeometry(d / 2, d / 2, z1 - z0, 40).rotateX(Math.PI / 2).translate(0, 0, (z0 + z1) / 2);
  const sh = new T.Shape();
  if (hex) for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3, x = d / 2 * Math.cos(a), y = d / 2 * Math.sin(a); k ? sh.lineTo(x, y) : sh.moveTo(x, y); }
  else sh.absarc(0, 0, d / 2, 0, Math.PI * 2, false);
  if (hole) { const h = new T.Path(); h.absarc(0, 0, hole / 2, 0, Math.PI * 2, true); sh.holes.push(h); }
  const g = new T.ExtrudeGeometry(sh, { depth: z1 - z0, bevelEnabled: false, curveSegments: 24 }); g.translate(0, 0, z0); return g;
}
const stlLoader = new STLLoader(), stlCache = {};
const loadStl = f => stlCache[f] || (stlCache[f] = stlLoader.loadAsync('./assets/' + f).then(g => { g.computeVertexNormals(); return g; }));
function bracketGroup() {
  const g = new T.Group(), t = 3, a = 20;
  const p1 = new T.Mesh(new T.BoxGeometry(a, a, t), M.bracket); p1.position.set(0, a / 2, t / 2);
  const p2 = new T.Mesh(new T.BoxGeometry(a, t, a), M.bracket); p2.position.set(0, t / 2, a / 2);
  const gus = new T.Mesh(new T.BoxGeometry(2, 14, 14), M.bracket); gus.position.set(0, t + 7, t + 7);
  g.add(p1, p2, gus);
  return g;
}

const sceneObjs = objects.map(o => {
  const node = new T.Group();
  if (o.kind === 'profile') node.add(new T.Mesh(profileGeo(o.length), o.cut ? M.off : (o.dim ? M.dim : M.alu)));
  else if (o.kind === 'bracket') node.add(bracketGroup());
  else if (o.kind === 'tnut') node.add(new T.Mesh(new T.BoxGeometry(11, 6.2, 2.4), M.tnut));
  else if (o.kind === 'box') node.add(new T.Mesh(new T.BoxGeometry(...o.dims), o.color ? mat(o.color, { metalness: .1 }) : clsMat(o.cls)));
  else if (o.kind === 'tube') { const g = new T.TubeGeometry(new T.CatmullRomCurve3(o.pts.map(p => new T.Vector3(...p)), false, 'catmullrom', .2), 80, o.r || 1.6, 8, false); node.add(new T.Mesh(g, mat(o.color || 0x333333, { metalness: .05 }))); node.userData.tube = g.index.count; }
  else if (o.kind === 'cyl') for (const [d, z0, z1] of o.segs) node.add(new T.Mesh(ringGeo(d, z0, z1, o.hole, o.hex), o.color ? mat(o.color, { metalness: .2 }) : clsMat(o.cls)));
  else if (o.kind === 'stl') { const m = new T.Mesh(new T.BufferGeometry(), clsMat(o.cls)); node.add(m); loadStl(o.file).then(g => { m.geometry = g; }); }
  else for (const [g, m] of screwParts(o.spec)) node.add(new T.Mesh(g, m));
  const wrap = new T.Group();
  wrap.add(node);
  const [x, y, z] = o.R;
  if (o.kind === 'tube') wrap.matrix.identity();
  else if (o.M) wrap.matrix.set(...o.M.flat());
  else wrap.matrix.makeBasis(new T.Vector3(...x), new T.Vector3(...y), new T.Vector3(...z)).setPosition(...o.pos);
  wrap.matrixAutoUpdate = false;
  wrap.visible = false;
  scene.add(wrap);
  const meshes = [];
  node.traverse(n => { if (n.isMesh) { n.material = n.material.clone(); meshes.push(n); } });
  return { o, wrap, node, base: wrap.matrix.clone(), meshes };
});

// each scene: the distinct `order` values of its acts become consecutive time slots
const slots = scenes.map(() => new Map());
for (const o of objects) for (const a of o.acts) if (!a.g) slots[idx[a.scene]].set(a.order, 0);
slots.forEach(m => { const ks = [...m.keys()].sort((a, b) => a - b); ks.forEach((k, i) => m.set(k, [.1 + .8 * i / ks.length, .1 + .8 * (i + 1) / ks.length])); });
const actProgress = (a, si, lp) => {
  const s = idx[a.scene];
  if (s < si) return 1; if (s > si) return 0;
  if (a.g) return 1;
  const [t0, t1] = slots[s].get(a.order);
  return clamp((lp - t0) / (t1 - t0));
};
const tv = new T.Vector3(), tp = new T.Vector3(), tz = new T.Vector3(), off = new T.Vector3();
function pose(so, si, lp) {
  const o = so.o; let ghost = false, draw = 1, visible = false, alpha = 1, spin = 0, lenScale = 1, lenShift = 0, outDone = false;
  off.set(0, 0, 0);
  for (const a of o.acts) {
    const k = actProgress(a, si, lp), e = ease(k);
    if (a.g && idx[a.scene] === si) ghost = true;
    if (a.type === 'in') { if (k > 0) visible = true; if (o.kind === 'tube') draw = e; alpha *= Math.min(1, k * 4); if (a.frm) off.addScaledVector(tv.set(...a.frm), 1 - e); if (a.spin) spin += a.spin * (1 - e) * Math.PI * 2; }
    else if (a.type === 'move') off.addScaledVector(tv.set(...a.frm), 1 - e);
    else if (a.type === 'shift') off.addScaledVector(tv.set(...a.to), e);
    else if (a.type === 'out') { if (k >= 1) outDone = true; alpha *= 1 - k; off.addScaledVector(tv.set(...a.to), e); }
    else if (a.type === 'len') { const l = a.l0 + (a.l1 - a.l0) * e; lenScale = l / o.length; lenShift = (l - a.l0) / 2; }
  }
  so.wrap.visible = visible && !outDone;
  if (!so.wrap.visible) return;
  tp.setFromMatrixPosition(so.base);
  if (lenShift) tp.addScaledVector(tz.setFromMatrixColumn(so.base, 2), lenShift);
  so.wrap.matrix.copy(so.base).setPosition(tp.add(off));
  so.node.rotation.z = spin;
  so.node.scale.set(1, 1, lenScale);
  if (ghost) alpha *= .22 + .2 * (.5 + .5 * Math.sin(performance.now() / 260));
  for (const m of so.meshes) m.material.opacity = o.kind === 'tube' ? 1 : alpha;
  if (o.kind === 'tube') so.meshes[0].geometry.setDrawRange(0, Math.floor(so.node.userData.tube * draw / 3) * 3);
}

const stage = document.getElementById('scenes');
const toc = document.getElementById('toc');
const card = document.getElementById('card'), text = document.getElementById('text');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const go = (i, how = calm ? 'instant' : 'smooth') => sections[i] && scrollTo({ top: sections[i].offsetTop, behavior: how });
const sections = scenes.map(s => { const el = document.createElement('section'); el.style.height = '100vh'; el.id = s.id; stage.append(el); return el; });
const byPart = {};
for (const p of parts) { const d = document.createElement('div'); d.className = 'part'; d.innerHTML = `<h2>${p.title}</h2><ol></ol>`; toc.append(d); byPart[p.id] = d.querySelector('ol'); }
const tocItems = scenes.map((s, i) => {
  const li = document.createElement('li'); li.innerHTML = `<a href="#${s.id}">${s.title}${s.repeat ? ` <em>×${s.repeat.length + 1}</em>` : ''}</a>`;
  li.querySelector('a').onclick = e => { e.preventDefault(); go(i); };
  byPart[s.part].append(li); return li;
});

// playback: loop = lead-in, play, hold. Paused state lets the scrubber drive progress.
const playLen = i => 2.2 + 1.3 * slots[i].size, HOLD = 1.6;
const icon = d => `<svg viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`;
const PLAY = icon('M5 3v10l8-5z'), PAUSE = icon('M5.500 3v10M10.500 3v10');
document.getElementById('ctl').innerHTML = `<button id="prev" aria-label="Previous step">${icon('M10 3L5 8l5 5')}</button><button id="pp"></button>
  <input id="sc" type="range" min="0" max="1000" value="0" aria-label="Position in this step"><button id="next" aria-label="Next step">${icon('M6 3l5 5-5 5')}</button>`;
const [prev, pp, sc, next] = ['prev', 'pp', 'sc', 'next'].map(id => document.getElementById(id));
let paused = calm, t0 = performance.now(), lpFix = calm ? 1 : 0;   // with reduced motion a step opens finished and still
const setPaused = v => { paused = v; pp.innerHTML = v ? PLAY : PAUSE; pp.setAttribute('aria-label', v ? 'Play this step' : 'Pause'); if (!v) t0 = performance.now() - (lpFix >= 1 ? 0 : lpFix) * playLen(cur) * 1000; };
pp.onclick = () => { if (!paused) lpFix = sc.value / 1000; setPaused(!paused); };
prev.onclick = () => go(cur - 1); next.onclick = () => go(cur + 1);
addEventListener('keydown', e => {
  if (/^(BUTTON|INPUT|A)$/.test(e.target.tagName)) return;        // those handle their own keys
  if (e.code === 'Space') { e.preventDefault(); pp.click(); }
  else if (e.key === 'ArrowRight') go(cur + 1); else if (e.key === 'ArrowLeft') go(cur - 1);
});
sc.oninput = () => { lpFix = sc.value / 1000; setPaused(true); };

let cur = 0, last = -1, camP = null, camT = null;
function pick() {
  const y = scrollY + innerHeight * .5; let si = 0;
  for (let i = 0; i < sections.length; i++) if (y >= sections[i].offsetTop) si = i;
  return si;
}
function render(now = performance.now()) {
  cur = pick();
  if (cur !== last) {
    last = cur; t0 = now; lpFix = calm && paused ? 1 : 0; if (paused) sc.value = lpFix * 1000;
    prev.disabled = !cur; next.disabled = cur === scenes.length - 1;
    history.replaceState(null, '', '#' + scenes[cur].id);
    tocItems.forEach((li, i) => li.classList.toggle('on', i === cur));
    tocItems[cur].scrollIntoView({ block: 'nearest' });
    const s = scenes[cur];
    const sc2 = Object.entries(s.counts).map(([k, v]) => `${v} × ${k}`).join(' · ');
    text.scrollTop = 0;
    text.innerHTML = `<small>${parts.find(p => p.id === s.part).title}, step ${scenes.filter(x => x.part === s.part).indexOf(s) + 1} of ${scenes.filter(x => x.part === s.part).length}</small><h2>${s.title}</h2><p>${s.text}</p>` +
      (sc2 ? `<p class="fast"><b>Screws</b> ${sc2}</p>` : '') +
      (s.repeat ? `<p class="rep">Do this ${s.repeat.length + 1} times in total. The pulsing parts show where: ${s.repeat.join('; ')}.</p>` : '') +
      (s.check ? `<p class="chk"><b>Check</b> ${s.check}</p>` : '');
  }
  const L = playLen(cur);
  let lp;
  if (paused) lp = lpFix; else { const t = ((now - t0) / 1000) % (L + HOLD); lp = clamp(t / L); if (!sc.matches(':active')) sc.value = Math.round(lp * 1000); }
  for (const so of sceneObjs) pose(so, cur, lp);
  const tgt = scenes[cur].cam;
  if (!camP) { camP = new T.Vector3(...tgt.pos); camT = new T.Vector3(...tgt.target); }
  const k = 1 - Math.exp(-(now - (render.prev || now)) / 1000 * 4.5); render.prev = now;
  camP.lerp(tv.set(...tgt.pos), k); camT.lerp(tv.set(...tgt.target), k);
  camera.position.copy(camP); camera.lookAt(camT);
  renderer.render(scene, camera);
}
function resize() { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight;
  // keep the subject in the part of the screen that the step list and the card leave free
  const phone = innerWidth <= 900, h = card.offsetHeight;
  camera.fov = phone ? 46 : 32;
  camera.setViewOffset(innerWidth, innerHeight, phone ? 0 : -150 + 60, phone ? h / 2 - 20 : 0, innerWidth, innerHeight);
}
addEventListener('resize', resize);
new ResizeObserver(resize).observe(card);
setPaused(paused);
resize();
// ../guide links here with a step's id; it can also change while the page is open
const fromHash = () => go(Math.max(0, idx[decodeURIComponent(location.hash.slice(1))] ?? cur), 'instant');
addEventListener('hashchange', fromHash); if (location.hash) fromHash();
(function loop(now) { render(now); requestAnimationFrame(loop); })(performance.now());
