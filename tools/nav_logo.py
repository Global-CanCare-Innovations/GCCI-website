import re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
src = open('/home/claude/gcci-website/assets/brand/gcci-logo-teal-ink.svg').read()
rib_all = re.search(r'<clipPath id="[^"]+"><path d="([^"]+)"', src).group(1)
paths = re.findall(r'<path d="([^"]+)" fill="(#[0-9a-f]+)" fill-rule="evenodd"/>', src)
rib_mid, rib_deep = paths[0][0], paths[1][0]
_cache = {}
def gl(w):
    if w not in _cache:
        inst = instantiateVariableFont(TTFont(FONT), {"wght": w}, inplace=False)
        _cache[w] = (inst.getGlyphSet(), inst.getBestCmap())
    return _cache[w]
def ink(gs, g):
    bp = BoundsPen(gs); gs[g].draw(bp); return bp.bounds
def run(text, x0, base, cap, w, track=0.0):
    """natural run starting with ink at x0; returns paths and ink right edge"""
    gs, cm = gl(w); s = cap / 700
    out = []; x = x0 - ink(gs, cm[ord(text[0])])[0] * s; right = x0
    for c in text:
        if c == ' ':
            x += gs[cm[32]].width * s + track; continue
        g = cm[ord(c)]
        pen = SVGPathPen(gs); gs[g].draw(pen)
        out.append(f'<path transform="translate({x:.2f} {base:.2f}) scale({s:.5f} {-s:.5f})" d="{pen.getCommands()}"/>')
        right = x + ink(gs, g)[2] * s
        x += gs[g].width * s + track
    return ''.join(out), right
def fit(text, x0, x1, base, cap, w):
    gs, cm = gl(w); s = cap / 700
    _, r = run(text, x0, base, cap, w)
    tr = (x1 - r) / (len(text) - 1)
    return run(text, x0, base, cap, w, tr)[0]
RIB = lambda cid: f'<defs><clipPath id="{cid}"><path d="{rib_all}" clip-rule="evenodd"/></clipPath></defs><g clip-path="url(#{cid})"><rect x="0" y="0" width="215" height="215" fill="#17a391"/><path d="{rib_mid}" fill="#0f7f71" fill-rule="evenodd"/><path d="{rib_deep}" fill="#0b5f56" fill-rule="evenodd"/></g>'

# Option B: same stack, small-size cut (heavier, larger INNOVATIONS)
def opt_b():
    s = src
    # rebuild INNOVATIONS: heavier and larger, still spanning CANCARE (80 -> 390.6)
    inn = fit("INNOVATIONS", 80.0, 390.6, 229.0, 17.0, 600)
    s = re.sub(r'<g fill="#127a6e">.*?</g>', f'<g fill="#127a6e">{inn}</g>', s, flags=re.S)
    s = s.replace('viewBox="0 0 402 236"', 'viewBox="0 0 402 236"')
    return s

# Option C: horizontal lockup built for the nav
def opt_c():
    x0 = 222.0
    g1, r1 = run("GLOBAL", x0, 104, 46, 660)
    g2, r2 = run("CANCARE", r1 + 17, 104, 46, 800)
    inn = fit("INNOVATIONS", x0, r2, 168, 34, 600)
    W = r2 + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="4 10 {W - 4:.1f} 206" role="img" aria-label="Global CanCare Innovations"><title>Global CanCare Innovations</title>{RIB("rc-nav")}<g fill="#0d2b2a">{g1}{g2}</g><g fill="#127a6e">{inn}</g></svg>''', W

if __name__ == '__main__':
    open('/tmp/nav-b.svg', 'w').write(opt_b())
    c, W = opt_c(); open('assets/brand/gcci-logo-nav.svg', 'w').write(c)
    print('C width', W, 'aspect', (W - 4) / 206)
