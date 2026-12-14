import { state, clamp } from './state.js';

const reduce = state.reduce;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement;
const yr = $('#yr'); if (yr) yr.textContent = new Date().getFullYear();

/* ---------- mobile menu ---------- */
const mbtn = $('.menubtn'), sheet = $('#mnav');
if (mbtn && sheet) {
  const set = open => { mbtn.setAttribute('aria-expanded', open); mbtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu'); sheet.hidden = !open; };
  mbtn.addEventListener('click', () => set(sheet.hidden));
  sheet.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) { set(false); mbtn.focus(); } });
  matchMedia('(min-width: 1001px)').addEventListener('change', e => { if (e.matches) set(false); });
}

/* ---------- reveals ---------- */
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
}), { threshold: 0.12 });

/* ---------- connector lines between panels ---------- */
const conns = $$('.conn');
const narrowMQ = matchMedia('(max-width: 900px)');
function drawConns() {
  for (const c of conns) {
    const w = c.clientWidth, h = c.clientHeight;
    const narrow = narrowMQ.matches;
    const a = (narrow ? 0.5 : +c.dataset.from) * w, b = (narrow ? 0.5 : +c.dataset.to) * w;
    const m = h / 2, dir = Math.sign(b - a) || 1, r = Math.min(22, Math.abs(b - a) / 2, h / 3);
    const d = Math.abs(b - a) < 1
      ? `M${a} 0V${h}`
      : `M${a} 0V${m - r}Q${a} ${m} ${a + dir * r} ${m}H${b - dir * r}Q${b} ${m} ${b} ${m + r}V${h}`;
    c.innerHTML = `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path class="line" d="${d}"/><circle cx="${a}" cy="3" r="3.5"/><path class="cap" d="M${b - 9} ${h - 1}H${b + 9}"/></svg>`;
    const line = c.querySelector('.line');
    c.style.setProperty('--L', Math.ceil(line.getTotalLength()) + 1);
  }
}
drawConns();
new ResizeObserver(drawConns).observe(document.body);
$$('.rv,.conn').forEach(el => reduce ? el.classList.add('in') : io.observe(el));

/* ---------- vision statement: words light up as you read ---------- */
const stmt = $('#stmt');
let words = [];
if (stmt) {
  stmt.innerHTML = stmt.textContent.trim().split(/\s+/).map(w => `<span>${w}</span>`).join(' ');
  words = $$('span', stmt);
}

/* ---------- RadIQ compare viewer: drag to compare, sharpens as you scroll in ---------- */
const viewer = $('#viewer');
let viewerTouched = false;
if (viewer) {
  const input = $('input', viewer);
  const setX = v => viewer.style.setProperty('--x', v + '%');
  input.addEventListener('input', () => { viewerTouched = true; setX(input.value); });
  if (!reduce) { setX(92); input.value = 92; }
}

/* ---------- scroll ---------- */
const field = $('#motion');
const phases = $$('.phase');
const fbar = $('.fbar i'), fcount = $('.fcount');
const N = phases.length || 1;
let curPhase = -1;
function onScroll() {
  const vh = innerHeight;
  state.heroP = clamp(scrollY / vh, 0, 1);
  if (field) {
    const r = field.getBoundingClientRect();
    state.fieldP = clamp(-r.top / (r.height - vh), 0, 1);
    const idx = Math.min(N - 1, Math.floor(state.fieldP * N));
    if (idx !== curPhase) {
      curPhase = idx;
      phases.forEach((p, i) => p.classList.toggle('on', i === idx));
      fcount.textContent = `[ 0${idx + 1} / 0${N} ]`;
    }
    fbar.style.width = (state.fieldP * 100) + '%';
  }
  if (stmt) {
    const sr = stmt.getBoundingClientRect();
    const n = Math.round(clamp((vh * 0.85 - sr.top) / (sr.height + vh * 0.25), 0, 1) * words.length);
    words.forEach((w, i) => w.classList.toggle('lit', reduce || i < n));
  }
  if (viewer && !viewerTouched && !reduce) {
    const t = clamp(scrollY / Math.max(240, vh * 0.35), 0, 1);
    const x = Math.round(92 - 42 * (0.35 + 0.65 * t));
    viewer.style.setProperty('--x', x + '%'); $('input', viewer).value = x;
  }
}
addEventListener('scroll', onScroll, { passive: true });
addEventListener('resize', onScroll);
onScroll();
if (viewer && !reduce) setTimeout(onScroll, 600);

/* ---------- pointer ---------- */
addEventListener('pointermove', e => {
  state.ptr.x = e.clientX / innerWidth * 2 - 1;
  state.ptr.y = e.clientY / innerHeight * 2 - 1;
}, { passive: true });

/* ---------- intro: first visit, and only when the 3D needs a moment ---------- */
const heroFig = $('#heroFig');
let heroReady = !heroFig;
const whenReady = [];
const markReady = () => { if (heroReady) return; heroReady = true; whenReady.splice(0).forEach(f => f()); };
if (heroFig) new MutationObserver(() => { if (heroFig.classList.contains('ready')) markReady(); }).observe(heroFig, { attributes: true, attributeFilter: ['class'] });

if (root.classList.contains('intro')) {
  try { sessionStorage.setItem('gcci-intro', '1'); } catch {}
  const veil = $('.veil'), ilk = $('.veil .ilk'), brandImg = $('.brand img.lock');
  let done = false;
  const cleanup = () => { root.classList.remove('intro', 'play'); veil.remove(); removeEventListener('keydown', skip); removeEventListener('wheel', skip); removeEventListener('touchstart', skip); removeEventListener('pointerdown', skip); };
  const fadeOut = () => { veil.style.opacity = '0'; veil.style.transform = 'translateY(-14px)'; setTimeout(cleanup, 520); };
  const skip = () => { if (done) return; done = true; fadeOut(); };
  addEventListener('keydown', skip); addEventListener('wheel', skip, { passive: true }); addEventListener('touchstart', skip, { passive: true }); addEventListener('pointerdown', skip);
  const fly = () => {
    if (done) return; done = true;
    const R = ilk.getBoundingClientRect(), T = brandImg.getBoundingClientRect();
    const usable = R.width > 0 && T.width > 0 && getComputedStyle(brandImg).display !== 'none';
    if (!usable) return fadeOut();
    ilk.style.cssText = `animation:none;transform:none;left:${R.left}px;top:${R.top}px;width:${R.width}px;transform-origin:0 0`;
    veil.style.background = 'transparent';
    ilk.animate([{ transform: 'none' }, { transform: `translate(${T.left - R.left}px,${T.top - R.top}px) scale(${T.width / R.width})` }],
      { duration: 700, easing: 'cubic-bezier(.6,0,.2,1)', fill: 'forwards' }).finished.then(() => { brandImg.style.opacity = '1'; cleanup(); });
    veil.animate([{ backgroundColor: '#f2f6f5' }, { backgroundColor: 'rgba(242,246,245,0)' }], { duration: 500, fill: 'forwards' });
  };
  // the head script adds .play at 400 ms; if the 3D is ready before that, there is no intro
  const MIN = 2700, MAX = 4500;
  const schedule = () => {
    if (done) return;
    if (!root.classList.contains('play')) {
      if (performance.now() < 450) return skip();   // genuinely fast: no intro
      root.classList.add('play'); window.__introT = performance.now();
    }
    const t0 = window.__introT || performance.now();
    setTimeout(fly, Math.max(0, t0 + MIN - performance.now()));
  };
  if (heroReady) schedule(); else whenReady.push(schedule);
  const capT = () => setTimeout(() => fly(), Math.max(0, (window.__introT || performance.now()) + MAX - performance.now()));
  if (root.classList.contains('play')) capT(); else setTimeout(capT, 450);
}

/* ---------- 3D (loaded separately so the page works even if WebGL fails) ---------- */
const ticks = [];
const fieldFig = $('#fieldFig'), platFig = $('#platFig');
if (heroFig || fieldFig || platFig) {
  const hasGL = (() => { try { const c = document.createElement('canvas'); return !!c.getContext('webgl2'); } catch { return false; } })();
  if (!hasGL) { root.classList.add('no3d'); markReady(); }
  const ver = new URL(import.meta.url).search;
  const load = async (path, fn, el) => {
    if (!el) return;
    try { const m = await import(path + ver); ticks.push(m[fn](el)); }
    catch (err) { root.classList.add('no3d'); markReady(); console.warn(`[gcci] ${fn} unavailable, using fallback`, err); }
  };
  if (hasGL) await Promise.all([load('./hero.js', 'initHero', heroFig), load('./field.js', 'initField', fieldFig),
    platFig && (async () => { try { const mm = await import('./platform3d.js' + ver); ticks.push(mm.initPlatform(platFig, platFig.dataset.kind)); } catch (err) { root.classList.add('no3d'); console.warn('[gcci] platform 3D unavailable', err); } })()]);

  /* pause control for the looping 3D (WCAG 2.2.2) */
  let paused = false;
  const pbtn = $('.motionbtn');
  if (pbtn) {
    if (!ticks.length) pbtn.hidden = true;
    pbtn.addEventListener('click', () => {
      paused = !paused;
      pbtn.setAttribute('aria-pressed', paused);
      $('span', pbtn).textContent = paused ? 'Play motion' : 'Pause motion';
      $('svg', pbtn).innerHTML = paused ? '<path d="M3 1.5v9l7-4.5z" fill="currentColor"/>' : '<path d="M3 2v8M9 2v8" stroke="currentColor" stroke-width="2"/>';
    });
  }
  let last = performance.now();
  const loop = now => {
    const dt = Math.min((now - last) / 1000, 0.05); last = now;
    if (!paused) for (const f of ticks) f(dt, now / 1000);
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
