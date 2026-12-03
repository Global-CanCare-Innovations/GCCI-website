// Pinned radiopharma story: target -> vector -> chelator -> isotope -> range & toxicity.
// (Ported from the v1 prototype; full material upgrade to follow the hero.)
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { state, lerp, clamp, ss, back } from './state.js';

const V = THREE.Vector3, UP = new V(0, 1, 0);
const INK = new THREE.Color(0x0b2531), BLUE = new THREE.Color(0x4d6fd6);

const VS = `uniform float uTime;uniform float uAmp;varying vec3 vN;varying vec3 vV;varying float vD;
float n3(vec3 p){return sin(p.x*2.1+uTime*.6)*sin(p.y*2.7+uTime*.5)*sin(p.z*2.3+uTime*.7);}
void main(){vec3 p=position;float d=n3(p*1.3)*.5+n3(p*3.1+1.7)*.25;p+=normal*d*uAmp;vD=d;
vec4 mv=modelViewMatrix*vec4(p,1.);vV=normalize(-mv.xyz);vN=normalize(normalMatrix*normal);gl_Position=projectionMatrix*mv;}`;
const FS = `uniform vec3 uBase;uniform vec3 uRim;uniform float uGlow;varying vec3 vN;varying vec3 vV;varying float vD;
void main(){float f=pow(1.-max(dot(vN,vV),0.),2.2);vec3 c=mix(uBase,uRim,f*.8);c+=uRim*uGlow*(.35+f);c*=.95+vD*.06;
gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
}`;
const cellMat = (base, rim, amp) => new THREE.ShaderMaterial({
  uniforms: { uTime: { value: 0 }, uAmp: { value: amp }, uBase: { value: new THREE.Color(base) }, uRim: { value: new THREE.Color(rim) }, uGlow: { value: 0 } },
  vertexShader: VS, fragmentShader: FS,
});
function glowTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(77,111,214,1)'); gr.addColorStop(0.22, 'rgba(77,111,214,.5)'); gr.addColorStop(1, 'rgba(77,111,214,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function receptor(stalkH, headR, mat) {
  const o = new THREE.Group();
  const st = new THREE.Mesh(new THREE.CylinderGeometry(headR * 0.35, headR * 0.5, stalkH, 10), mat); st.position.y = stalkH / 2;
  const hd = new THREE.Mesh(new THREE.SphereGeometry(headR, 20, 16), mat); hd.position.y = stalkH + headR * 0.6;
  o.add(st, hd); return o;
}

export function initStory(el) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.NeutralToneMapping;
  el.prepend(renderer.domElement);
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  const cam = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
  const dl = new THREE.DirectionalLight(0xffffff, 1.6); dl.position.set(3, 5, 6); scene.add(dl);
  const GLOW = glowTex();
  const sprite = (s, o) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW, transparent: true, depthWrite: false, opacity: o })); m.scale.set(s, s, 1); return m; };

  const root = new THREE.Group(); scene.add(root);
  const memb = new THREE.Mesh(new THREE.IcosahedronGeometry(8, 48), cellMat('#ebe6dc', '#4d6fd6', 0.05));
  memb.position.set(0, -9.6, 0); root.add(memb);
  const dm = new THREE.MeshStandardMaterial({ color: 0xa8a294, roughness: 0.45 });
  for (let i = 0; i < 1400; i++) {
    const y = 1 - (i + 0.5) / 1400 * 2; if (y < 0.945 || y > 0.9985) continue;
    const r = Math.sqrt(1 - y * y), th = i * 2.39996, n = new V(Math.cos(th) * r, y, Math.sin(th) * r);
    const o = receptor(0.35, 0.07, dm); o.position.copy(n).multiplyScalar(7.98).add(memb.position);
    o.quaternion.setFromUnitVectors(UP, n); root.add(o);
  }
  const rm = new THREE.MeshPhysicalMaterial({ color: 0x0b2531, roughness: 0.35, clearcoat: 0.6 });
  const rec = receptor(0.9, 0.17, rm); rec.position.set(0, -1.6, 0); root.add(rec);
  const halo = sprite(1.4, 0); halo.position.set(0, -0.6, 0); root.add(halo);

  const chain = new THREE.Group(); root.add(chain);
  const lm = new THREE.MeshPhysicalMaterial({ color: 0x2f4a56, roughness: 0.3, clearcoat: 0.5 });
  [-0.34, -0.12, 0.1, 0.32].forEach((y, i) => { const s = new THREE.Mesh(new THREE.SphereGeometry(i === 0 ? 0.12 : 0.1, 24, 18), lm); s.position.y = y; chain.add(s); });

  const chel = new THREE.Group(); chel.position.set(0, 0.8, 0); root.add(chel);
  const link = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.34, 8), lm); link.position.y = -0.24; chel.add(link);
  const cage = new THREE.Group(); chel.add(cage);
  cage.add(new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.045, 16, 64), new THREE.MeshPhysicalMaterial({ color: 0x0f5c3b, roughness: 0.3, clearcoat: 0.6 })));
  for (let i = 0; i < 6; i++) {
    const a = i / 6 * Math.PI * 2;
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), new THREE.MeshPhysicalMaterial({ color: i % 2 ? 0x4d6fd6 : 0x0b2531, roughness: 0.3, clearcoat: 0.6 }));
    s.position.set(Math.cos(a) * 0.34, Math.sin(a) * 0.34, 0); cage.add(s);
  }
  cage.rotation.x = 1.15;

  const iso = new THREE.Group(); root.add(iso);
  iso.add(new THREE.Mesh(new THREE.SphereGeometry(0.13, 24, 18), new THREE.MeshBasicMaterial({ color: 0x4d6fd6 })));
  const isoGlow = sprite(1, 1); iso.add(isoGlow);
  const healthy = new THREE.Mesh(new THREE.IcosahedronGeometry(0.95, 24), cellMat('#efece4', '#a39e92', 0.08));
  healthy.position.set(2.75, 0.6, -0.6); root.add(healthy);

  const K = 40, dirs = [], lens = [];
  for (let i = 0; i < K; i++) { dirs.push(new V(Math.random() - 0.5, Math.random() - 0.35, Math.random() - 0.5).normalize()); lens.push(0.55 + Math.random() * 0.45); }
  const tp = new Float32Array(K * 6), tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(tp, 3));
  const tracks = new THREE.LineSegments(tg, new THREE.LineBasicMaterial({ color: 0x4d6fd6, transparent: true, opacity: 0.75 })); tracks.frustumCulled = false; root.add(tracks);
  const shell = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 48), new THREE.MeshBasicMaterial({ color: 0x4d6fd6, transparent: true, opacity: 0.08, depthWrite: false })); root.add(shell);

  const GREY = new THREE.Color('#a39e92'), RED = new THREE.Color('#a3333a'), look = new V(), isoPos = new V(0, 0.8, 0);
  let m = 0, W = 1, H = 1, visible = true;
  const lbls = [...el.querySelectorAll('.lbl')].map(e => ({ e, k: e.dataset.k }));
  const lpos = {
    tumour: () => new V(-2.4, -2.05, 1.2), receptor: () => new V(0.17, -0.62, 0),
    vector: () => new V(-0.12, chain.position.y, 0), chelator: () => new V(0.4, 0.8, 0),
    isotope: () => new V(-0.16, iso.position.y, 0), healthy: () => new V(2.75, 1.55, -0.6),
  };
  const lshow = (k, p) => ({ tumour: true, receptor: p > 0.02, vector: p > 0.3, chelator: p > 0.5, isotope: p > 0.7, healthy: p > 0.8 })[k];

  const fit = () => { W = el.clientWidth; H = el.clientHeight; if (!W || !H) return; renderer.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); };
  new ResizeObserver(fit).observe(el); fit();
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }, { rootMargin: '120px' }).observe(el);

  return (dt, time) => {
    if (!visible) return;
    const p = state.storyP, reduce = state.reduce;
    memb.material.uniforms.uTime.value = time; healthy.material.uniforms.uTime.value = time + 3;
    m = lerp(m, state.mode, 0.08);
    const h0 = ss(0.02, 0.12, p); rm.color.copy(INK).lerp(BLUE, h0);
    halo.material.opacity = h0 * (1 - ss(0.2, 0.3, p)) * (0.55 + 0.45 * Math.sin(time * 3));
    const li = ss(0.2, 0.36, p); chain.position.set((1 - li) * 1.8, (1 - li) * 4.5, 0); chain.rotation.z = (1 - li) * 0.8; chain.visible = li > 0;
    const ci = ss(0.4, 0.54, p); chel.scale.setScalar(Math.max(back(ci), 0.0001)); chel.visible = ci > 0; cage.rotation.z = time * 0.4;
    const ii = ss(0.6, 0.74, p); iso.position.set(0, 0.8 + (1 - ii) * 3, 0); iso.scale.setScalar(Math.max(ii, 0.0001)); iso.visible = ii > 0;
    isoGlow.scale.setScalar(1.1 + 0.25 * Math.sin(time * 4));
    const emit = ss(0.8, 0.9, p), range = lerp(1, 3.4, m) * emit;
    for (let i = 0; i < K; i++) {
      const L = range * lens[i] * (i % 2 && m < 0.5 ? 0.6 : 1);
      tp.set([isoPos.x, isoPos.y, isoPos.z, isoPos.x + dirs[i].x * L, isoPos.y + dirs[i].y * L, isoPos.z + dirs[i].z * L], i * 6);
    }
    tg.attributes.position.needsUpdate = true; tracks.visible = emit > 0;
    shell.position.copy(isoPos); shell.scale.setScalar(Math.max(range, 0.0001)); shell.visible = emit > 0;
    memb.material.uniforms.uGlow.value = emit * 0.35;
    const hit = clamp((range - (healthy.position.distanceTo(isoPos) - 0.95)) / 0.6, 0, 1);
    healthy.material.uniforms.uRim.value.copy(GREY).lerp(RED, hit); healthy.material.uniforms.uGlow.value = hit * 0.5;
    const narrow = cam.aspect < 1, zb = narrow ? 8 + (1 / cam.aspect - 1) * 6 : 8;
    const ex = reduce ? 0 : Math.sin(p * 2.4 - 1.2) * 1.2;
    cam.position.set(ex + state.ptr.x * 0.3, 0.7 + emit * 0.8, zb + emit * 2.4);
    look.set(narrow ? 0.8 * emit : 0.5 * emit, -0.2 + emit * 0.3, 0); cam.lookAt(look);
    cam.updateMatrixWorld();
    for (const o of lbls) {
      const v = lpos[o.k]().project(cam), on = lshow(o.k, p) && v.z < 1;
      o.e.style.opacity = on ? 1 : 0;
      o.e.style.transform = `translate(${(v.x * 0.5 + 0.5) * W}px,${(-v.y * 0.5 + 0.5) * H}px)`;
    }
    renderer.render(scene, cam);
  };
}
