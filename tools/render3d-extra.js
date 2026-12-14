// Offline-only renders: the RadIQ slice stack (card image) and the 3D ribbon (contact panels).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { stage, glass, glow } from '../assets/js/platform3d.js';

const load = url => new Promise(r => new THREE.TextureLoader().load(url, t => { t.colorSpace = THREE.SRGBColorSpace; r(t); }));

async function radiq(w, h) {
  const canvas = document.createElement('canvas'); canvas.width = w; canvas.height = h;
  const S = stage(canvas, w, h, 1, false, true);
  const tex = await Promise.all([1, 2, 3, 4].map(i => load(`../assets/img/mri-step${i}.jpg`)));
  const hi = await load('../assets/img/mri-clear.jpg');
  const g = new THREE.Group(); S.scene.add(g);
  const N = 5;
  for (let i = 0; i < N; i++) {
    const z = (i - (N - 1)) * 0.42;                       // front slice at z = 0
    const t = i === N - 1 ? hi : tex[Math.min(3, i)];
    const film = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ map: t, toneMapped: false, color: new THREE.Color().setScalar(0.62 + 0.38 * (i / (N - 1))) }));
    film.position.z = z; g.add(film);
    const pane = new THREE.Mesh(new THREE.BoxGeometry(1.62, 1.62, 0.035), glass({ thickness: 0.05, roughness: 0.03, iridescence: 0.35, attenuationColor: new THREE.Color('#ffffff'), attenuationDistance: Infinity, clearcoatRoughness: 0.02 }));
    pane.position.z = z + 0.03; g.add(pane);
  }
  const scan = new THREE.Mesh(new THREE.BoxGeometry(1.66, 0.006, 0.006), glow(7)); scan.position.set(0, 0.22, 0.07); g.add(scan);
  g.rotation.set(-0.28, 0.66, 0.05); g.position.set(0.35, 0.05, 0);
  g.scale.setScalar(1.55);
  S.cam.position.set(0.2, 0.1, 10); S.cam.lookAt(0, 0, 0);
  S.composer.render();
  return canvas.toDataURL('image/png');
}

function parsePath(d, sx, sy) {
  // the ribbon paths only use absolute M, C and Z
  const sp = new THREE.ShapePath(), tok = d.match(/[MCZ]|-?[\d.]+/g); let i = 0, cmd = '';
  const n = () => parseFloat(tok[i++]);
  while (i < tok.length) {
    if (/[MCZ]/.test(tok[i])) cmd = tok[i++];
    if (cmd === 'M') { sp.moveTo(n() * sx, n() * sy); cmd = 'C'; }
    else if (cmd === 'C') sp.bezierCurveTo(n() * sx, n() * sy, n() * sx, n() * sy, n() * sx, n() * sy);
    else if (cmd === 'Z') { if (sp.currentPath) sp.currentPath.closePath(); cmd = ''; }
  }
  return sp;
}

async function ribbon(w, h) {
  const svg = await (await fetch('../assets/brand/gcci-logo-teal-ink.svg')).text();
  const all = svg.match(/<clipPath id="[^"]+"><path d="([^"]+)"/)[1];
  const tones = [...svg.matchAll(/<path d="([^"]+)" fill="(#[0-9a-f]+)" fill-rule="evenodd"\/>/g)].map(m => m[1]);
  const canvas = document.createElement('canvas'); canvas.width = w; canvas.height = h;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setSize(w, h, false); renderer.toneMapping = THREE.NeutralToneMapping; renderer.setClearColor(0x000000, 0);
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  const cam = new THREE.PerspectiveCamera(26, w / h, 0.1, 100); cam.position.set(0, 0, 11);
  const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9db8ff, 1.8); rim.position.set(-5, 2, -6); scene.add(rim);
  const g = new THREE.Group(); scene.add(g);
  const S = 0.018;
  const mat = c => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: 0.22, metalness: 0.05, clearcoat: 1, clearcoatRoughness: 0.08, sheen: 0.4, sheenColor: new THREE.Color('#d8fff7'), envMapIntensity: 1.2 });
  const layer = (d, col, z, depth) => {
    const shapes = parsePath(d, S, -S).toShapes(true);
    const geo = new THREE.ExtrudeGeometry(shapes, { depth, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.035, bevelSegments: 6, curveSegments: 48 });
    const m = new THREE.Mesh(geo, mat(col)); m.position.z = z; g.add(m);
  };
  layer(all, '#17a391', 0, 0.32);
  layer(tones[0], '#0f7f71', 0.02, 0.32);
  layer(tones[1], '#0b5f56', 0.04, 0.32);
  const box = new THREE.Box3().setFromObject(g), c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
  g.children.forEach(m => m.position.sub(c));
  const piv = new THREE.Group(); scene.remove(g); piv.add(g); scene.add(piv);
  piv.scale.setScalar(3.6 / Math.max(sz.x, sz.y));
  piv.rotation.set(0.18, -0.42, 0.04);
  renderer.render(scene, cam);
  return canvas.toDataURL('image/png');
}

export async function renderExtra(kind, w, h) {
  return kind === 'radiq' ? radiq(w, h) : ribbon(w, h);
}
