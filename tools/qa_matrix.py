"""Responsive QA matrix (dev tool, not served to visitors).

Usage: serve a copy of the site on http://localhost:8765 with the import map pointed at a local
three.js r170 build, then run `python3 tools/qa_matrix.py`. Screenshots go to /tmp/qa/.

What it does: loads the site at many device sizes in Chromium (software WebGL)
and checks for horizontal overflow, overlapping text in the hero, clipped headings,
console errors, and that both 3D scenes started. Saves a hero screenshot per device."""
import json, sys
from playwright.sync_api import sync_playwright

URL = "http://localhost:8765/index.html"
DEVICES = [
    # name, width, height, dpr, mobile
    ("Galaxy Fold (outer)", 280, 653, 3, True),
    ("iPhone SE", 375, 667, 2, True),
    ("iPhone 15", 393, 852, 3, True),
    ("Pixel 7", 412, 915, 2.6, True),
    ("iPhone 15 Pro Max", 430, 932, 3, True),
    ("Surface Duo (single)", 540, 720, 2.5, True),
    ("iPhone SE landscape", 667, 375, 2, True),
    ("iPad mini", 768, 1024, 2, True),
    ("iPad Air", 820, 1180, 2, True),
    ("iPhone 15 Pro Max landscape", 932, 430, 3, True),
    ("iPad Pro 12.9 portrait", 1024, 1366, 2, True),
    ("Surface Duo (spanned)", 1114, 720, 2.5, True),
    ("iPad Air landscape", 1180, 820, 2, True),
    ("Laptop 1280x720", 1280, 720, 1, False),
    ("iPad Pro landscape", 1366, 1024, 2, True),
    ("Laptop 1366x768", 1366, 768, 1, False),
    ("MacBook Air 13", 1440, 900, 2, False),
    ("MacBook Pro 14", 1512, 982, 2, False),
    ("Windows 1536x864", 1536, 864, 1.25, False),
    ("Full HD / TV 1080p", 1920, 1080, 1, False),
    ("QHD 2560x1440", 2560, 1440, 1, False),
    ("Ultrawide 3440x1440", 3440, 1440, 1, False),
    ("4K TV at 100%", 3840, 2160, 1, False),
]

CHECK = r"""
() => {
  const W = innerWidth, out = {};
  out.scrollW = document.documentElement.scrollWidth;
  // elements sticking out of the viewport that are not clipped by an ancestor
  const clipped = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      const o = getComputedStyle(p); if (/(hidden|clip)/.test(o.overflowX + o.overflow)) return true; } return false; };
  out.wide = [...document.querySelectorAll('body *')].filter(el => {
      const r = el.getBoundingClientRect(); if (!r.width || getComputedStyle(el).visibility === 'hidden') return false;
      return (r.right > W + 1 || r.left < -1) && !clipped(el); }).slice(0, 6).map(el => el.tagName + '.' + el.className);
  const box = sel => { const el = document.querySelector(sel); if (!el) return null; const cs = getComputedStyle(el);
      if (cs.display === 'none' || +cs.opacity === 0 && !sel.includes('hl')) return null; const r = el.getBoundingClientRect();
      return r.width ? r : null; };
  const hit = (a, b) => a && b && a.left < b.right - 2 && b.left < a.right - 2 && a.top < b.bottom - 2 && b.top < a.bottom - 2;
  const pairs = [['.hl-l', '.hl-r'], ['.hl-r', '.hfocus'], ['.hl-l', '.discover'], ['.hl-r', '.discover'], ['.hfocus', '.discover'],
                 ['.hero .meta', '.hl-l'], ['.brand', '.links'], ['.links', '.navcta'], ['.brand', '.navcta'], ['.hl-l', '.tagpill']];
  out.overlaps = pairs.filter(([a, b]) => hit(box(a), box(b))).map(p => p.join(' x '));
  const panel = document.querySelector('.hero').getBoundingClientRect();
  out.heroClip = ['.hl-l', '.hl-r', '.discover', '.hfocus'].filter(s => { const r = box(s); return r && (r.left < panel.left - 1 || r.right > panel.right + 1 || r.bottom > panel.bottom + 1 || r.top < panel.top - 1); });
  const nav = document.querySelector('.bar').getBoundingClientRect(), h1 = box('.hl-l');
  out.navOverH1 = !!(h1 && h1.top < nav.bottom + 4);
  out.ready = { hero: !!document.querySelector('#heroFig.ready'), field: !!document.querySelector('#fieldFig.ready') };
  out.heroH = Math.round(panel.height);
  return out;
}
"""

def main():
    results = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for name, w, h, dpr, mobile in DEVICES:
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=min(dpr, 2), is_mobile=mobile, has_touch=mobile)
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.goto(URL, wait_until="load")
            page.wait_for_timeout(3500)
            # field scene starts when scrolled near; nudge it into view then back
            page.evaluate("document.getElementById('motion').scrollIntoView()"); page.wait_for_timeout(900)
            page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(1200)
            r = page.evaluate(CHECK)
            r["errors"] = errs[:3]; r["name"] = name; r["size"] = f"{w}x{h}"
            fn = "/tmp/qa/" + name.replace(" ", "_").replace("/", "-").replace("(", "").replace(")", "") + ".png"
            page.screenshot(path=fn)
            r["shot"] = fn
            results.append(r)
            ctx.close()
        b.close()
    json.dump(results, open("/tmp/qa/results.json", "w"), indent=1)
    for r in results:
        issues = []
        if r["scrollW"] > int(r["size"].split("x")[0]) + 1: issues.append(f"overflow {r['scrollW']}px {r['wide']}")
        if r["overlaps"]: issues.append("overlap " + ", ".join(r["overlaps"]))
        if r["heroClip"]: issues.append("clipped " + ", ".join(r["heroClip"]))
        if r["navOverH1"]: issues.append("nav over headline")
        if not (r["ready"]["hero"] and r["ready"]["field"]): issues.append(f"3D {r['ready']}")
        if r["errors"]: issues.append("errors " + " | ".join(r["errors"]))
        print(f"{r['name']:<30} {r['size']:<10} hero {r['heroH']:>4}px  " + ("OK" if not issues else "; ".join(issues)))

if __name__ == "__main__":
    main()
