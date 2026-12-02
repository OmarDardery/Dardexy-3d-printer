import * as T from 'three';

(async () => {
  const root = document.getElementById('cad-viewer');
  const canvas = root.querySelector('canvas');
  const status = root.querySelector('.hc-status');
  try {

    const response = await fetch(new URL('./assembly.json', import.meta.url));
    if (!response.ok) throw new Error('CAD asset request failed: ' + response.status);
    const { meshes: payload, travel, tensioners, revision } = await response.json();
    if (/^[0-9a-f]{40}$/.test(revision)) root.querySelector('[data-source]').href += '/tree/' + revision;
    const ui = Object.fromEntries([...root.querySelectorAll('[data-control]')].map(el => [el.dataset.control, el]));
    const readouts = Object.fromEntries([...root.querySelectorAll('[data-read]')].map(el => [el.dataset.read, el]));
    const scene = new T.Scene();
    const camera = new T.OrthographicCamera(-70, 70, 65, -65, 0.1, 4000);
    camera.up.set(0, 0, 1);
    const renderer = new T.WebGLRenderer({canvas, antialias:true, alpha:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    const shop = new T.Group(), beam = new T.Group(), head = new T.Group(), detail = new T.Group();
    scene.add(shop, beam, head, detail);
    scene.add(new T.HemisphereLight(0xffffff, 0x718199, 2.15));
    const key = new T.DirectionalLight(0xffffff, 2.35);
    key.position.set(130, -240, 400);
    const bounce = new T.DirectionalLight(0xffffff, .85);
    bounce.position.set(-100, 160, 80);
    scene.add(key, bounce);
    const vec = (...xyz) => new T.Vector3(...xyz);
    const tokens = {
      main:['--blue','#447eae'], clamp:['--purple','#816ba5'], shroud:['--green','#35877d'],
      duct:['--orange','#d7793f'], probe:['--yellow','#aa8a3f'], metal:['--muted-foreground','#8895a3'],
      plastic:['--secondary-foreground','#495665'], bright:['--foreground','#8398a9']
    };
    const materials = {};
    for (const id of Object.keys(tokens)) {
      materials[id] = new T.MeshStandardMaterial({roughness:.68, side:T.DoubleSide});
    }
    function applyTheme() {
      const probe = document.createElement('span');
      probe.hidden = true;
      root.append(probe);
      for (const [id,[token,fallback]] of Object.entries(tokens)) {
        probe.style.color = 'var(' + token + ',' + fallback + ')';
        const color = getComputedStyle(probe).color;
        materials[id].color.set(color.startsWith('rgb') ? color : fallback);
      }
      probe.remove();
    }
    applyTheme();
    async function readMesh(encoded) {
      const bytes = Uint8Array.from(atob(encoded), ch => ch.charCodeAt(0));
      const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
      const packed = await new Response(stream).arrayBuffer();
      const n = new DataView(packed).getUint32(0, true);
      const positions = Float32Array.from(new Int16Array(packed,4,n*3), value => value / 100);
      const geom = new T.BufferGeometry();
      geom.setAttribute('position',new T.BufferAttribute(positions,3));
      geom.setIndex(new T.BufferAttribute(new Uint16Array(packed,4+n*6),1));
      // Preserve sharp CAD faces while avoiding flat shading across smooth cylinders.
      const indexed = geom.toNonIndexed();
      geom.computeVertexNormals();
      const smooth = geom.getAttribute('normal');
      const flatNormals = new T.Vector3(), averaged = new T.Vector3();
      const triangles = geom.index.array;
      indexed.computeVertexNormals();
      const result = indexed.getAttribute('normal');
      for (let i=0; i<triangles.length; i++) {
        flatNormals.fromBufferAttribute(result,i);
        averaged.fromBufferAttribute(smooth,triangles[i]);
        if (flatNormals.dot(averaged) > .946) result.setXYZ(i,averaged.x,averaged.y,averaged.z);
      }
      geom.dispose();
      return indexed;
    }
    const meshes = Object.fromEntries(await Promise.all(Object.entries(payload).map(async ([name,data]) => [name,await readMesh(data)])));
    const tracked = [];
    function attach(name, material, group, select = '', spread = [0,0,0]) {
      const mesh = new T.Mesh(meshes[name], materials[material]);
      group.add(mesh);
      if (group === head) tracked.push({mesh, select, spread:vec(...spread)});
      return mesh;
    }
    attach('P1','main',head,'P1');
    attach('P1b','clamp',head,'P1b',[0,38,0]);
    attach('P2','shroud',head,'P2',[0,-37,0]);
    attach('P3','duct',head,'P3',[26,-8,-39]);
    attach('E3D_V6_hotend','metal',head,'hotend',[0,0,-37]);
    attach('M12_probe','probe',head,'probe',[-31,0,-4]);
    attach('Fan_4010','plastic',head,'fan',[0,-67,0]);
    attach('FanRotor','metal',head,'fan',[0,-67,0]);
    attach('Blower_5015','plastic',head,'blower',[55,0,11]);
    attach('MGN12H_carriage','metal',head,'rail',[0,16,-18]);
    attach('SHCS_all_external','bright',head,'fasteners');
    attach('SHCS_V6_recessed','metal',head,'fasteners',[0,-47,0]);
    attach('Nuts_P2_4010','metal',head,'fasteners',[0,-37,0]);
    attach('SHCS_BeltClamp_recessed','metal',head,'fasteners');
    attach('Nuts_P1_V6','metal',head,'fasteners');
    attach('StopL','duct',shop); attach('StopR','duct',shop);
    const detailParts = [];
    for (const [side, layout] of Object.entries(tensioners)) {
      for (const part of layout.parts) {
        const mesh = attach(part.mesh,part.material,shop);
        mesh.position.fromArray(layout.origin);
        detailParts.push({
          ...part, side,
          mesh: attach(part.mesh,part.material,detail),
          offset: vec(...part.explode)
        });
      }
    }
    for (const side of ['L','R']) {
      for (const tier of ['Bottom','Top']) attach('XJoint_'+side+'_'+tier,'plastic',beam);
    }
    function block(group, size, pos, material) {
      const obj = new T.Mesh(new T.BoxGeometry(...size), materials[material]);
      obj.position.set(...pos);
      group.add(obj);
      return obj;
    }
    for (const y of [-210,210]) block(shop,[440,20,20],[0,y,-29.85],'metal');
    for (const x of [-230,230]) {
      block(shop,[20,440,20],[x,0,-29.85],'metal');
      block(shop,[12,350,8],[x,19.5,-15.85],'bright');
      block(shop,[60,57,45.5],[Math.sign(x)*210,223.5,2.9],'plastic');
      block(beam,[27,45.4,10],[x,-4.05,-11.85],'metal');
    }
    block(beam,[440,20,20],[0,0,10],'metal');
    block(beam,[400,12,8],[0,0,24],'bright');
    const belts = [];
    for (const z of [5,15]) {
      belts.push([-1,1].map(() => block(beam,[1,1.38,6],[0,-20.89,z],'plastic')));
    }
    const bedCenter = travel.bed_and_probe_reach.optimal_front_shifted_300x300_bed.recommended_bed_center_Y_mm;
    const bed = new T.Group();
    shop.add(bed);
    bed.position.set(0,bedCenter,-38.5);
    const bedMaterial = new T.MeshBasicMaterial({transparent:true,opacity:.12,side:T.DoubleSide,depthWrite:false});
    const bedFace = new T.Mesh(new T.PlaneGeometry(300,300),bedMaterial);
    bed.add(bedFace);
    const gridGeo = new T.BufferGeometry();
    const grid = [];
    for (let v=-150;v<=150;v+=25) grid.push(v,-150,0,v,150,0,-150,v,0,150,v,0);
    gridGeo.setAttribute('position',new T.Float32BufferAttribute(grid,3));
    const gridMat = new T.LineBasicMaterial({transparent:true,opacity:.29});
    bed.add(new T.LineSegments(gridGeo,gridMat));
    function updateBed() {
      bedMaterial.color.copy(materials.main.color);
      gridMat.color.copy(materials.metal.color);
    }
    updateBed();
    ui.x.min = travel.x_range_mm[0]; ui.x.max = travel.x_range_mm[1];
    ui.y.min = travel.bed_and_probe_reach.nozzle_reach_Y_mm[0];
    ui.y.max = travel.bed_and_probe_reach.nozzle_reach_Y_mm[1];
    ui.x.value = 0; ui.y.value = -39;
    let mode = 'gantry', azimuth = .57, elevation = .49, zoom = 1;
    const explosion = {tool: 0, tensioners: 67};
    const stageLabel = root.querySelector('.hc-stage-label');
    const note = root.querySelector('[data-note]');
    const names = {tower:'Front tower',plate:'Tension plate',idler:'F695 idler stack',screw:'Adjuster hardware'};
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
        const half = (mode === 'gantry' ? 289 : fittedRadius) / zoom;
        const vertical = half / Math.min(aspect,1);
        camera.left = -vertical*aspect; camera.right = -camera.left;
        camera.top = vertical; camera.bottom = -vertical;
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
      shop.visible = beam.visible = gantry;
      detail.visible = tension;
      head.visible = !tension;
      if (!gantry) explosion[mode] = Number(ui.explode.value);
      const amount = Number(ui.explode.value)/100;
      for (const item of detailParts) {
        item.mesh.visible = item.side === ui.side.value && (!ui.tensionPart.value || item.part === ui.tensionPart.value);
        item.mesh.position.copy(item.offset).multiplyScalar(amount);
      }
      stageLabel.textContent = gantry ? 'Front tensioners in orange'
        : tension ? 'Front ' + ui.side.value.toLowerCase() + (ui.tensionPart.value ? ' · ' + names[ui.tensionPart.value] : ' · Belt tensioner')
        : ui.part.value ? ui.part.selectedOptions[0].textContent : 'Toolhead';
      const x = Number(ui.x.value), y = Number(ui.y.value);
      beam.position.y = y + 39;
      head.position.set(gantry ? x : 0,gantry ? y+39 : 0,0);
      for (const pair of belts) {
        [[-205.5,x-22],[x+22,205.5]].forEach(([a,b],idx) => {
          pair[idx].position.x = (a+b)/2;
          pair[idx].scale.x = b-a;
        });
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
      draw();
    }
    function fitTarget() {
      target.set(0,9,-10);
      if (mode === 'gantry') return;
      const bounds = new T.Box3();
      scene.updateMatrixWorld(true);
      const active = mode === 'tool' ? tracked : detailParts;
      for (const item of active) {
        if (item.mesh.visible) bounds.expandByObject(item.mesh);
      }
      const sphere = bounds.getBoundingSphere(new T.Sphere());
      target.copy(sphere.center);
      fittedRadius = Math.max(20,sphere.radius*1.10);
    }
    function selectCamera() {
      [azimuth,elevation] = poses[ui.camera.value] || poses.iso;
      if (mode === 'tensioners' && ui.camera.value === 'iso') {
        azimuth = ui.side.value === 'Left' ? .88 : -.88;
      }
      fitTarget();
      draw();
    }
    const buttons = [...root.querySelectorAll('[data-scene]')];
    function setMode(next) {
      mode = next;
      for (const button of buttons) button.setAttribute('aria-pressed',String(button.dataset.scene===mode));
      for (const el of root.querySelectorAll('[data-gantry]')) el.hidden = mode!=='gantry';
      for (const el of root.querySelectorAll('[data-tool]')) el.hidden = mode!=='tool';
      for (const el of root.querySelectorAll('[data-tension]')) el.hidden = mode!=='tensioners';
      root.querySelector('[data-explode]').hidden = mode==='gantry';
      ui.explode.value = explosion[mode] ?? 0;
      ui.camera.value = 'iso';
      zoom = 1;
      ui.zoom.value = 100;
      note.textContent = mode === 'tensioners' ? 'Orange tower · Teal tension plate · Steel idlers and adjuster'
        : mode === 'gantry' ? 'Nozzle coordinates use the frame center as the origin'
        : 'Exploded positions are for inspection';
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
    for (const id of ['part','tensionPart','explode']) ui[id].addEventListener('input',()=> {update(); fitTarget();});
    ui.side.addEventListener('input',()=> {ui.camera.value='iso'; update(); selectCamera();});
    for (const id of ['x','y']) ui[id].addEventListener('input',update);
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
    canvas.addEventListener('contextmenu',e=>e.preventDefault());
    canvas.addEventListener('wheel',e=>{e.preventDefault();zoomBy(Math.exp(-e.deltaY*.0015));},{passive:false});
    new ResizeObserver(draw).observe(canvas);
    const theme = matchMedia('(prefers-color-scheme:dark)');
    theme.addEventListener('change',()=> {applyTheme(); updateBed(); draw();});
    status.hidden = true;
    readMode();
  } catch(error) {
    status.textContent = 'The 3D model could not load. Check that WebGL is enabled and reload the page.';
    console.error(error);
  }
})();
