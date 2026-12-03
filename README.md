# Global CanCare Innovations: website

Marketing site for Global CanCare Innovations: cell & gene therapy and radiopharmaceutical research, from target to Phase 2.

## Structure

A static site with no build step. Three.js loads from jsDelivr through an import map in `index.html`.

```
index.html            page markup + import map
assets/css/site.css   all styles
assets/js/main.js     UI: scroll progress, reveals, pipeline, alpha/beta toggle; loads the 3D scenes
assets/js/state.js    shared state (scroll progress, pointer, mode) + easing helpers
assets/js/hero.js     hero scene: glass tumour cell, receptors, radioligands, bloom + grain
assets/js/story.js    pinned radiopharma story: target → vector → chelator → isotope → range
assets/js/noise.js    Perlin noise for organic surfaces
```

If WebGL is unavailable, the page still works: each 3D scene loads separately and fails quietly.

## Deploy (Cloudflare Pages)

- Connect this repository in Cloudflare → Workers & Pages.
- Framework preset: **None**. Build command: *(leave empty)*. Build output directory: **/**
- Every push to `main` deploys to production. Other branches get preview URLs.

## Local preview

Serve the folder over HTTP (ES modules do not load from `file://`):

```
python3 -m http.server 8000
```

## Releasing changes

GitHub Pages caches files for about 10 minutes. After changing CSS or JS, bump the `?v=` number on `site.css` and `main.js` in `index.html` (main.js passes it on to the 3D scenes) so visitors get the new files straight away.
