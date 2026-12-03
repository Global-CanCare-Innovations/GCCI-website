import { state, clamp } from './state.js';

const reduce = state.reduce;

/* ---------- reveals ---------- */
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
}), { threshold: 0.15 });

/* ---------- connector lines between panels ---------- */
const conns = [...document.querySelectorAll('.conn')];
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
    // measured length drives the draw-on animation (more reliable than pathLength in older Safari)
    const line = c.querySelector('.line');
    c.style.setProperty('--L', Math.ceil(line.getTotalLength()) + 1);
  }
}
drawConns();
new ResizeObserver(drawConns).observe(document.body);

document.querySelectorAll('.rv,.conn').forEach(el => reduce ? el.classList.add('in') : io.observe(el));

/* ---------- vision statement: words light up as you read ---------- */
const stmt = document.getElementById('stmt');
stmt.innerHTML = stmt.textContent.trim().split(/\s+/).map(w => `<span>${w}</span>`).join(' ');
const words = [...stmt.querySelectorAll('span')];

/* ---------- scroll ---------- */
const field = document.getElementById('motion');
const phases = [...document.querySelectorAll('.phase')];
const fbar = document.querySelector('.fbar i'), fcount = document.querySelector('.fcount');
let curPhase = -1;
function onScroll() {
  const vh = innerHeight;
  state.heroP = clamp(scrollY / vh, 0, 1);
  const r = field.getBoundingClientRect();
  state.fieldP = clamp(-r.top / (r.height - vh), 0, 1);
  const idx = Math.min(2, Math.floor(state.fieldP * 3));
  if (idx !== curPhase) {
    curPhase = idx;
    phases.forEach((p, i) => p.classList.toggle('on', i === idx));
    fcount.textContent = `[ 0${idx + 1} / 03 ]`;
  }
  fbar.style.width = (state.fieldP * 100) + '%';
  const sr = stmt.getBoundingClientRect();
  const n = Math.round(clamp((vh * 0.85 - sr.top) / (sr.height + vh * 0.25), 0, 1) * words.length);
  words.forEach((w, i) => w.classList.toggle('lit', reduce || i < n));
}
addEventListener('scroll', onScroll, { passive: true });
addEventListener('resize', onScroll);
onScroll();

/* ---------- pointer ---------- */
addEventListener('pointermove', e => {
  state.ptr.x = e.clientX / innerWidth * 2 - 1;
  state.ptr.y = e.clientY / innerHeight * 2 - 1;
}, { passive: true });

/* ---------- 3D (loaded separately so the page works even if WebGL fails) ---------- */
const ticks = [];
const hasGL = (() => { try { const c = document.createElement('canvas'); return !!c.getContext('webgl2'); } catch { return false; } })();
if (!hasGL) document.documentElement.classList.add('no3d');
const ver = new URL(import.meta.url).search; // cache-busting tag from index.html
const load = async (path, fn, id) => {
  try { const m = await import(path + ver); ticks.push(m[fn](document.getElementById(id))); }
  catch (err) { document.documentElement.classList.add('no3d'); console.warn(`[gcci] ${fn} unavailable, using fallback`, err); }
};
if (hasGL) await Promise.all([load('./hero.js', 'initHero', 'heroFig'), load('./field.js', 'initField', 'fieldFig')]);
let last = performance.now();
const loop = now => {
  const dt = Math.min((now - last) / 1000, 0.05); last = now;
  for (const f of ticks) f(dt, now / 1000);
  requestAnimationFrame(loop);
};
requestAnimationFrame(loop);
