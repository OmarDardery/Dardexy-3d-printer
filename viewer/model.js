// Builds the printer in three.js from assembly.json (written by build.py). Used by the 3D model page (viewer.js)
// and by the site's pictures (web/render/scene.js), so both always show the same CAD.
import * as T from 'three';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export const vec = (...xyz) => new T.Vector3(...xyz);

/** @param colorOf (cssToken, fallback) -> colour for one material */
export async function buildModel({ meshes: payload, travel, tensioners, motors, beltRouting, printer }, colorOf) {
  const shop = new T.Group(), beam = new T.Group(), head = new T.Group();
  const detail = new T.Group(), motorDetail = new T.Group();
  const tokens = {
    main:['--blue','#447eae'], clamp:['--purple','#816ba5'], shroud:['--green','#35877d'],
    duct:['--orange','#d7793f'], probe:['--yellow','#aa8a3f'], metal:['--muted-foreground','#8895a3'],
    plastic:['--secondary-foreground','#495665'], bright:['--foreground','#8398a9'],
    beltA:['--belt-a','#f4eee1'], beltB:['--belt-b','#5b92ff']
  };
  const materials = {};
  for (const id of Object.keys(tokens)) {
    materials[id] = new T.MeshStandardMaterial({
      roughness: id.startsWith('belt') ? .55 : .68,
      side: T.DoubleSide
    });
  }
  function applyTheme() {
    for (const [id, [token, fallback]] of Object.entries(tokens)) materials[id].color.set(colorOf(token, fallback));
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
    mesh.name = name;
    group.add(mesh);
    if (group === head) tracked.push({mesh, select, spread:vec(...spread)});
    return mesh;
  }
  attach('OwnPlate','main',head,'OwnPlate',[0,20,25]);
  attach('OwnClamp','clamp',head,'OwnClamp',[0,-22,0]);
  attach('OwnShroud','shroud',head,'OwnShroud',[0,-65,0]);
  attach('OwnDuct','duct',head,'OwnDuct',[28,0,-35]);
  attach('Hotend','metal',head,'hotend',[0,-42,-45]);
  attach('M12_probe','probe',head,'probe',[-35,0,-35]);
  attach('Fan_4010','plastic',head,'fan',[0,-105,0]);
  attach('FanRotor','metal',head,'fan',[0,-105,0]);
  attach('Blower_5015','plastic',head,'blower',[55,0,10]);
  attach('MGN12H_carriage','metal',head,'rail',[0,16,-18]);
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
    for (const tier of ['Bottom','Top']) attach('XJoint_'+side+'_'+tier,'main',beam);
  }
  attach('XJointIdlers','metal',beam);
  attach('XJointPins','bright',beam);
  attach('XJointSpacers','shroud',beam);

  function block(group, size, pos, material) {
    const obj = new T.Mesh(new T.BoxGeometry(...size), materials[material]);
    obj.name = 'rail';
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
    obj.name = 'profile';
    obj.position.set(...pos);
    group.add(obj);
    return obj;
  }
  // Frame: top layer Y members run through the corners (Mercury), X members between them;
  // bottom layer X and Y members fit between the 400 mm full-height uprights
  const fy = travel.frame_y_out, [yr0, yr1] = travel.y_rail;
  const fx = travel.frame_x_out, xr = fx/2 - 10, xIn = fx - 40, xRail = travel.x_rail;
  const zTop = -29.85, zBot = zTop - (printer.frame_h - 20), hy = fy/2 - 10;
  for (const x of [-xr,xr]) profile(shop,'y',fy,[x,0,zTop]);
  for (const y of [-hy, hy]) profile(shop,'x',xIn,[0,y,zTop]);
  for (const y of [-hy, hy]) profile(shop,'x',xIn,[0,y,zBot]);
  for (const x of [-xr,xr]) profile(shop,'y',fy-40,[x,0,zBot]);
  for (const x of [-xr,xr]) for (const y of [-hy,hy]) profile(shop,"z",printer.frame_h-20,[x,y,(zTop+zBot)/2-10]);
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
  beltMeshA.name = 'beltA'; beltMeshB.name = 'beltB';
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
  return { groups: { shop, beam, head, detail, motorDetail }, zCar, bed, materials, alu, meshes, tracked, detailParts, motorParts,
           updateBelts, updateBed, applyTheme, bedCenter, beltMeshA, beltMeshB };
}
