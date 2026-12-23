import * as T from 'three';
import { buildModel, vec } from './model.js';

(async () => {
  const root = document.querySelector('[data-viewer]');
  const canvas = root.querySelector('canvas');
  const status = root.querySelector('.stage-status');
  try {

    const response = await fetch(new URL('./assembly.json', import.meta.url));
    if (!response.ok) throw new Error('CAD asset request failed: ' + response.status);
    const assembly = await response.json();
    const { travel, printer, revision } = assembly;
    if (/^[0-9a-f]{40}$/.test(revision)) root.querySelector('[data-source]').href += '/tree/' + revision;
    const ui = Object.fromEntries([...root.querySelectorAll('[data-control]')].map(el => [el.dataset.control, el]));
    const readouts = Object.fromEntries([...root.querySelectorAll('[data-read]')].map(el => [el.dataset.read, el]));
    // Resolve a CSS colour token (light-dark() included) to a colour three.js can read.
    function cssColor(token, fallback) {
      const probe = document.createElement('span');
      probe.hidden = true;
      probe.style.color = 'var(' + token + ',' + fallback + ')';
      root.append(probe);
      const color = getComputedStyle(probe).color;
      probe.remove();
      return color.startsWith('rgb') ? color : fallback;
    }
    const scene = new T.Scene();
    const camera = new T.OrthographicCamera(-70, 70, 65, -65, 0.1, 4000);
    camera.up.set(0, 0, 1);
    const renderer = new T.WebGLRenderer({canvas, antialias:true, alpha:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    const model = await buildModel(assembly, cssColor);
    const { groups: { shop, beam, head, detail, motorDetail }, zCar, tracked, detailParts, motorParts,
            updateBelts, updateBed, applyTheme, bedCenter } = model;
    scene.add(shop, beam, head, detail, motorDetail);
    scene.add(new T.HemisphereLight(0xffffff, 0x718199, 2.15));
    const key = new T.DirectionalLight(0xffffff, 2.35);
    key.position.set(130, -240, 400);
    const bounce = new T.DirectionalLight(0xffffff, .85);
    bounce.position.set(-100, 160, 80);
    scene.add(key, bounce);
    ui.x.min = travel.x_range_mm[0]; ui.x.max = travel.x_range_mm[1];
    ui.y.min = travel.bed_and_probe_reach.nozzle_reach_Y_mm[0];
    ui.y.max = travel.bed_and_probe_reach.nozzle_reach_Y_mm[1];
    ui.x.value = 0; ui.y.value = travel.nozzle_y;
    ui.z.max = printer.z_max; ui.z.value = 60;
    let mode = 'gantry', azimuth = .57, elevation = .49, zoom = 1;
    let playing = false, playFrame = 0, playPhase = 0, lastTick = 0;
    const explosion = {tool: 0, tensioners: 67, motors: 55};
    const stageLabel = root.querySelector('[data-label]');
    const note = root.querySelector('[data-note]');
    const tensionNames = {tower:'front tower',plate:'tension plate',idler:'F695 idler stack',screw:'adjuster hardware'};
    const motorNames = {mount:'printed shells',motor:'NEMA17 motor',pulley:'20-tooth pulley',idler:'F695 idler stacks'};
    const target = vec(0,-29,2);
    let fittedRadius = 65;
    const poses = {iso:[.57,.49], reverse:[3.62,.51], front:[0,0], right:[Math.PI/2,0], top:[0,Math.PI/2-.0001]};
    let frame = 0;
    function draw() {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const bounds = canvas.getBoundingClientRect();
        if (!bounds.width || !bounds.height) return;
        const aspect = bounds.width/bounds.height;
        const half = (mode === 'gantry' ? 470 : fittedRadius) / zoom;
        const vertical = half / Math.min(innerWidth > 1000 ? (bounds.width - 340) / bounds.height : aspect, 1);
        camera.left = -vertical*aspect; camera.right = -camera.left;
        camera.top = vertical; camera.bottom = -vertical;
        const pad = innerWidth > 1000 ? 340 : 0;            // the panel floats over the right side
        if (pad) camera.setViewOffset(bounds.width, bounds.height, pad / 2, -26, bounds.width, bounds.height); else camera.clearViewOffset();
        camera.updateProjectionMatrix();
        const forward = vec(Math.sin(azimuth)*Math.cos(elevation),-Math.cos(azimuth)*Math.cos(elevation),Math.sin(elevation));
        camera.position.copy(target).addScaledVector(forward,1000);
        camera.lookAt(target);
        renderer.setSize(bounds.width,bounds.height,false);
        renderer.render(scene,camera);
      });
    }
    function update() {
      const gantry = mode === 'gantry';
      const tension = mode === 'tensioners';
      const motorView = mode === 'motors';
      shop.visible = beam.visible = gantry;
      detail.visible = tension;
      motorDetail.visible = motorView;
      head.visible = gantry || mode === 'tool';
      if (!gantry) explosion[mode] = Number(ui.explode.value);
      const amount = Number(ui.explode.value)/100;
      for (const item of detailParts) {
        item.mesh.visible = item.side === ui.side.value && (!ui.tensionPart.value || item.part === ui.tensionPart.value);
        item.mesh.position.copy(item.offset).multiplyScalar(amount);
      }
      for (const item of motorParts) {
        item.mesh.visible = item.side === ui.side.value && (!ui.motorPart.value || item.part === ui.motorPart.value);
        item.mesh.position.copy(item.base).addScaledVector(item.offset, amount);
      }
      stageLabel.textContent = gantry
        ? 'Whole printer. Belt A is cream, belt B is blue.'
        : tension ? 'Front ' + ui.side.value.toLowerCase() + ': ' + (ui.tensionPart.value ? tensionNames[ui.tensionPart.value] : 'belt tensioner')
        : motorView ? 'Rear ' + ui.side.value.toLowerCase() + ': ' + (ui.motorPart.value ? motorNames[ui.motorPart.value] : 'motor and idler mount')
        : ui.part.value ? ui.part.selectedOptions[0].textContent : 'Toolhead';
      const x = Number(ui.x.value), y = Number(ui.y.value);
      const yb = y - travel.nozzle_y;   // X beam centre for this nozzle Y
      beam.position.y = yb;
      head.position.set(gantry ? x : 0, gantry ? yb : 0, 0);
      if (gantry) {
        const [lA, lB] = updateBelts(x, yb);
        note.textContent = `Belt paths: A ${lA.toFixed(1)} mm, B ${lB.toFixed(1)} mm. They stay the same length wherever the nozzle goes.`;
      }
      const spread = gantry ? 0 : amount;
      for (const part of tracked) {
        part.mesh.position.copy(part.spread).multiplyScalar(spread);
        part.mesh.visible = gantry || (!ui.part.value || part.select === ui.part.value);
        if (part.select==='fasteners' && spread && !ui.part.value) part.mesh.visible=false;
      }
      readouts.explode.value = ui.explode.value + '%';
      readouts.zoom.value = Math.round(zoom*100) + '%';
      readouts.x.value = x.toFixed(2) + ' mm';
      readouts.y.value = y.toFixed(2) + ' mm';
      zCar.position.z = -Number(ui.z.value);
      readouts.z.value = Number(ui.z.value).toFixed(0) + ' mm';
      draw();
    }
    function stopPlay() {
      playing = false;
      cancelAnimationFrame(playFrame);
      ui.play.setAttribute('aria-pressed', 'false');
      ui.play.textContent = 'Run the belts';
    }
    function stepPlay(now) {
      if (!playing || mode !== 'gantry') return stopPlay();
      const dt = lastTick ? Math.min(0.05, (now - lastTick) / 1000) : 0;
      lastTick = now;
      playPhase = (playPhase + dt * 0.14) % 1;
      // Showcase CoreXY waypoints: pure X, pure Y, 45 deg diagonal (single motor!), and opposite diagonal!
      const x0 = -135, x1 = 135, y0 = bedCenter - 125, y1 = bedCenter + 125;
      const wp = [[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0],[x1,y1],[0,bedCenter],[x0,y0]];
      const segs = wp.length - 1;
      const f = playPhase * segs, i = Math.min(segs - 1, Math.floor(f)), t = f - i;
      const s = t * t * (3 - 2 * t);
      ui.x.value = (wp[i][0] + (wp[i+1][0] - wp[i][0]) * s).toFixed(2);
      ui.y.value = (wp[i][1] + (wp[i+1][1] - wp[i][1]) * s).toFixed(2);
      update();
      playFrame = requestAnimationFrame(stepPlay);
    }
    ui.play.addEventListener('click', () => {
      if (playing) return stopPlay();
      playing = true; lastTick = 0;
      ui.play.setAttribute('aria-pressed', 'true');
      ui.play.textContent = 'Stop';
      playFrame = requestAnimationFrame(stepPlay);
    });
    function fitTarget() {
      target.set(0,14,-6);
      if (mode === 'gantry') { target.set(0,0,-215); return; }
      const bounds = new T.Box3();
      scene.updateMatrixWorld(true);
      const active = mode === 'tool' ? tracked : mode === 'motors' ? motorParts : detailParts;
      for (const item of active) {
        if (item.mesh.visible) bounds.expandByObject(item.mesh);
      }
      const sphere = bounds.getBoundingSphere(new T.Sphere());
      target.copy(sphere.center);
      fittedRadius = Math.max(20,sphere.radius*1.12);
    }
    function selectCamera() {
      [azimuth,elevation] = poses[ui.camera.value] || poses.iso;
      if ((mode === 'tensioners' || mode === 'motors') && ui.camera.value === 'iso') {
        azimuth = ui.side.value === 'Left' ? .88 : -.88;
      }
      fitTarget();
      draw();
    }
    const buttons = [...root.querySelectorAll('[data-scene]')];
    function setMode(next) {
      if (next !== 'gantry') stopPlay();
      mode = next;
      for (const button of buttons) button.setAttribute('aria-pressed',String(button.dataset.scene===mode));
      for (const el of root.querySelectorAll('[data-gantry]')) el.hidden = mode!=='gantry';
      for (const el of root.querySelectorAll('[data-tool]')) el.hidden = mode!=='tool';
      for (const el of root.querySelectorAll('[data-side]')) el.hidden = (mode!=='tensioners' && mode!=='motors');
      for (const el of root.querySelectorAll('[data-tension]')) el.hidden = mode!=='tensioners';
      for (const el of root.querySelectorAll('[data-motor]')) el.hidden = mode!=='motors';
      root.querySelector('[data-explode]').hidden = mode==='gantry';
      ui.explode.value = explosion[mode] ?? 0;
      ui.camera.value = 'iso';
      zoom = 1;
      ui.zoom.value = 100;
      note.textContent = mode === 'tensioners' ? 'Mid-blue is the front tower, cream the tension plate, grey the bearings and screws.'
        : mode === 'motors' ? 'Blue is the bottom shell, light blue the top cap.'
        : mode === 'gantry' ? ''
        : 'Blue is the carrier plate, light blue the belt clamp, cream the cover, mid-blue the fan duct.';
      update();
      selectCamera();
    }
    for (const button of buttons) button.addEventListener('click', () => {
      if (location.hash.slice(1) === button.dataset.scene) setMode(button.dataset.scene);
      else location.hash = button.dataset.scene;
    });
    function readMode() {
      const hash = location.hash.slice(1);
      setMode(buttons.some(button => button.dataset.scene===hash) ? hash : 'gantry');
    }
    window.addEventListener('hashchange',readMode);
    ui.camera.addEventListener('change',selectCamera);
    ui.zoom.addEventListener('input',()=> {zoom=Number(ui.zoom.value)/100; update();});
    for (const id of ['part','tensionPart','motorPart','explode']) ui[id].addEventListener('input',()=> {update(); fitTarget();});
    ui.side.addEventListener('input',()=> {ui.camera.value='iso'; update(); selectCamera();});
    for (const id of ['x','y','z']) ui[id].addEventListener('input',()=> {stopPlay(); update();});
    function zoomBy(scale) {
      zoom = Math.min(3.2,Math.max(.5,zoom*scale));
      ui.zoom.value = Math.round(zoom*100);
      update();
    }
    const pointers = new Map();
    function distance() { const [a,b]=pointers.values(); return Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY); }
    canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId); pointers.set(e.pointerId,e);});
    canvas.addEventListener('pointermove',e=>{
      const prev = pointers.get(e.pointerId);
      if (!prev) return;
      const initialDistance = pointers.size===2 ? distance() : 0;
      pointers.set(e.pointerId,e);
      if (initialDistance>0) return zoomBy(distance()/initialDistance);
      if (pointers.size!==1) return;
      const dx = e.clientX-prev.clientX, dy=e.clientY-prev.clientY;
      if (e.shiftKey || e.buttons===2) {
        const vectors = camera.matrixWorld.elements;
        const scale = (camera.top-camera.bottom)/canvas.clientHeight;
        target.addScaledVector(vec(...vectors.slice(0,3)),-dx*scale);
        target.addScaledVector(vec(...vectors.slice(4,7)),dy*scale);
      } else {
        azimuth -= dx*.009;
        elevation = Math.max(-1.5,Math.min(1.56,elevation+dy*.009));
        ui.camera.value='custom';
      }
      draw();
    });
    canvas.addEventListener('lostpointercapture',e=>pointers.delete(e.pointerId));
    canvas.addEventListener('keydown',e=>{
      const turn = {ArrowLeft:[.12,0], ArrowRight:[-.12,0], ArrowUp:[0,.1], ArrowDown:[0,-.1]}[e.key];
      if (turn) {
        azimuth += turn[0]; elevation = Math.max(-1.5,Math.min(1.56,elevation+turn[1])); ui.camera.value='custom'; draw();
      } else if ('+='.includes(e.key)) zoomBy(1.15); else if (e.key === '-') zoomBy(1/1.15); else return;
      e.preventDefault();
    });
    canvas.addEventListener('contextmenu',e=>e.preventDefault());
    canvas.addEventListener('wheel',e=>{e.preventDefault();zoomBy(Math.exp(-e.deltaY*.0015));},{passive:false});
    new ResizeObserver(draw).observe(canvas);
    const theme = matchMedia('(prefers-color-scheme:dark)');
    theme.addEventListener('change',()=> {applyTheme(); updateBed(); draw();});
    window.addEventListener('dx-theme',()=> {applyTheme(); updateBed(); draw();});
    status.hidden = true;
    readMode();
  } catch(error) {
    status.textContent = 'The 3D model could not load. Check that WebGL is enabled and reload the page.';
    console.error(error);
  }
})();
