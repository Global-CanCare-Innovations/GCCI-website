"""Rebuild the Global CanCare logo as clean vector, recoloured to the GCCI teal theme,
with a slim INNOVATIONS third line. Ribbon: traced from the source in its three tones.
Type: real Montserrat outlines placed letter-by-letter where the original letters sit."""
import cv2, numpy as np, math, os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

SRC = '/mnt/user-data/uploads/2e89a6a8-image.png'
FONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
OUT = '/home/claude/logo2/final'
os.makedirs(OUT, exist_ok=True)
K = 8  # trace at 8x

# ---- ribbon: traced from the clean 4500px master (three flat reds) ----
HI = '/mnt/user-data/uploads/9e01d582-image.png'
hi = cv2.imread(HI, cv2.IMREAD_UNCHANGED)[:, :, :3][:, :, ::-1].astype(np.int32)
PAL = np.array([[255, 255, 255], [205, 32, 39], [174, 30, 35], [155, 27, 30]])
d = ((hi[:, :, None, :] - PAL[None, None, :, :]) ** 2).sum(-1)
cls = d.argmin(-1).astype(np.uint8)          # 0 white, 1 bright, 2 mid, 3 deep
sil = (cls > 0).astype(np.uint8)
# drop specks (the master has a stray dot)
n, lab, st, _ = cv2.connectedComponentsWithStats(sil, 8)
keep = np.zeros(n, bool); keep[1:] = st[1:, 4] > 5000
sil = keep[lab].astype(np.uint8)
mid = ((cls >= 2) & (sil > 0)).astype(np.uint8)   # mid also covers deep: no hairline gaps
deep = ((cls == 3) & (sil > 0)).astype(np.uint8)
ys, xs = np.nonzero(sil)
bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
# place it exactly where the ribbon sits in the Global CanCare lockup
SCALE = 184.5 / (bx1 - bx0)
OX, OY = 11.0 - bx0 * SCALE, 16.0 - by0 * SCALE

def smooth_path(cnt, eps=1.6, corner_deg=38):
    p = cv2.approxPolyDP(cnt, eps, True)[:, 0, :].astype(float)
    n = len(p)
    if n < 3: return ''
    def ang(i):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        v1, v2 = b - a, c - b
        return abs(math.degrees(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1 @ v2)))
    corner = [ang(i) > corner_deg for i in range(n)]
    q = p * SCALE + [OX, OY]
    dd = f"M{q[0][0]:.2f} {q[0][1]:.2f}"
    for i in range(n):
        p0, p1, p2, p3 = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        # straight runs stay straight: no tangent where the polyline is nearly collinear over long spans
        t1 = np.zeros(2) if corner[i] else (p2 - p0) / 6
        t2 = np.zeros(2) if corner[(i + 1) % n] else (p3 - p1) / 6
        c1, c2 = p1 + t1, p2 - t2
        dd += f"C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return dd + "Z"

def trace(mask):
    cnts, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return " ".join(smooth_path(c) for c in cnts if cv2.contourArea(c) > 400)

rib_all, rib_mid, rib_deep = trace(sil), trace(mid), trace(deep)

# ---------- type ----------
def glyphs(weight):
    f = TTFont(FONT)
    inst = instantiateVariableFont(f, {"wght": weight}, inplace=False)
    return inst.getGlyphSet(), inst.getBestCmap()

def word(text, boxes, cap_px, baseline, weight):
    gs, cmap = glyphs(weight)
    s = cap_px / 700
    out = []
    for ch, (x, y, w, h) in zip(text, boxes):
        g = cmap[ord(ch)]
        bp = BoundsPen(gs); gs[g].draw(bp); gx0 = bp.bounds[0]
        pen = SVGPathPen(gs); gs[g].draw(pen)
        tx = x - gx0 * s
        out.append(f'<path transform="translate({tx:.2f} {baseline:.2f}) scale({s:.5f} {-s:.5f})" d="{pen.getCommands()}"/>')
    return "".join(out)

GLOBAL_BOXES = [(197, 121, 30, 32), (233, 121, 24, 32), (258, 121, 35, 32), (297, 121, 30, 31), (328, 121, 34, 31), (366, 121, 23, 31)]
CANCARE_BOXES = [(79, 158, 41, 43), (121, 158, 48, 42), (172, 158, 42, 42), (219, 158, 41, 43), (260, 158, 49, 42), (312, 158, 39, 42), (357, 158, 34, 42)]
# sub-pixel corrections: alpha bboxes include ~0.5px antialias each side
G_BOX = [(x + 0.4, y, w, h) for x, y, w, h in GLOBAL_BOXES]
C_BOX = [(x + 0.4, y, w, h) for x, y, w, h in CANCARE_BOXES]
t_global = word("GLOBAL", G_BOX, 30.6, 152.3, 660)
t_cancare = word("CANCARE", C_BOX, 41.4, 199.6, 800)

# INNOVATIONS: slim, tracked to span CANCARE exactly
def spaced(text, x0, x1, cap_px, baseline, weight):
    gs, cmap = glyphs(weight)
    s = cap_px / 700
    adv = [gs[cmap[ord(c)]].width * s for c in text]
    # ink bounds of first and last glyph so the line aligns optically to CANCARE's ink
    def b(c):
        bp = BoundsPen(gs); gs[cmap[ord(c)]].draw(bp); return bp.bounds
    lead = b(text[0])[0] * s
    trail = (gs[cmap[ord(text[-1])]].width - b(text[-1])[2]) * s
    natural = sum(adv) - lead - trail
    track = (x1 - x0 - natural) / (len(text) - 1)
    out, x = [], x0 - lead
    for c, a in zip(text, adv):
        pen = SVGPathPen(gs); gs[cmap[ord(c)]].draw(pen)
        out.append(f'<path transform="translate({x:.2f} {baseline:.2f}) scale({s:.5f} {-s:.5f})" d="{pen.getCommands()}"/>')
        x += a + track
    return "".join(out), track
t_innov, track = spaced("INNOVATIONS", 80.0, 390.6, 12.6, 224.0, 380)

THEMES = {
    # name: (main, fold, deep, type, innovations, background)
    "teal": ("#17a391", "#0f7f71", "#0b5f56", "#13917f", "#0d2b2a", None),
    "teal-ink": ("#17a391", "#0f7f71", "#0b5f56", "#0d2b2a", "#127a6e", None),
    "on-dark": ("#2cc2ad", "#169a89", "#0f7569", "#f2f6f5", "#7fd6c8", "#0d2b2a"),
}
VB = "0 0 402 236"

def logo(theme, with_bg=False):
    main, fold, deep, typ, inn, bg = THEMES[theme]
    bgrect = f'<rect width="402" height="236" fill="{bg}"/>' if (with_bg and bg) else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB}" role="img" aria-label="Global CanCare Innovations">
<title>Global CanCare Innovations</title>{bgrect}
<defs><clipPath id="rib-{theme}"><path d="{rib_all}" clip-rule="evenodd"/></clipPath></defs>
<g clip-path="url(#rib-{theme})"><rect x="0" y="0" width="215" height="215" fill="{main}"/><path d="{rib_mid}" fill="{fold}" fill-rule="evenodd"/><path d="{rib_deep}" fill="{deep}" fill-rule="evenodd"/></g>
<g fill="{typ}">{t_global}{t_cancare}</g>
<g fill="{inn}">{t_innov}</g>
</svg>'''

def ribbon_only(theme, size_vb="8 12 194 194"):
    main, fold, deep, *_ = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{size_vb}"><defs><clipPath id="rc-{theme}"><path d="{rib_all}" clip-rule="evenodd"/></clipPath></defs>
<g clip-path="url(#rc-{theme})"><rect x="0" y="0" width="215" height="215" fill="{main}"/><path d="{rib_mid}" fill="{fold}" fill-rule="evenodd"/><path d="{rib_deep}" fill="{deep}" fill-rule="evenodd"/></g></svg>'''

if __name__ == "__main__":
    for t in THEMES:
        open(f"{OUT}/gcci-logo-{t}.svg", "w").write(logo(t, with_bg=False))
    open(f"{OUT}/gcci-ribbon.svg", "w").write(ribbon_only("teal"))
    open(f"{OUT}/gcci-ribbon-on-dark.svg", "w").write(ribbon_only("on-dark"))
    print("track", round(track, 2), "rib paths", len(rib_all), len(rib_mid), len(rib_deep))
