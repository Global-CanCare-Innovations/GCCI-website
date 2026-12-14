// Signature 3D objects for the innovation platforms, made in the same studio as
// the hero cell: physical glass, room-environment lighting, bloom on anything
// "active", soft bokeh and film grain.
//   initPlatform(el, kind)  live scene for a platform page (kind: cgt | rad | imm | clin)
//   renderStill(kind, w, h) one high-quality frame as a data URL (used to make card images)
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { mergeVertices, mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { state, lerp, clamp } from './state.js';
import { fbm } from './noise.js';

const UP = new THREE.Vector3(0, 1, 0);
const TEAL = new THREE.Color('#16b3a0');
const INK = new THREE.Color('#245b56');
const PALE = new THREE.Color('#e4f1ee');

/* ------------------------------------------------------------------ studio */
function softDisc(inner, outer) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, inner); gr.addColorStop(0.55, inner.replace(/[\d.]+\)$/, '0.35)')); gr.addColorStop(1, outer);
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function backdrop() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 640;
  const g = c.getContext('2d');
  const lin = g.createLinearGradient(0, 0, 0, 640);
  lin.addColorStop(0, '#f8fcfb'); lin.addColorStop(1, '#e3eeec');
  g.fillStyle = lin; g.fillRect(0, 0, 1024, 640);
  const glow = (x, y, r, col) => { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, col); gr.addColorStop(1, col.replace(/[\d.]+\)$/, '0)')); g.fillStyle = gr; g.fillRect(0, 0, 1024, 640); };
  glow(180, 120, 520, 'rgba(196,240,231,0.95)');
  glow(700, 300, 320, 'rgba(255,255,255,0.9)');
  glow(940, 640, 520, 'rgba(126,196,186,0.42)');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const glass = (o = {}) => new THREE.MeshPhysicalMaterial(Object.assign({
  color: 0xffffff, transmission: 1, thickness: 1.1, roughness: 0.16, ior: 1.38,
  attenuationColor: new THREE.Color('#8fdccf'), attenuationDistance: 2.4,
  clearcoat: 0.8, clearcoatRoughness: 0.1, iridescence: 0.5, iridescenceIOR: 1.3,
  iridescenceThicknessRange: [120, 420], specularIntensity: 0.9, envMapIntensity: 1.15,
}, o));
const glow = (k = 14) => new THREE.MeshBasicMaterial({ color: TEAL.clone().multiplyScalar(k) });

function trailMaterial(DPR, size = 9) {
  return new THREE.ShaderMaterial({
    uniforms: { uC: { value: TEAL.clone().multiplyScalar(1.4) }, uPR: { value: DPR } },
    vertexShader: `attribute float aT;varying float vT;uniform float uPR;
      void main(){vT=aT;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;
      gl_PointSize=mix(1.2,${size.toFixed(1)},aT*aT)*uPR*(10./-mv.z);}`,
    fragmentShader: `uniform vec3 uC;varying float vT;
      void main(){float d=length(gl_PointCoord-.5);float a=(1.-smoothstep(.15,.5,d))*vT*vT*.55;if(a<.01)discard;gl_FragColor=vec4(uC,a);}`,
    transparent: true, depthWrite: false,
  });
}
function makeTrail(parent, mat, TL = 22) {
  const g = new THREE.BufferGeometry();
  const tp = new Float32Array(TL * 3), ta = new Float32Array(TL);
  for (let k = 0; k < TL; k++) ta[k] = k / (TL - 1);
  g.setAttribute('position', new THREE.BufferAttribute(tp, 3));
  g.setAttribute('aT', new THREE.BufferAttribute(ta, 1));
  const pts = new THREE.Points(g, mat); pts.frustumCulled = false; parent.add(pts);
  let fresh = true;
  return {
    pts, reset() { fresh = true; },
    push(p) {
      if (fresh) { for (let k = 0; k < TL; k++) tp.set([p.x, p.y, p.z], k * 3); fresh = false; }
      tp.copyWithin(0, 3); tp.set([p.x, p.y, p.z], (TL - 1) * 3); g.attributes.position.needsUpdate = true;
    },
  };
}

const disp = (x, y, z) => fbm(x * 1.15 + 3.1, y * 1.15, z * 1.15) * 0.22 + fbm(x * 4.2 + 1, y * 4.2, z * 4.2, 3) * 0.035;
function blob(radius, detail, amp, seed = 0) {
  let g = new THREE.IcosahedronGeometry(1, detail);
  g.deleteAttribute('normal'); g.deleteAttribute('uv');
  g = mergeVertices(g);
  const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    const r = radius * (1 + amp * disp(v.x + seed, v.y, v.z));
    p.setXYZ(i, v.x * r, v.y * r, v.z * r);
  }
  g.computeVertexNormals();
  return g;
}
const rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();

/* ------------------------------------------------------------------ objects */
// 01 Cell & Gene Therapy: an engineered immune cell, CAR receptors facing a target cell;
// activation signals cross the gap and light the target's antigens.
function buildCGT(ctx) {
  const { small, DPR } = ctx;
  const g = new THREE.Group();
  const R = 1.15;
  const t = new THREE.Group(); t.position.set(-0.55, 0.22, 0); g.add(t);
  t.add(new THREE.Mesh(blob(R, small ? 36 : 64, 0.9), glass()));
  const nuc = new THREE.Mesh(blob(0.5, 20, 0.6, 4.2), new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#3f9e93'), roughness: 0.42, sheen: 1, sheenColor: new THREE.Color('#d8fff7'), clearcoat: 0.3 }));
  nuc.position.set(-0.12, 0.05, 0.05); t.add(nuc);
  // CAR receptor: stalk + two arms + glowing binder tips
  const stalk = new THREE.CylinderGeometry(0.011, 0.016, 0.075, 8); stalk.translate(0, 0.037, 0);
  const arm = new THREE.CylinderGeometry(0.008, 0.009, 0.05, 6); arm.translate(0, 0.025, 0);
  const aL = arm.clone().rotateZ(0.55).translate(0, 0.072, 0), aR = arm.clone().rotateZ(-0.55).translate(0, 0.072, 0);
  const tL = new THREE.SphereGeometry(0.014, 10, 8).translate(-0.026, 0.118, 0), tR = new THREE.SphereGeometry(0.014, 10, 8).translate(0.026, 0.118, 0);
  const NR = small ? 110 : 190;
  const recs = new THREE.InstancedMesh(mergeGeometries([stalk, aL, aR, tL, tR]), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.4, clearcoat: 0.5, envMapIntensity: 0.8 }), NR);
  const recN = [], base = [], m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  for (let i = 0; i < NR; i++) {
    const y = 1 - (i + 0.5) / NR * 2, r = Math.sqrt(1 - y * y), th = i * 2.39996;
    const n = new THREE.Vector3(Math.cos(th) * r, y, Math.sin(th) * r);
    const rad = R * (1 + 0.9 * disp(n.x, n.y, n.z)) - 0.01;
    q.setFromUnitVectors(UP, n); const s = 0.75 + rnd() * 0.35; sc.set(s, s, s);
    recs.setMatrixAt(i, m4.compose(n.clone().multiplyScalar(rad), q, sc));
    const c = i % 6 === 0 ? INK : PALE; base.push(c); recs.setColorAt(i, c); recN.push(n);
  }
  t.add(recs);
  // target cell: satin, with antigens
  const tg = new THREE.Group(); tg.position.set(1.55, -0.72, -0.3); g.add(tg);
  tg.add(new THREE.Mesh(blob(0.55, small ? 20 : 32, 1.1, 9.1), new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#cfdedb'), roughness: 0.5, sheen: 0.6, sheenColor: new THREE.Color('#ffffff'), clearcoat: 0.3 })));
  const NA = 46, ant = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 12, 10), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.35, clearcoat: 0.6 }), NA);
  const antN = [], heat = new Float32Array(NA);
  for (let i = 0; i < NA; i++) {
    const y = 1 - (i + 0.5) / NA * 2, r = Math.sqrt(1 - y * y), th = i * 2.39996;
    const n = new THREE.Vector3(Math.cos(th) * r, y, Math.sin(th) * r);
    ant.setMatrixAt(i, m4.compose(n.clone().multiplyScalar(0.55 * (1 + 1.1 * disp(n.x + 9.1, n.y, n.z)) + 0.01), q.identity(), sc.set(1, 1, 1)));
    ant.setColorAt(i, INK); antN.push(n);
  }
  tg.add(ant);
  // signals crossing the synapse
  const tmat = trailMaterial(DPR, 10), core = new THREE.SphereGeometry(0.036, 12, 10), gm = glow(18);
  const sig = [];
  for (let i = 0; i < (small ? 4 : 6); i++) {
    const m = new THREE.Mesh(core, gm); g.add(m);
    sig.push({ m, tr: makeTrail(g, tmat, 18), t: rnd() * 2, dur: 1.4 + rnd() * 0.6, a: new THREE.Vector3(), b: new THREE.Vector3(), c: new THREE.Vector3(), k: 0 });
  }
  const tw = new THREE.Vector3(), aw = new THREE.Vector3(), col = new THREE.Color();
  const spawn = s => {
    // start on a receptor facing the target, end on an antigen facing the T cell
    let best = 0, bd = -9;
    for (let k = 0; k < 12; k++) { const i = rnd() * NR | 0; tw.copy(recN[i]).applyQuaternion(t.quaternion); const d = tw.x * 0.8 - tw.y * 0.5; if (d > bd) { bd = d; best = i; } }
    s.a.copy(recN[best]).multiplyScalar(R + 0.12).applyQuaternion(t.quaternion).add(t.position);
    let bi = 0; bd = -9;
    for (let k = 0; k < 12; k++) { const i = rnd() * NA | 0; aw.copy(antN[i]).applyQuaternion(tg.quaternion); const d = -aw.x * 0.8 + aw.y * 0.5; if (d > bd) { bd = d; bi = i; } }
    s.k = bi; s.b.copy(antN[bi]).multiplyScalar(0.6).applyQuaternion(tg.quaternion).add(tg.position);
    s.c.copy(s.a).lerp(s.b, 0.5).add(new THREE.Vector3(0, 0.25, 0.35));
    s.t = 0; s.tr.reset();
  };
  sig.forEach(spawn);
  const p = new THREE.Vector3();
  return {
    group: g, radius: 2.25,
    update(dt, time, sp) {
      t.rotation.y += dt * 0.08 * sp; t.rotation.x = 0.15 + Math.sin(time * 0.3) * 0.06;
      tg.rotation.y -= dt * 0.1 * sp; nuc.rotation.y -= dt * 0.05 * sp;
      tg.position.y = -0.72 + Math.sin(time * 0.6) * 0.03 * sp;
      for (const s of sig) {
        s.t += dt * sp;
        const e = clamp(s.t / s.dur, 0, 1), ee = e * e * (3 - 2 * e);
        p.copy(s.a).multiplyScalar((1 - ee) * (1 - ee)).addScaledVector(s.c, 2 * (1 - ee) * ee).addScaledVector(s.b, ee * ee);
        s.m.position.copy(p); s.m.scale.setScalar(e < 1 ? 1 : Math.max(0, 1 - (s.t - s.dur) * 3)); s.tr.push(p);
        if (e >= 1) heat[s.k] = Math.min(1, heat[s.k] + dt * 4);
        if (s.t > s.dur + 0.5) spawn(s);
      }
      for (let i = 0; i < NA; i++) { heat[i] = Math.max(0, heat[i] - dt * 0.35); ant.setColorAt(i, col.copy(INK).lerp(TEAL.clone().multiplyScalar(2.2), heat[i])); }
      ant.instanceColor.needsUpdate = true;
    },
  };
}

// 02 Radiopharmaceuticals: a glass isotope shell around a glowing core, electrons on
// orbits, and decay particles streaking out.
function buildRad(ctx) {
  const { small, DPR } = ctx;
  const g = new THREE.Group();
  g.add(new THREE.Mesh(blob(0.95, small ? 30 : 56, 0.3, 2.2), glass({ thickness: 0.55, attenuationDistance: 5, roughness: 0.08 })));
  const core = new THREE.Mesh(new THREE.SphereGeometry(0.24, 32, 24), glow(18)); g.add(core);
  const shellIn = new THREE.Mesh(new THREE.IcosahedronGeometry(0.42, 2), new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#3f9e93'), roughness: 0.3, wireframe: true, transparent: true, opacity: 0.35 })); g.add(shellIn);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDisc('rgba(22,179,160,0.55)', 'rgba(22,179,160,0)'), transparent: true, depthWrite: false })); halo.scale.set(2.2, 2.2, 1); g.add(halo);
  const tmat = trailMaterial(DPR, 11), eGeo = new THREE.SphereGeometry(0.05, 14, 12), gm = glow(18);
  const ringMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#7fcbbf'), roughness: 0.15, clearcoat: 1, metalness: 0.1 });
  const orbits = [];
  [[1.55, 0.35, 0.1], [1.75, -0.9, 0.7], [1.38, 1.25, -0.5]].forEach(([r, rx, rz], i) => {
    const o = new THREE.Group(); o.rotation.set(rx, 0, rz); g.add(o);
    o.add(new THREE.Mesh(new THREE.TorusGeometry(r, 0.011, 10, 200), ringMat));
    const e = new THREE.Mesh(eGeo, gm); o.add(e);
    orbits.push({ o, e, r, a: i * 2.1, w: 0.7 + i * 0.25, tr: makeTrail(g, tmat, 26) });
  });
  const ND = small ? 8 : 14, dec = [];
  for (let i = 0; i < ND; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), gm); g.add(m);
    dec.push({ m, tr: makeTrail(g, tmat, 14), d: new THREE.Vector3().randomDirection(), t: rnd() * 2.4, dur: 1.2 + rnd() * 0.8 });
  }
  const w = new THREE.Vector3();
  return {
    group: g, radius: 1.95,
    update(dt, time, sp) {
      g.rotation.y += dt * 0.05 * sp;
      core.scale.setScalar(1 + Math.sin(time * 2.2) * 0.06 * sp); shellIn.rotation.x += dt * 0.2 * sp; shellIn.rotation.y -= dt * 0.15 * sp;
      for (const o of orbits) {
        o.a += dt * o.w * sp;
        o.e.position.set(Math.cos(o.a) * o.r, Math.sin(o.a) * o.r, 0);
        o.e.getWorldPosition(w); g.worldToLocal(w); o.tr.push(w);
      }
      for (const d of dec) {
        d.t += dt * sp;
        if (d.t > d.dur + 0.6) { d.t = 0; d.d.randomDirection(); d.tr.reset(); }
        const e = clamp(d.t / d.dur, 0, 1);
        w.copy(d.d).multiplyScalar(0.2 + e * 2.4);
        d.m.position.copy(w); d.m.scale.setScalar(e < 1 ? 1 - e * 0.6 : 0); d.tr.push(w);
      }
    },
  };
}

// 03 Immunotherapy: a glass antibody (IgG): lobed heavy and light chains, glowing binding tips.
function lobedTube(len, r, lobes, seg = 64, rad = 32) {
  // a smooth chain of rounded domains, built as a lathe profile along +y
  const pts = [];
  for (let i = 0; i <= seg; i++) {
    const u = i / seg;
    const bead = Math.pow(Math.sin(Math.PI * lobes * u), 2);
    const cap = Math.pow(Math.sin(Math.PI * u), 0.35);
    pts.push(new THREE.Vector2(Math.max(0.001, r * (0.58 + 0.42 * bead) * cap), (u - 0.5) * len));
  }
  const g = new THREE.LatheGeometry(pts, rad);
  g.computeVertexNormals();
  return g;
}
function buildImm(ctx) {
  const { DPR } = ctx;
  const g = new THREE.Group();
  const heavy = glass({ thickness: 0.9, attenuationDistance: 1.6 });
  const light = glass({ thickness: 0.7, attenuationColor: new THREE.Color('#b6e8de'), attenuationDistance: 2.2, iridescence: 0.7 });
  const place = (geo, mat, from, to, off = new THREE.Vector3()) => {
    const m = new THREE.Mesh(geo, mat);
    const dir = to.clone().sub(from); const len = dir.length();
    m.position.copy(from).add(to).multiplyScalar(0.5).add(off);
    m.quaternion.setFromUnitVectors(UP, dir.normalize());
    g.add(m); return m;
  };
  const hinge = new THREE.Vector3(0, 0.05, 0);
  // Fc stem: two heavy chains side by side
  [-0.15, 0.15].forEach(x => place(lobedTube(1.45, 0.2, 2), heavy, new THREE.Vector3(x, -1.5, 0), new THREE.Vector3(x * 0.55, hinge.y + 0.02, 0)));
  // Fab arms: heavy + light chain each
  const tips = [];
  [-1, 1].forEach(sgn => {
    const end = new THREE.Vector3(sgn * 1.0, 1.25, 0.05);
    const dir = end.clone().sub(hinge).normalize();
    const perp = new THREE.Vector3(-dir.y, dir.x, 0).multiplyScalar(sgn * -1);
    place(lobedTube(1.45, 0.19, 2), heavy, hinge.clone().addScaledVector(dir, -0.05), end.clone().addScaledVector(perp, 0.02));
    place(lobedTube(1.1, 0.15, 2), light, hinge.clone().addScaledVector(dir, 0.42).addScaledVector(perp, 0.31), end.clone().addScaledVector(dir, 0.1).addScaledVector(perp, 0.31));
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.08, 20, 16), glow(12));
    tip.position.copy(end).addScaledVector(dir, 0.12).addScaledVector(perp, 0.14); g.add(tip); tips.push(tip);
  });
  // hinge
  const hm = new THREE.Mesh(new THREE.SphereGeometry(0.13, 24, 18), new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#3f9e93'), roughness: 0.4, sheen: 1, sheenColor: new THREE.Color('#d8fff7') }));
  hm.position.copy(hinge); g.add(hm);
  // antigens drifting toward the tips
  const tmat = trailMaterial(DPR, 7), gm = glow(12), ag = [];
  tips.forEach((tip, i) => {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.06, 1), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.3, clearcoat: 0.8 })); g.add(m);
    ag.push({ m, tip, t: i * 1.6, from: new THREE.Vector3() });
  });
  const halo = tips.map(tp => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDisc('rgba(22,179,160,0.6)', 'rgba(22,179,160,0)'), transparent: true, depthWrite: false })); s.position.copy(tp.position); s.scale.set(0.6, 0.6, 1); g.add(s); return s; });
  return {
    group: g, radius: 1.95, center: new THREE.Vector3(0, -0.05, 0),
    update(dt, time, sp) {
      g.rotation.y = Math.sin(time * 0.25) * 0.45 * (sp ? 1 : 0) + 0.15;
      g.rotation.z = Math.sin(time * 0.4) * 0.04 * sp;
      for (const a of ag) {
        a.t += dt * sp;
        const T = 3.2, e = (a.t % T) / T;
        if (a.t % T < dt * sp + 1e-4) a.from.set(a.tip.position.x * 2.2, a.tip.position.y + 0.9, 0.6);
        a.m.position.copy(a.from).lerp(a.tip.position, Math.min(1, e * 1.4));
        a.m.scale.setScalar(e > 0.85 ? (1 - e) / 0.15 : 1);
      }
      halo.forEach((h, i) => { const s = 0.55 + 0.12 * Math.sin(time * 2 + i * 1.7) * sp; h.scale.set(s, s, 1); });
    },
  };
}

// 05 Clinical R&D: a network of glass sites; pulses run outward from the hub.
function buildClin(ctx) {
  const { small, DPR } = ctx;
  const g = new THREE.Group();
  const P = [[0, 0, 0, 0.34], [-1.25, 0.55, 0.2, 0.2], [1.2, 0.75, -0.1, 0.22], [1.45, -0.55, 0.3, 0.17], [0.4, -1.25, -0.2, 0.18], [-1.0, -0.95, 0.35, 0.2],
    [-1.95, -0.1, -0.4, 0.11], [-0.3, 1.45, -0.3, 0.13], [2.05, 0.1, -0.5, 0.1], [1.55, -1.45, -0.4, 0.1], [-1.85, -1.4, -0.3, 0.09], [0.6, 1.6, 0.4, 0.1], [-0.4, -1.9, 0.3, 0.09]];
  const E = [[0, 1], [0, 2], [0, 3], [0, 4], [0, 5], [1, 6], [1, 7], [2, 7], [2, 8], [3, 8], [3, 9], [4, 9], [5, 10], [4, 12], [5, 6], [2, 11]];
  const nodes = P.map(([x, y, z, r], i) => {
    r *= 1.35; const m = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 36), i === 0 ? glass({ thickness: 0.9 }) : glass({ thickness: r * 3, iridescence: 0.6 }));
    m.position.set(x, y, z); g.add(m);
    const c = new THREE.Mesh(new THREE.SphereGeometry(r * (i === 0 ? 0.42 : 0.32), 20, 16), i === 0 ? glow(9) : new THREE.MeshPhysicalMaterial({ color: INK, roughness: 0.4 }));
    c.position.copy(m.position); g.add(c);
    return { m, c, heat: 0 };
  });
  const lineMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#8fcfc4'), transparent: true, opacity: 0.85 });
  const curves = E.map(([a, b]) => {
    const A = nodes[a].m.position, B = nodes[b].m.position;
    const mid = A.clone().lerp(B, 0.5).add(new THREE.Vector3(0, 0, 0.35));
    const cv = new THREE.QuadraticBezierCurve3(A.clone(), mid, B.clone());
    g.add(new THREE.Mesh(new THREE.TubeGeometry(cv, 40, 0.007, 6, false), lineMat));
    return { cv, a, b };
  });
  const tmat = trailMaterial(DPR, 7), gm = glow(14), pulses = [];
  const NP = small ? 6 : 10;
  for (let i = 0; i < NP; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 10), gm); g.add(m);
    pulses.push({ m, tr: makeTrail(g, tmat, 16), e: rnd() * curves.length | 0, t: rnd(), dur: 1.1 + rnd() * 0.6 });
  }
  const p = new THREE.Vector3(), col = new THREE.Color();
  return {
    group: g, radius: 2.3,
    update(dt, time, sp) {
      g.rotation.y = Math.sin(time * 0.18) * 0.35 * (sp ? 1 : 0) - 0.15;
      g.rotation.x = 0.18 + Math.sin(time * 0.23) * 0.05 * sp;
      for (const q of pulses) {
        q.t += dt * sp / q.dur;
        if (q.t >= 1) {
          nodes[curves[q.e].b].heat = 1;
          const nxt = curves.filter(c => c.a === curves[q.e].b);
          q.e = nxt.length && rnd() < 0.7 ? curves.indexOf(nxt[rnd() * nxt.length | 0]) : curves.findIndex(c => c.a === 0 && rnd() < 0.3) >= 0 ? (rnd() * 5 | 0) : 0;
          q.t = 0; q.tr.reset();
        }
        curves[q.e].cv.getPoint(q.t, p); q.m.position.copy(p); q.tr.push(p);
      }
      nodes.forEach((n, i) => {
        if (i === 0) { n.c.scale.setScalar(1 + Math.sin(time * 2) * 0.08 * sp); return; }
        n.heat = Math.max(0, n.heat - dt * 0.6);
        n.c.material.color.copy(col.copy(INK).lerp(TEAL.clone().multiplyScalar(2.4), n.heat));
      });
    },
  };
}

const BUILD = { cgt: buildCGT, rad: buildRad, imm: buildImm, clin: buildClin };

/* ------------------------------------------------------------------ stage */
function stage(canvas, W, H, DPR, small, still = false) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: still, powerPreference: 'high-performance', preserveDrawingBuffer: still });
  renderer.setPixelRatio(DPR); renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.NeutralToneMapping;
  const scene = new THREE.Scene();
  scene.background = backdrop();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  const cam = new THREE.PerspectiveCamera(28, W / H, 0.1, 80); cam.position.set(0, 0, 10);
  const key = new THREE.DirectionalLight(0xffffff, 1.4); key.position.set(4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9db8ff, 2.4); rim.position.set(-5, 2, -6); scene.add(rim);
  // atmosphere
  const bt = softDisc('rgba(255,255,255,0.9)', 'rgba(255,255,255,0)'), bb = softDisc('rgba(110,210,195,0.32)', 'rgba(110,210,195,0)');
  const bokeh = [];
  for (let i = 0; i < (small ? 26 : 44); i++) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: i % 6 ? bt : bb, transparent: true, depthWrite: false, opacity: 0.25 + rnd() * 0.45 }));
    const z = -9 + rnd() * 12; sp.position.set((rnd() - 0.5) * 16, (rnd() - 0.5) * 9, z);
    const s = 0.08 + rnd() * (z > 0 ? 0.8 : 0.32); sp.scale.set(s, s, 1); sp.userData.v = 0.03 + rnd() * 0.08;
    scene.add(sp); bokeh.push(sp);
  }
  const dg = new THREE.BufferGeometry(), dp = new Float32Array(600 * 3);
  for (let i = 0; i < dp.length; i += 3) { dp[i] = (rnd() - 0.5) * 16; dp[i + 1] = (rnd() - 0.5) * 9; dp[i + 2] = -6 + rnd() * 8; }
  dg.setAttribute('position', new THREE.BufferAttribute(dp, 3));
  scene.add(new THREE.Points(dg, new THREE.PointsMaterial({ color: 0x0d2b2a, size: 1.5, sizeAttenuation: false, transparent: true, opacity: 0.25, depthWrite: false })));
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, cam));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(256, 256), 0.7, 0.6, 1.6));
  composer.addPass(new OutputPass());
  const grain = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uT: { value: 0 } },
    vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D tDiffuse;uniform float uT;varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){vec4 c=texture2D(tDiffuse,vUv);c.rgb+=(h(vUv*1123.+fract(uT))-.5)*.028;
        c.rgb*=mix(1.,.94,smoothstep(.4,.98,length((vUv-.5)*vec2(1.1,1.))));gl_FragColor=c;}`,
  });
  composer.addPass(grain);
  composer.setPixelRatio(DPR); composer.setSize(W, H);
  return { renderer, scene, cam, composer, grain, bokeh };
}

/* live scene behind a platform page hero; the object sits over the .vis box */
export function initPlatform(el, kind) {
  const small = matchMedia('(max-width: 760px)').matches || (navigator.hardwareConcurrency || 8) <= 4;
  const DPR = Math.min(devicePixelRatio, small ? 1.5 : 1.75);
  const canvas = document.createElement('canvas'); el.prepend(canvas);
  const S = stage(canvas, el.clientWidth || 1, el.clientHeight || 1, DPR, small);
  const obj = BUILD[kind]({ small, DPR }); S.scene.add(obj.group);
  const host = el.closest('.phero'), vis = host && host.querySelector('.vis');
  let W = 1, H = 1, visible = true, first = true;
  const fit = () => {
    W = el.clientWidth; H = el.clientHeight; if (!W || !H) return;
    S.renderer.setSize(W, H, false); S.composer.setSize(W, H);
    S.cam.aspect = W / H; S.cam.updateProjectionMatrix();
  };
  new ResizeObserver(fit).observe(el); fit();
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }, { rootMargin: '120px' }).observe(el);
  const target = new THREE.Vector3(); let tS = 1;
  return (dt, time) => {
    if (!visible) return;
    const sp = state.reduce ? 0 : 1;
    // place the object over the .vis box, sized to it
    const halfH = Math.tan(THREE.MathUtils.degToRad(S.cam.fov / 2)) * 10, halfW = halfH * S.cam.aspect;
    if (vis) {
      const er = el.getBoundingClientRect(), vr = vis.getBoundingClientRect();
      const cx = (vr.left + vr.width / 2 - er.left) / W, cy = (vr.top + vr.height / 2 - er.top) / H;
      target.set((cx * 2 - 1) * halfW, -(cy * 2 - 1) * halfH, 0);
      const px = Math.min(vr.width, vr.height) * 0.52;
      tS = (px / H) * 2 * halfH / obj.radius;
    }
    if (obj.center) target.sub(obj.center.clone().multiplyScalar(tS));
    obj.group.position.lerp(target, first ? 1 : 0.12);
    obj.group.scale.setScalar(first ? tS : lerp(obj.group.scale.x, tS, 0.12));
    S.cam.position.x = lerp(S.cam.position.x, state.ptr.x * 0.3, 0.04);
    S.cam.position.y = lerp(S.cam.position.y, -state.ptr.y * 0.2, 0.04);
    S.cam.lookAt(0, 0, 0);
    obj.update(dt, time, sp);
    for (const s of S.bokeh) { s.position.y += s.userData.v * dt * sp; if (s.position.y > 5) s.position.y = -5; }
    S.grain.uniforms.uT.value = time;
    S.composer.render();
    if (first) { first = false; el.classList.add('ready'); }
  };
}

/* one still frame, for card images */
export async function renderStill(kind, w, h, t = 6) {
  const canvas = document.createElement('canvas'); canvas.width = w; canvas.height = h;
  const S = stage(canvas, w, h, 1, false, true);
  const obj = BUILD[kind]({ small: false, DPR: 1 }); S.scene.add(obj.group);
  const halfH = Math.tan(THREE.MathUtils.degToRad(14)) * 10;
  obj.group.scale.setScalar(halfH * 0.95 / obj.radius);
  if (obj.center) obj.group.position.copy(obj.center).multiplyScalar(-obj.group.scale.x);
  S.cam.position.set(0.25, 0.15, 10); S.cam.lookAt(0, 0, 0);
  for (let i = 0; i < t * 30; i++) obj.update(1 / 30, i / 30, 1);  // let trails and pulses develop
  S.composer.render();
  return canvas.toDataURL('image/png');
}
export { stage, glass, glow, softDisc };
