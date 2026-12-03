// Hero: a translucent tumour cell covered in receptors. Radioligands arc in,
// dock onto receptors and light them up. Physical materials, studio
// environment lighting, bloom on the radioactive payload, film grain.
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
const BLUE = new THREE.Color('#16b3a0'); // teal glow for the radioactive payload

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
  glow(170, 110, 520, 'rgba(196,240,231,0.95)');
  glow(512, 330, 300, 'rgba(255,255,255,0.9)');
  glow(940, 640, 520, 'rgba(126,196,186,0.45)');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// organic displacement for a unit direction
const disp = (x, y, z) => fbm(x * 1.15 + 3.1, y * 1.15, z * 1.15) * 0.22 + fbm(x * 4.2 + 1, y * 4.2, z * 4.2, 3) * 0.035;

function blob(radius, detail, amp, seed = 0) {
  let g = new THREE.IcosahedronGeometry(1, detail);
  g.deleteAttribute('normal'); g.deleteAttribute('uv');
  g = mergeVertices(g);
  const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    const r = radius + amp * disp(v.x + seed, v.y, v.z);
    p.setXYZ(i, v.x * r, v.y * r, v.z * r);
  }
  g.computeVertexNormals();
  return g;
}

export function initHero(el) {
  // lighter scene on phones and low-powered devices
  const small = matchMedia('(max-width: 760px)').matches || (navigator.hardwareConcurrency || 8) <= 4;
  const DPR = Math.min(devicePixelRatio, small ? 1.5 : 1.75);
  const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(DPR);
  renderer.toneMapping = THREE.NeutralToneMapping;
  el.prepend(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = backdrop();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const cam = new THREE.PerspectiveCamera(28, 1, 0.1, 80);
  cam.position.set(0, 0, 10);
  const key = new THREE.DirectionalLight(0xffffff, 1.4); key.position.set(4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9db8ff, 2.4); rim.position.set(-5, 2, -6); scene.add(rim);

  /* ---- the cell ---- */
  const R = 1.55;
  const cellG = new THREE.Group(); scene.add(cellG);
  const membrane = new THREE.Mesh(blob(R, small ? 40 : 72, 1), new THREE.MeshPhysicalMaterial({
    color: 0xffffff, transmission: 1, thickness: 1.3, roughness: 0.2, ior: 1.36,
    attenuationColor: new THREE.Color('#8fdccf'), attenuationDistance: 2.6,
    clearcoat: 0.8, clearcoatRoughness: 0.12, iridescence: 0.55, iridescenceIOR: 1.3,
    iridescenceThicknessRange: [120, 420], specularIntensity: 0.9, envMapIntensity: 1.15,
  }));
  cellG.add(membrane);

  const nucleus = new THREE.Mesh(blob(0.62, 24, 0.6, 7.3), new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#3f9e93'), roughness: 0.42, sheen: 1, sheenColor: new THREE.Color('#d8fff7'), sheenRoughness: 0.4,
    clearcoat: 0.3,
  }));
  nucleus.position.set(0.22, 0.08, 0.1); cellG.add(nucleus);
  const orgMat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color('#e6f6f3'), roughness: 0.25, clearcoat: 0.5 });
  for (let i = 0; i < 8; i++) {
    const o = new THREE.Mesh(new THREE.SphereGeometry(0.05 + Math.random() * 0.07, 16, 12), orgMat);
    const d = new THREE.Vector3().randomDirection().multiplyScalar(0.75 + Math.random() * 0.4);
    o.position.copy(d); o.scale.set(1, 0.7 + Math.random() * 0.5, 1); cellG.add(o);
  }

  /* ---- receptors (instanced) ---- */
  const stalk = new THREE.CylinderGeometry(0.012, 0.02, 0.06, 8); stalk.translate(0, 0.03, 0);
  const head = new THREE.SphereGeometry(0.032, 16, 12); head.scale(1, 0.75, 1); head.translate(0, 0.075, 0);
  const NR = small ? 90 : 150;
  const recs = new THREE.InstancedMesh(mergeGeometries([stalk, head]),
    new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.45, clearcoat: 0.4, envMapIntensity: 0.75 }), NR);
  const recN = [], recTip = [], recBase = [], heat = new Float32Array(NR), busy = new Uint8Array(NR);
  const BASE = new THREE.Color('#e4f1ee'), INK = new THREE.Color('#245b56');
  {
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
    for (let i = 0; i < NR; i++) {
      const y = 1 - (i + 0.5) / NR * 2, r = Math.sqrt(1 - y * y), th = i * 2.39996;
      const n = new THREE.Vector3(Math.cos(th) * r, y, Math.sin(th) * r);
      const rad = R + disp(n.x, n.y, n.z) - 0.012;
      const pos = n.clone().multiplyScalar(rad);
      q.setFromUnitVectors(UP, n);
      const s = 0.85 + Math.random() * 0.35; sc.set(s, s, s);
      recs.setMatrixAt(i, m4.compose(pos, q, sc));
      const c = i % 7 === 0 ? INK : BASE; recBase.push(c); recs.setColorAt(i, c);
      recN.push(n); recTip.push(n.clone().multiplyScalar(rad + 0.1 * s));
    }
  }
  cellG.add(recs);

  /* ---- radioligands with trails ---- */
  const NL = small ? 7 : 11, TL = 26;
  const coreMat = new THREE.MeshBasicMaterial({ color: BLUE.clone().multiplyScalar(16) });
  const coreGeo = new THREE.SphereGeometry(0.036, 16, 12);
  const trailMat = new THREE.ShaderMaterial({
    uniforms: { uC: { value: BLUE.clone().multiplyScalar(1.4) }, uPR: { value: DPR } },
    vertexShader: `attribute float aT;varying float vT;uniform float uPR;
      void main(){vT=aT;vec4 mv=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mv;
      gl_PointSize=mix(1.5,11.,aT*aT)*uPR*(10./-mv.z);}`,
    fragmentShader: `uniform vec3 uC;varying float vT;
      void main(){float d=length(gl_PointCoord-.5);float a=(1.-smoothstep(.15,.5,d))*vT*vT*.55;if(a<.01)discard;gl_FragColor=vec4(uC,a);}`,
    transparent: true, depthWrite: false,
  });
  const ligands = [];
  const tmp = new THREE.Vector3(), wn = new THREE.Vector3();
  const pickTarget = () => {
    for (let k = 0; k < 40; k++) {
      const i = Math.random() * NR | 0;
      if (busy[i]) continue;
      wn.copy(recN[i]).applyQuaternion(cellG.quaternion);
      if (wn.z > 0.15 || k > 30) return i;
    }
    return Math.random() * NR | 0;
  };
  const spawn = l => {
    if (l.target >= 0) busy[l.target] = 0;
    l.target = pickTarget(); busy[l.target] = 1;
    const a = Math.random() * Math.PI * 2;
    l.start.set(Math.cos(a) * 7, (Math.random() - 0.5) * 5, -1.5 - Math.random() * 2.5).add(cellG.position);
    l.bend.randomDirection().multiplyScalar(1.2 + Math.random() * 1.2); l.bend.z = -Math.abs(l.bend.z);
    l.t = 0; l.dur = 3 + Math.random() * 2.2; l.dock = 0; l.fresh = true;
  };
  for (let i = 0; i < NL; i++) {
    const mesh = new THREE.Mesh(coreGeo, coreMat);
    const tg = new THREE.BufferGeometry();
    const tp = new Float32Array(TL * 3), ta = new Float32Array(TL);
    for (let k = 0; k < TL; k++) ta[k] = k / (TL - 1);
    tg.setAttribute('position', new THREE.BufferAttribute(tp, 3));
    tg.setAttribute('aT', new THREE.BufferAttribute(ta, 1));
    const trail = new THREE.Points(tg, trailMat);
    trail.frustumCulled = false;
    scene.add(mesh, trail);
    const l = { mesh, trail, tp, target: -1, start: new THREE.Vector3(), bend: new THREE.Vector3(), t: 0, dur: 4, dock: 0, fresh: true };
    spawn(l); l.t = Math.random() * l.dur;
    ligands.push(l);
  }

  /* ---- atmosphere: soft out-of-focus particles + fine dust ---- */
  const bokehTex = softDisc('rgba(255,255,255,0.9)', 'rgba(255,255,255,0)');
  const bokehBlue = softDisc('rgba(110,210,195,0.32)', 'rgba(110,210,195,0)');
  const bokeh = [];
  for (let i = 0; i < 60; i++) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: i % 7 ? bokehTex : bokehBlue, transparent: true, depthWrite: false, opacity: 0.25 + Math.random() * 0.45 }));
    const z = -9 + Math.random() * 12;
    sp.position.set((Math.random() - 0.5) * 16, (Math.random() - 0.5) * 9, z);
    const s = 0.08 + Math.random() * (z > 0 ? 0.9 : 0.35); sp.scale.set(s, s, 1);
    sp.userData.v = 0.03 + Math.random() * 0.08;
    scene.add(sp); bokeh.push(sp);
  }
  const dg = new THREE.BufferGeometry(), dp = new Float32Array(900 * 3);
  for (let i = 0; i < dp.length; i += 3) { dp[i] = (Math.random() - 0.5) * 16; dp[i + 1] = (Math.random() - 0.5) * 9; dp[i + 2] = -6 + Math.random() * 8; }
  dg.setAttribute('position', new THREE.BufferAttribute(dp, 3));
  const dust = new THREE.Points(dg, new THREE.PointsMaterial({ color: 0x0d2b2a, size: 1.6, sizeAttenuation: false, transparent: true, opacity: 0.28, depthWrite: false }));
  scene.add(dust);

  /* ---- post-processing ---- */
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, cam));
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.7, 0.6, 1.6);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const grain = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uT: { value: 0 } },
    vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D tDiffuse;uniform float uT;varying vec2 vUv;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){vec4 c=texture2D(tDiffuse,vUv);
        c.rgb+=(h(vUv*1123.+fract(uT))-.5)*.032;
        c.rgb*=mix(1.,.93,smoothstep(.35,.95,length((vUv-.5)*vec2(1.1,1.))));
        gl_FragColor=c;}`,
  });
  composer.addPass(grain);

  let W = 1, H = 1, visible = true, first = true;
  const host = el.closest('.hero') || el;
  const fit = () => {
    W = el.clientWidth; H = el.clientHeight; if (!W || !H) return;
    renderer.setSize(W, H, false); composer.setPixelRatio(DPR); composer.setSize(W, H);
    cam.aspect = W / H; cam.updateProjectionMatrix();
  };
  new ResizeObserver(fit).observe(el); fit();
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }, { rootMargin: '120px' }).observe(el);

  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const colTmp = new THREE.Color();
  let colorsDirty = true;

  return (dt, time) => {
    if (!visible) return;
    const reduce = state.reduce, wide = innerWidth > 900 && cam.aspect > 1.05; // matches the CSS layout breakpoint
    const sp = reduce ? 0 : 1;

    // composition + interaction
    // fit the cell to whatever width the hero has: right of centre, never cropped
    const halfH = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) * cam.position.z, halfW = halfH * cam.aspect;
    // portrait screens: smaller cell in the top third, clear of the nav and the headline
    // wide screens: centred between the two halves of the headline
    // portrait / narrow: the cell owns the top ~40% and stays clear of the stacked headline
    const fitS = wide ? clamp(0.56 + (cam.aspect - 1) * 0.3, 0.6, 0.8) : clamp(Math.min(halfW * 0.68, halfH * 0.36) / R, 0.32, 0.66);
    const tx = 0;
    const ty = (wide ? 0.08 : halfH - R * fitS - 0.42) + state.heroP * 1.8;
    cellG.position.x = lerp(cellG.position.x, tx, 0.06);
    cellG.position.y = lerp(cellG.position.y, ty, 0.08);
    cellG.scale.setScalar(fitS * (1 + Math.sin(time * 0.7) * 0.008 * sp));
    cellG.rotation.y += dt * 0.07 * sp;
    cellG.rotation.x = lerp(cellG.rotation.x, 0.2 + state.ptr.y * 0.18 + state.heroP * 0.5, 0.04);
    nucleus.rotation.y -= dt * 0.05 * sp;
    cam.position.x = lerp(cam.position.x, state.ptr.x * 0.35, 0.04);
    cam.position.y = lerp(cam.position.y, -state.ptr.y * 0.22, 0.04);
    cam.lookAt(0, 0, 0);
    cellG.updateMatrixWorld();

    // keep the 2D precision rings and tag locked onto the cell
    a.copy(cellG.position).project(cam);
    b.set(cellG.position.x + R * fitS, cellG.position.y, cellG.position.z).project(cam);
    const cx = (a.x * 0.5 + 0.5) * W, cy = (-a.y * 0.5 + 0.5) * H, rad = Math.abs(b.x - a.x) * 0.5 * W;
    host.style.setProperty('--cx', cx.toFixed(1) + 'px');
    host.style.setProperty('--cy', cy.toFixed(1) + 'px');
    host.style.setProperty('--cd', (rad * 2.9).toFixed(1) + 'px');

    // ligands
    for (const l of ligands) {
      l.t += dt * sp;
      c.copy(recTip[l.target]).applyMatrix4(cellG.matrixWorld);
      let p;
      if (l.t < l.dur) {
        const e = ease(l.t / l.dur);
        b.copy(l.start).lerp(c, 0.5).add(l.bend);
        // quadratic bezier start -> bend -> receptor tip
        a.copy(l.start).multiplyScalar((1 - e) * (1 - e)).addScaledVector(b, 2 * (1 - e) * e).addScaledVector(c, e * e);
        p = a; l.mesh.scale.setScalar(1);
      } else {
        l.dock += dt * sp;
        p = c;
        const pulse = 1 + 0.35 * Math.sin(l.dock * 7);
        const fade = clamp(1 - (l.dock - 2.2) / 0.5, 0, 1);
        l.mesh.scale.setScalar(pulse * fade);
        heat[l.target] = Math.min(1, heat[l.target] + dt * 2.5);
        colorsDirty = true;
        if (l.dock > 2.7) spawn(l);
      }
      l.mesh.position.copy(p);
      // trail history
      if (l.fresh) { for (let k = 0; k < TL; k++) l.tp.set([p.x, p.y, p.z], k * 3); l.fresh = false; }
      l.tp.copyWithin(0, 3); l.tp.set([p.x, p.y, p.z], (TL - 1) * 3);
      l.trail.geometry.attributes.position.needsUpdate = true;
    }

    // receptor glow decays slowly
    for (let i = 0; i < NR; i++) if (heat[i] > 0 && !busy[i]) { heat[i] = Math.max(0, heat[i] - dt * 0.3); colorsDirty = true; }
    if (colorsDirty) {
      for (let i = 0; i < NR; i++) recs.setColorAt(i, colTmp.copy(recBase[i]).lerp(BLUE, heat[i]));
      recs.instanceColor.needsUpdate = true; colorsDirty = false;
    }

    // atmosphere drift
    for (const s of bokeh) { s.position.y += s.userData.v * dt * sp; if (s.position.y > 5) s.position.y = -5; }
    dust.rotation.y += dt * 0.004 * sp;

    grain.uniforms.uT.value = time;
    composer.render();
    if (first) { first = false; el.classList.add('ready'); host.classList.add('live'); }
  };
}
