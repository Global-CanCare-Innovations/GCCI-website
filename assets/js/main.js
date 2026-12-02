import { state, clamp } from './state.js';

const reduce = state.reduce;

/* ---------- static content ---------- */
const ys = document.getElementById('ys');
ys.innerHTML = Array.from({ length: 14 }, (_, i) => {
  const a = i / 14 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
  const x = 98 + c * 52, y = 85 + s * 52, x2 = 98 + c * 64, y2 = 85 + s * 64, px = -s * 5, py = c * 5;
  return `<path d="M${x} ${y}L${x2} ${y2}M${x2} ${y2}l${c * 6 + px} ${s * 6 + py}M${x2} ${y2}l${c * 6 - px} ${s * 6 - py}"/>`;
}).join('');

const stages = [
  ['Target discovery', 'Target biology and validation'],
  ['Lead optimisation', 'Vector, chelator and construct design'],
  ['IND-enabling', 'GLP toxicology, dosimetry, CMC'],
  ['Phase 1', 'Safety and dose finding'],
  ['Phase 2', 'Early efficacy signal'],
  ['Partner & scale', 'License, manufacture, commercialise'],
];
const track = document.getElementById('track');
track.insertAdjacentHTML('beforeend', stages.map((s, i) =>
  `<div class="node${i === 5 ? ' last' : ''}" style="grid-column:${i + 1}"><span class="dot"></span><b>${s[0]}</b><small>${s[1]}</small></div>`).join(''));
const nodes = [...track.querySelectorAll('.node')];

const mqRun = ['Target', 'Vector', 'Chelator', 'Isotope', 'Dosimetry', 'Toxicology', 'CAR-T', 'CAR-NK', 'Phase 2']
  .map(w => `<span>${w}</span><em>·</em>`).join('');
document.getElementById('mq').innerHTML = mqRun + mqRun;

/* ---------- reveals ---------- */
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
}), { threshold: 0.12 });
document.querySelectorAll('.rv').forEach(el => reduce ? el.classList.add('in') : io.observe(el));

/* ---------- statement word reveal ---------- */
const stmt = document.getElementById('stmt');
stmt.innerHTML = stmt.textContent.trim().split(/\s+/).map(w => `<span>${w}</span>`).join(' ');
const words = [...stmt.querySelectorAll('span')];

/* ---------- scroll ---------- */
const story = document.getElementById('radiopharma');
const steps = [...document.querySelectorAll('.step')];
const sbar = document.querySelector('.sbar i'), scount = document.querySelector('.scount');
let curStep = -1;
function onScroll() {
  const vh = innerHeight;
  const r = story.getBoundingClientRect();
  state.storyP = clamp(-r.top / (r.height - vh), 0, 1);
  const idx = Math.min(4, Math.floor(state.storyP * 5));
  if (idx !== curStep) {
    curStep = idx;
    steps.forEach((s, i) => s.classList.toggle('on', i === idx));
    scount.textContent = (idx + 1) + ' / 5';
  }
  sbar.style.width = (state.storyP * 100) + '%';
  const sr = stmt.getBoundingClientRect();
  const n = Math.round(clamp((vh * 0.85 - sr.top) / (sr.height + vh * 0.3), 0, 1) * words.length);
  words.forEach((w, i) => w.classList.toggle('lit', reduce || i < n));
  state.heroP = clamp(scrollY / vh, 0, 1);
  const pr = track.getBoundingClientRect();
  const pp = reduce ? 1 : clamp((vh * 0.85 - pr.top) / (vh * 0.55), 0, 1);
  track.style.setProperty('--pp', pp);
  nodes.forEach((nd, i) => nd.classList.toggle('on', pp >= i / 5.4));
}
addEventListener('scroll', onScroll, { passive: true });
addEventListener('resize', onScroll);
onScroll();

/* ---------- alpha / beta toggle ---------- */
const caps = [
  'Alpha particles travel only a few cell widths (about 50–100 µm) with very high energy, so the healthy cell nearby is spared.',
  'Beta particles reach up to about 2 mm. That cross-fire helps treat uneven tumours, but nearby healthy tissue receives some dose.',
];
const mcap = document.querySelector('.mcap');
const modeBtns = document.querySelectorAll('[data-mode]');
modeBtns.forEach(b => b.addEventListener('click', () => {
  state.mode = +b.dataset.mode;
  modeBtns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  mcap.textContent = caps[state.mode];
}));

/* ---------- pointer ---------- */
addEventListener('pointermove', e => {
  state.ptr.x = e.clientX / innerWidth * 2 - 1;
  state.ptr.y = e.clientY / innerHeight * 2 - 1;
}, { passive: true });

/* ---------- 3D (loaded separately so the page works even if WebGL fails) ---------- */
const ticks = [];
const load = async (path, fn, id) => {
  try { const m = await import(path); ticks.push(m[fn](document.getElementById(id))); }
  catch (err) { console.error(`[gcci] ${fn} failed`, err); }
};
await Promise.all([load('./hero.js', 'initHero', 'heroFig'), load('./story.js', 'initStory', 'storyFig')]);
let last = performance.now();
const loop = now => {
  const dt = Math.min((now - last) / 1000, 0.05); last = now;
  for (const f of ticks) f(dt, now / 1000);
  requestAnimationFrame(loop);
};
requestAnimationFrame(loop);
