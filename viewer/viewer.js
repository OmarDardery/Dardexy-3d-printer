import * as T from 'three';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

(async () => {
  const root = document.getElementById('cad-viewer');
  const canvas = root.querySelector('canvas');
  const status = root.querySelector('.hc-status');
  try {

    const response = await fetch(new URL('./assembly.json', import.meta.url));
    if (!response.ok) throw new Error('CAD asset request failed: ' + response.status);
    const { meshes: payload, travel, tensioners, motors, beltRouting, printer, revision } = await response.json();
    if (/^[0-9a-f]{40}$/.test(revision)) root.querySelector('[data-source]').href += '/tree/' + revision;
    const ui = Object.fromEntries([...root.querySelectorAll('[data-control]')].map(el => [el.dataset.control, el]));
    const readouts = Object.fromEntries([...root.querySelectorAll('[data-read]')].map(el => [el.dataset.read, el]));
    const scene = new T.Scene();
    const camera = new T.OrthographicCamera(-70, 70, 65, -65, 0.1, 4000);
    camera.up.set(0, 0, 1);
    const renderer = new T.WebGLRenderer({canvas, antialias:true, alpha:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    const shop = new T.Group(), beam = new T.Group(), head = new T.Group();
    const detail = new T.Group(), motorDetail = new T.Group();
    scene.add(shop, beam, head, detail, motorDetail);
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
      plastic:['--secondary-foreground','#495665'], bright:['--foreground','#8398a9'],
      beltA:['--orange','#d7793f'], beltB:['--blue','#447eae']
    };
    const materials = {};
    for (const id of Object.keys(tokens)) {
      materials[id] = new T.MeshStandardMaterial({
        roughness: id.startsWith('belt') ? .55 : .68,
        side: T.DoubleSide
      });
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
      // Creased normals: smooth across curved faces (< 20 deg between facets), sharp at CAD edges, flat on flat faces.
      const creased = toCreasedNormals(geom, 20 * Math.PI / 180);
      geom.dispose();
      return creased;
    }
    const meshes = Object.fromEntries(await Promise.all(Object.entries(payload).map(async ([name,data]) => [name,await readMesh(data)])));
    const tracked = [];
    function attach(name, material, group, select = '', spread = [0,0,0]) {
      const mesh = new T.Mesh(meshes[name], materials[material]);
      group.add(mesh);
      if (group === head) tracked.push({mesh, select, spread:vec(...spread)});
      return mesh;
    }
    attach('e34m1_front','clamp',head,'e34m1');
    attach('e34m1_top','clamp',head,'e34m1',[0,0,20]);
    attach('e34m1_rear_inlet','clamp',head,'e34m1',[0,30,0]);
    attach('e34m1_dual_horns','shroud',head,'e34m1',[0,0,-30]);
    attach('e34m1_belt_grabbers','plastic',head,'e34m1',[0,10,0]);
    attach('HotendMount','main',head,'HotendMount',[0,-45,0]);
    attach('ProbeMount','duct',head,'ProbeMount',[-30,0,0]);
    attach('BowdenCap','main',head,'BowdenCap',[0,0,35]);
    attach('Hotend','metal',head,'hotend',[0,-45,-45]);
    attach('M12_probe','probe',head,'probe',[-30,0,-40]);
    attach('Fan_4010','plastic',head,'fan',[0,-80,0]);
    attach('FanRotor','metal',head,'fan',[0,-80,0]);
    attach('Blower_5015','plastic',head,'blower',[0,30,0]);
    attach('MGN12H_carriage','metal',head,'rail',[0,16,-18]);
    attach('Screws','bright',head,'fasteners');
    attach('Nuts','metal',head,'fasteners');
    attach('Inserts','probe',head,'fasteners');
    attach('StopL','duct',shop); attach('StopR','duct',shop);
    attach('XStopL','duct',beam); attach('XStopR','duct',beam);   // X stop blocks ride on the X beam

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

    // Actual stock ZeroG rear stepper mounts + NEMA17 motors + live-rotating 20T pulleys + F695 stacks!
    const motorParts = [];
    const shopPulleys = {};
    for (const [side, layout] of Object.entries(motors)) {
      for (const part of layout.parts) {
        const shopMesh = attach(part.mesh, part.material, shop);
        const detMesh = attach(part.mesh, part.material, motorDetail);
        if (part.pivot) {
          shopMesh.position.set(
            layout.origin[0] + part.pivot[0],
            layout.origin[1] + part.pivot[1],
            layout.origin[2] + part.pivot[2]
          );
          detMesh.position.fromArray(part.pivot);
          if (part.part === 'pulley') shopPulleys[side] = shopMesh;
        } else {
          shopMesh.position.fromArray(layout.origin);
        }
        motorParts.push({
          ...part, side, mesh: detMesh,
          base: part.pivot ? vec(...part.pivot) : vec(0,0,0),
          offset: vec(...part.explode)
        });
      }
    }

    for (const side of ['L','R']) {
      for (const tier of ['Bottom','Top']) attach('XJoint_'+side+'_'+tier,'plastic',beam);
    }
    attach('XJointIdlers','metal',beam);
    attach('XJointPins','bright',beam);
    attach('XJointSpacers','shroud',beam);

    function block(group, size, pos, material) {
      const obj = new T.Mesh(new T.BoxGeometry(...size), materials[material]);
      obj.position.set(...pos);
      group.add(obj);
      return obj;
    }
    // 2020 aluminium extrusion: real cross-section (4 T-slots with lips, centre bore, rounded corners)
    const alu = new T.MeshStandardMaterial({color:'#c3c9d0', metalness:.35, roughness:.42, side:T.DoubleSide});
    const profileShape = (() => {
      const side = [[8.5,10],[3.1,10],[3.1,8.2],[5.6,8.2],[5.6,7.0],[2.9,3.9],[-2.9,3.9],[-5.6,7.0],
                    [-5.6,8.2],[-3.1,8.2],[-3.1,10],[-8.5,10]];
      for (let i = 1; i < 4; i++) side.push([-8.5 - 1.5*Math.sin(i*Math.PI/8), 8.5 + 1.5*Math.cos(i*Math.PI/8)]);
      const pts = [];
      for (let k = 0; k < 4; k++) {
        const c = Math.cos(k*Math.PI/2), s = Math.sin(k*Math.PI/2);
        for (const [x,y] of side) pts.push(new T.Vector2(c*x - s*y, s*x + c*y));
      }
      const shape = new T.Shape(pts);
      const bore = new T.Path(); bore.absarc(0, 0, 2.1, 0, Math.PI*2, true);
      shape.holes.push(bore);
      return shape;
    })();
    function profile(group, axis, length, pos) {
      const g = new T.ExtrudeGeometry(profileShape, {depth:length, bevelEnabled:false, curveSegments:6});
      g.translate(0, 0, -length/2);
      if (axis === 'x') g.rotateY(Math.PI/2);
      if (axis === 'y') g.rotateX(Math.PI/2);
      const obj = new T.Mesh(g, alu);
      obj.position.set(...pos);
      group.add(obj);
      return obj;
    }
    // Frame: top layer Y members run through the corners (Mercury), X members between them;
    // bottom layer X members run through, Y members between; 400 mm uprights between the layers
    const fy = travel.frame_y_out, [yr0, yr1] = travel.y_rail;
    const fx = travel.frame_x_out, xr = fx/2 - 10, xIn = fx - 40, xRail = travel.x_rail;
    const zTop = -29.85, zBot = zTop - (printer.frame_h - 20), hy = fy/2 - 10;
    for (const x of [-xr,xr]) profile(shop,'y',fy,[x,0,zTop]);
    for (const y of [-hy, hy]) profile(shop,'x',xIn,[0,y,zTop]);
    for (const y of [-hy, hy]) profile(shop,'x',fx,[0,y,zBot]);
    for (const x of [-xr,xr]) profile(shop,'y',fy-40,[x,0,zBot]);
    for (const x of [-xr,xr]) for (const y of [-hy,hy]) profile(shop,'z',printer.frame_h-40,[x,y,(zTop+zBot)/2]);
    // Z axis, feet and bed (cad/z_axis.py); zCar rides with the bed
    const zCar = new T.Group();
    shop.add(zCar);
    for (const part of printer.parts) {
      const mesh = attach(part.mesh, part.material, part.moving ? zCar : shop);
      mesh.position.fromArray(part.pos);
    }
    for (const x of [-xr,xr]) {
      block(shop,[12,yr1-yr0,8],[x,(yr0+yr1)/2,-15.85],'bright');
      block(beam,[27,45.4,10],[x,-4.05,-11.85],'metal');
    }
    profile(beam,'x',xIn,[0,0,10]);
    block(beam,[xRail,12,8],[0,0,24],'bright');

    // --- Real-time CoreXY 3D Belt Solver & Extruded Ribbon Renderer ---
    function tangent2d(c1, r1, s1, c2, r2, s2) {
      const dx = c2[0] - c1[0], dy = c2[1] - c1[1];
      const L = Math.hypot(dx, dy);
      const ux = dx / L, uy = dy / L;
      const a = s1 * r1, b = s2 * r2;
      const k = (b - a) / L;
      const h = Math.sqrt(Math.max(0, 1 - k * k));
      const px = -uy, py = ux;
      for (const sign of [1, -1]) {
        const nx = k * ux + sign * h * px;
        const ny = k * uy + sign * h * py;
        const p1 = [c1[0] - nx * a, c1[1] - ny * a];
        const p2 = [c2[0] - nx * b, c2[1] - ny * b];
        const tx = p2[0] - p1[0], ty = p2[1] - p1[1];
        const tl = Math.hypot(tx, ty);
        if (tl < 1e-6) continue;
        const ux2 = tx / tl, uy2 = ty / tl;
        const ok1 = (r1 === 0) || ((-(p1[1] - c1[1]) * s1 * ux2 + (p1[0] - c1[0]) * s1 * uy2) > 0);
        const ok2 = (r2 === 0) || ((-(p2[1] - c2[1]) * s2 * ux2 + (p2[0] - c2[0]) * s2 * uy2) > 0);
        if (ok1 && ok2) return [p1, p2];
      }
      return [c1, c2];
    }

    function routeBelt(nodes) {
      const segs = [], arcs = [], ptsIn = [], ptsOut = [];
      let length = 0;
      for (let i = 0; i < nodes.length - 1; i++) {
        const [c1, r1, s1] = nodes[i], [c2, r2, s2] = nodes[i + 1];
        const [p1, p2] = tangent2d(c1, r1, s1, c2, r2, s2);
        ptsOut[i] = p1; ptsIn[i + 1] = p2;
        segs.push([p1, p2]);
        length += Math.hypot(p2[0] - p1[0], p2[1] - p1[1]);
      }
      for (let i = 1; i < nodes.length - 1; i++) {
        const [c, r, s] = nodes[i];
        const a0 = Math.atan2(ptsIn[i][1] - c[1], ptsIn[i][0] - c[0]);
        const a1 = Math.atan2(ptsOut[i][1] - c[1], ptsOut[i][0] - c[0]);
        let da = (a1 - a0) * s;
        while (da < 0) da += 2 * Math.PI;
        while (da >= 2 * Math.PI - 1e-7) da -= 2 * Math.PI;
        arcs.push([c, r, a0, da * s]);
        length += r * da;
      }
      return {segs, arcs, length};
    }

    function beltRibbonGeometry(segs, arcs, zCenter, width, thick) {
      const z0 = zCenter - width / 2, z1 = zCenter + width / 2, ht = thick / 2;
      const pts = [];
      for (let i = 0; i < segs.length; i++) {
        const [p1, p2] = segs[i];
        if (i === 0) pts.push(p1);
        pts.push(p2);
        if (i < arcs.length) {
          const [c, r, a0, da] = arcs[i];
          const steps = Math.max(4, Math.ceil(Math.abs(da) / 0.22));
          for (let k = 1; k <= steps; k++) {
            const a = a0 + da * (k / steps);
            pts.push([c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)]);
          }
        }
      }
      // Build inner/outer offset ribbon with 4 faces per segment (outer, inner, top, bottom)
      const pos = [];
      const pushQuad = (a, b, c, d) => {
        pos.push(...a, ...b, ...c, ...a, ...c, ...d);
      };
      for (let i = 0; i < pts.length - 1; i++) {
        const [x0, y0] = pts[i], [x1, y1] = pts[i + 1];
        const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy);
        if (L < 1e-4) continue;
        const nx = (-dy / L) * ht, ny = (dx / L) * ht;
        const a0 = [x0 + nx, y0 + ny, z0], a1 = [x0 + nx, y0 + ny, z1];
        const b0 = [x1 + nx, y1 + ny, z0], b1 = [x1 + nx, y1 + ny, z1];
        const c0 = [x1 - nx, y1 - ny, z0], c1 = [x1 - nx, y1 - ny, z1];
        const d0 = [x0 - nx, y0 - ny, z0], d1 = [x0 - nx, y0 - ny, z1];
        pushQuad(a0, b0, b1, a1);
        pushQuad(c0, d0, d1, c1);
        pushQuad(a1, b1, c1, d1);
        pushQuad(d0, c0, b0, a0);
      }
      const geom = new T.BufferGeometry();
      geom.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
      geom.computeVertexNormals();
      return geom;
    }

    const beltMeshA = new T.Mesh(new T.BufferGeometry(), materials.beltA);
    const beltMeshB = new T.Mesh(new T.BufferGeometry(), materials.beltB);
    shop.add(beltMeshA, beltMeshB);

    function updateBelts(x, yb) {
      const br = beltRouting, ax = br.axes;
      const yc = yb + br.y_belt;
      const xLc = x - br.clamp_half_x, xRc = x + br.clamp_half_x;
      const cLt = [ax.xjoint_toothed_offset_L[0], yb + ax.xjoint_toothed_offset_L[1]];
      const cLf = [ax.xjoint_f695_offset_L[0],    yb + ax.xjoint_f695_offset_L[1]];
      const cRt = [ax.xjoint_toothed_offset_R[0], yb + ax.xjoint_toothed_offset_R[1]];
      const cRf = [ax.xjoint_f695_offset_R[0],    yb + ax.xjoint_f695_offset_R[1]];
      const rT = br.r_toothed, rF = br.r_f695;

      const rA = routeBelt([
        [[xLc, yc], 0, 1], [cLt, rT, 1], [ax.front_idler_L, rF, -1],
        [ax.rear_single_L, rF, -1], [ax.motor_pulley_L, rT, 1], [ax.rear_double_L, rF, -1],
        [ax.rear_double_R, rF, -1], [cRf, rF, -1], [[xRc, yc], 0, 1]
      ]);
      const rB = routeBelt([
        [[xRc, yc], 0, 1], [cRt, rT, -1], [ax.front_idler_R, rF, 1],
        [ax.rear_single_R, rF, 1], [ax.motor_pulley_R, rT, -1], [ax.rear_double_R, rF, 1],
        [ax.rear_double_L, rF, 1], [cLf, rF, 1], [[xLc, yc], 0, 1]
      ]);

      beltMeshA.geometry.dispose();
      beltMeshB.geometry.dispose();
      beltMeshA.geometry = beltRibbonGeometry(rA.segs, rA.arcs, br.z_belt_A, br.belt_width, br.belt_thick);
      beltMeshB.geometry = beltRibbonGeometry(rB.segs, rB.arcs, br.z_belt_B, br.belt_width, br.belt_thick);

      // Rotate Left (A) & Right (B) 20T motor pulleys by exact CoreXY kinematics!
      if (shopPulleys.Left)  shopPulleys.Left.rotation.z  = -(x + yb) / rT;
      if (shopPulleys.Right) shopPulleys.Right.rotation.z = (-x + yb) / rT;
      return [rA.length, rB.length];
    }

    const bedCenter = travel.bed_and_probe_reach.optimal_front_shifted_300x300_bed.recommended_bed_center_Y_mm;
    const bed = new T.Group();
    zCar.add(bed);
    bed.position.set(0,bedCenter,travel.nozzle_z + .2);   // print area on the bed top (bed top at the nozzle tip at Z 0)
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
    ui.x.value = 0; ui.y.value = travel.nozzle_y;
    ui.z.max = printer.z_max; ui.z.value = 60;
    let mode = 'gantry', azimuth = .57, elevation = .49, zoom = 1;
    let playing = false, playFrame = 0, playPhase = 0, lastTick = 0;
    const explosion = {tool: 0, tensioners: 67, motors: 55};
    const stageLabel = root.querySelector('.hc-stage-label');
    const note = root.querySelector('[data-note]');
    const tensionNames = {tower:'Front tower',plate:'Tension plate',idler:'F695 idler stack',screw:'Adjuster hardware'};
    const motorNames = {mount:'Printed shells',motor:'NEMA17 stepper',pulley:'20T drive pulley',idler:'F695 idler stacks'};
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
        ? 'Full printer · Belt A (orange) / B (blue) · Bed Z ' + Number(ui.z.value).toFixed(0) + ' mm'
        : tension ? 'Front ' + ui.side.value.toLowerCase() + (ui.tensionPart.value ? ' · ' + tensionNames[ui.tensionPart.value] : ' · Belt tensioner')
        : motorView ? 'Rear ' + ui.side.value.toLowerCase() + (ui.motorPart.value ? ' · ' + motorNames[ui.motorPart.value] : ' · Stepper & idler mount')
        : ui.part.value ? ui.part.selectedOptions[0].textContent : 'Toolhead';
      const x = Number(ui.x.value), y = Number(ui.y.value);
      const yb = y - travel.nozzle_y;   // X beam centre for this nozzle Y
      beam.position.y = yb;
      head.position.set(gantry ? x : 0, gantry ? yb : 0, 0);
      if (gantry) {
        const [lA, lB] = updateBelts(x, yb);
        note.textContent = `Belt A ${lA.toFixed(2)} mm · Belt B ${lB.toFixed(2)} mm · Real motor/idler mounts & pulleys`;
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
      ui.play.textContent = 'Play path';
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
      ui.play.textContent = 'Pause';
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
      note.textContent = mode === 'tensioners' ? 'Orange tower · Teal tension plate · Steel idlers and adjuster'
        : mode === 'motors' ? 'Blue bottom shell · Purple top cap · NEMA17, 20T pulley & F695 stacks'
        : mode === 'gantry' ? ''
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
