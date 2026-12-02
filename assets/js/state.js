// Shared state between the page UI and the 3D scenes.
export const state = {
  storyP: 0,   // 0..1 progress through the pinned radiopharma story
  heroP: 0,    // 0..1 how far the hero has been scrolled away
  mode: 0,     // 0 = alpha, 1 = beta
  ptr: { x: 0, y: 0 },
  reduce: matchMedia('(prefers-reduced-motion: reduce)').matches,
};
export const clamp = (x, a, b) => Math.min(Math.max(x, a), b);
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
export const back = t => { const c = 1.7; return t <= 0 ? 0 : 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
