// "Research in motion": a quiet field of drifting cells. As the visitor scrolls,
// one cell is found (it turns to teal glass), engaged (glowing seekers converge
// and dock), then acted on (soft pulses ripple out while the field falls away).
// Atmosphere, not a diagram.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { state, lerp, ss } from './state.js';
import { fbm } from './noise.js';

const TEAL = new THREE.Color('#16b3a0');

function blob(radius, detail, amp, seed = 0) {
  let g = new THREE.IcosahedronGeometry(1, detail);
  g.deleteAttribute('normal'); g.deleteAttribute('uv');
  g = mergeVertices(g);
  const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    const r = radius * (1 + amp * (fbm(v.x * 1.3 + seed, v.y * 1.3, v.z * 1.3) * 0.16 + fbm(v.x * 4 + seed, v.y * 4, v.z * 4, 3) * 0.03));
    p.setXYZ(i, v.x * r, v.y * r, v.z * r);
  }
  g.computeVertexNormals();
  return g;
}
function softDisc(col) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, col.replace(/[\d.]+\)$/, '1)')); gr.addColorStop(0.3, col); gr.addColorStop(1, col.replace(/[\d.]+\)$/, '0)'));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function initField(el) {
  // lighter scene on phones and low-powered devices
  const small = matchMedia('(max-width: 760px)').matches || (navigator.hardwareConcurrency || 8) <= 4;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 1.75));
  renderer.toneMapping = THREE.NeutralToneMapping;
  el.prepend(renderer.domElement);

  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  const cam = new THREE.PerspectiveCamera(34, 1, 0.1, 80);
  cam.position.set(0, 0, 13);
  const key = new THREE.DirectionalLight(0xffffff, 1.3); key.position.set(4, 6, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9fe6da, 1.8); rim.position.set(-6, 2, -5); scene.add(rim);

  /* ---- the field: many pale cells at different depths ---- */
  const N = small ? 20 : 34;
  const cellMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#eef7f5'), roughness: 0.3, sheen: 1, sheenColor: new THREE.Color('#c6f1e9'), sheenRoughness: 0.5,
    clearcoat: 0.9, clearcoatRoughness: 0.12, transparent: true, opacity: 0.78, envMapIntensity: 1.0, depthWrite: false,
  });
  const cells = new THREE.InstancedMesh(blob(1, small ? 16 : 24, 0.4, 2.2), cellMat, N);
  const items = [];
  for (let i = 0; i < N; i++) {
    let p;
    do { p = new THREE.Vector3((Math.random() - 0.5) * 22, (Math.random() - 0.5) * 12, -14 + Math.random() * 14); }
    while (p.length() < 3.4 || (Math.abs(p.x) < 3 && Math.abs(p.y) < 2.6 && p.z > -4));
    items.push({ p, s: 0.25 + Math.random() * 0.6, ph: Math.random() * 6.28, rot: new THREE.Euler(Math.random() * 3, Math.random() * 3, 0) });
  }
  scene.add(cells);

  /* ---- the target ---- */
  const target = new THREE.Group(); scene.add(target);
  const tMat = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, transmission: 1, thickness: 1.2, roughness: 0.18, ior: 1.36,
    attenuationColor: new THREE.Color('#eef7f5'), attenuationDistance: 6, clearcoat: 0.8, clearcoatRoughness: 0.1,
    iridescence: 0.5, iridescenceIOR: 1.3, envMapIntensity: 1.1,
  });
  const tCell = new THREE.Mesh(blob(1.3, small ? 40 : 64, 1.1, 5.1), tMat); target.add(tCell);
  const nMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#cfe9e4'), roughness: 0.4, sheen: 1, sheenColor: new THREE.Color('#e9fffb'), emissive: TEAL, emissiveIntensity: 0 });
  const tNuc = new THREE.Mesh(blob(0.5, 20, 1, 9.4), nMat); tNuc.position.set(0.15, 0.05, 0.1); target.add(tNuc);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDisc('rgba(31,174,156,0.45)'), transparent: true, depthWrite: false, opacity: 0 }));
  halo.scale.set(6, 6, 1); halo.position.z = -0.6; target.add(halo);

  // fine precision orbits around the target
  const orbitMat = new THREE.LineBasicMaterial({ color: 0x0d2b2a, transparent: true, opacity: 0 });
  const orbits = [1.9, 2.35, 2.9].map((r, i) => {
    const pts = []; for (let k = 0; k <= 128; k++) { const t = k / 128 * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(t) * r, Math.sin(t) * r, 0)); }
    const line = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), orbitMat);
    line.rotation.set(1.1 + i * 0.35, i * 0.6, 0); target.add(line); return line;
  });

  /* ---- seekers converging on the target ---- */
  const NS = small ? 14 : 24;
  const seekTex = softDisc('rgba(22,179,160,0.55)');
  const seekCore = new THREE.MeshBasicMaterial({ color: TEAL });
  const seekers = [];
  for (let i = 0; i < NS; i++) {
    const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.SphereGeometry(0.06, 14, 10), seekCore));
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: seekTex, transparent: true, depthWrite: false, opacity: 0.8 }));
    glow.scale.set(0.55, 0.55, 1); g.add(glow);
    const dir = new THREE.Vector3().randomDirection();
    const from = new THREE.Vector3((Math.random() - 0.5) * 20, (Math.random() - 0.5) * 11, -2 - Math.random() * 6);
    const ctrl = from.clone().multiplyScalar(0.45).add(new THREE.Vector3().randomDirection().multiplyScalar(2.5));
    g.visible = false; scene.add(g);
    seekers.push({ g, glow, from, ctrl, dir, d0: Math.random() * 0.18 });
  }

  /* ---- pulses ---- */
  const pulseMat = () => new THREE.MeshBasicMaterial({ color: TEAL, transparent: true, opacity: 0, side: THREE.BackSide, depthWrite: false });
  const pulses = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), pulseMat()); target.add(m); return m; });

  let W = 1, H = 1, visible = true, first = true;
  const fit = () => { W = el.clientWidth; H = el.clientHeight; if (!W || !H) return; renderer.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); };
  new ResizeObserver(fit).observe(el); fit();
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }, { rootMargin: '150px' }).observe(el);

  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), pos = new THREE.Vector3(), end = new THREE.Vector3();
  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  return (dt, time) => {
    if (!visible) return;
    const p = state.fieldP, sp = state.reduce ? 0 : 1, wide = cam.aspect > 1.05;
    const find = ss(0.04, 0.3, p), engage = ss(0.33, 0.62, p), act = ss(0.66, 0.85, p);

    // the field drifts, then falls away as focus narrows
    cellMat.opacity = lerp(0.78, 0.22, act);
    for (let i = 0; i < N; i++) {
      const it = items[i];
      pos.copy(it.p); pos.y += Math.sin(time * 0.25 * sp + it.ph) * 0.35; pos.x += Math.cos(time * 0.18 * sp + it.ph) * 0.25;
      pos.z -= act * 3;
      it.rot.y += dt * 0.05 * sp;
      q.setFromEuler(it.rot); sc.setScalar(it.s);
      cells.setMatrixAt(i, m4.compose(pos, q, sc));
    }
    cells.instanceMatrix.needsUpdate = true;

    // the target: placed right of the copy on wide screens, higher on phones
    target.position.set(wide ? 2.2 : 0, wide ? 0.3 : 1.6, 0);
    target.rotation.y += dt * 0.12 * sp;
    target.scale.setScalar((wide ? 1 : 0.8) * (1 + Math.sin(time * 0.8) * 0.01 * sp));
    tMat.attenuationColor.set('#eef7f5').lerp(new THREE.Color('#5fcfbf'), find);
    tMat.attenuationDistance = lerp(6, 1.8, find);
    nMat.emissiveIntensity = find * 0.25 + act * (0.35 + 0.25 * Math.sin(time * 3));
    halo.material.opacity = find * 0.35 + act * 0.3;
    orbitMat.opacity = find * 0.16;
    orbits.forEach((o, i) => { o.rotation.z += dt * (0.08 + i * 0.05) * sp * (i % 2 ? -1 : 1); });

    // seekers arc in and dock on the surface
    target.updateMatrixWorld();
    for (const s of seekers) {
      const k = ss(0.3 + s.d0, 0.62 + s.d0 * 0.6, p);
      s.g.visible = k > 0.001;
      if (!s.g.visible) continue;
      end.copy(s.dir).multiplyScalar(1.38).applyMatrix4(target.matrixWorld);
      const e = ease(k);
      pos.copy(s.from).multiplyScalar((1 - e) * (1 - e)).addScaledVector(s.ctrl, 2 * (1 - e) * e).addScaledVector(end, e * e);
      s.g.position.copy(pos);
      const docked = k > 0.98;
      s.glow.material.opacity = docked ? 0.6 + 0.35 * Math.sin(time * 4 + s.d0 * 40) : 0.75;
      s.g.scale.setScalar(docked ? 0.85 : 1);
    }

    // act: soft pulses ripple outward
    pulses.forEach((m, i) => {
      const t = ((time * 0.35 * sp + i / 3) % 1);
      m.scale.setScalar(1.35 + t * 3.2);
      m.material.opacity = act * (1 - t) * 0.12;
    });

    // camera: slow approach, slight parallax
    const z = lerp(13, 8.5, ss(0.0, 0.9, p));
    cam.position.x = lerp(cam.position.x, state.ptr.x * 0.5 + (wide ? 0.8 : 0) * ss(0.2, 0.9, p), 0.05);
    cam.position.y = lerp(cam.position.y, -state.ptr.y * 0.3, 0.05);
    cam.position.z = lerp(cam.position.z, z, 0.08);
    cam.lookAt(wide ? lerp(0.6, 1.6, ss(0.2, 0.9, p)) : 0, wide ? 0.1 : 0.9, 0);

    renderer.render(scene, cam);
    if (first) { first = false; el.classList.add('ready'); }
  };
}
