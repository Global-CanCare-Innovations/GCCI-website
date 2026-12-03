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

im = cv2.imread(SRC)[:, :, ::-1].astype(np.float32)
H, W = im.shape[:2]
alpha = np.clip((255 - im[..., 1]) / 255, 0, 1)
rch = im[..., 0]
# isolate the ribbon component only (letters are set as real type)
red = ((im[..., 0] - im[..., 1]) > 60).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(red, 8)
rib_id = int(np.argmax(st[1:, 4])) + 1
rib_box = cv2.dilate((lab == rib_id).astype(np.uint8), np.ones((5, 5), np.uint8))
alpha_r = alpha * rib_box

A = cv2.resize(alpha_r, (W * K, H * K), interpolation=cv2.INTER_CUBIC)
R = cv2.resize(rch, (W * K, H * K), interpolation=cv2.INTER_CUBIC)
A = cv2.GaussianBlur(A, (0, 0), K * 0.6)
sil = (A > 0.5).astype(np.uint8)
solid = A > 0.8
# tone of each solid pixel: un-mix from white using alpha
r_pure = np.where(solid, 255 - (255 - R) / np.maximum(A, 1e-3), 255)
mid = (solid & (r_pure < 189) & (r_pure >= 164)).astype(np.uint8)
deep = (solid & (r_pure < 164)).astype(np.uint8)
ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (K * 6 + 1, K * 6 + 1))
def clean(m):
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), K * 0.5) > 0.5
    return m.astype(np.uint8)
# extend each tone from the solid interior out to (and past) the ribbon edge, so the
# facets meet the silhouette with no fringe; the silhouette clip trims them
label = np.zeros(sil.shape, np.uint8); label[mid > 0] = 1; label[deep > 0] = 2
seed = (solid & (sil > 0)).astype(np.uint8)
_, lab_idx = cv2.distanceTransformWithLabels(1 - seed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(seed)
lut = np.zeros(lab_idx.max() + 1, np.uint8)
order = cv2.distanceTransformWithLabels(1 - seed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1][ys, xs]
lut[order] = label[ys, xs]
full = lut[lab_idx]
near = cv2.dilate(sil, np.ones((K * 3, K * 3), np.uint8)) > 0
mid = ((full == 1) & near).astype(np.uint8)
deep = ((full == 2) & near).astype(np.uint8)
mid = mid | deep  # mid sits under deep, so the two never leave a hairline gap
mid, deep = clean(mid), clean(deep)

def smooth_path(cnt, eps=K * 0.38, corner_deg=50):
    p = cv2.approxPolyDP(cnt, eps, True)[:, 0, :].astype(float) / K
    n = len(p)
    if n < 3: return ''
    # corners keep sharp tangents; elsewhere Catmull-Rom -> cubic Bezier
    def ang(i):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        v1, v2 = b - a, c - b
        d = math.degrees(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1 @ v2))
        return abs(d)
    corner = [ang(i) > corner_deg for i in range(n)]
    d = f"M{p[0][0]:.2f} {p[0][1]:.2f}"
    for i in range(n):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        t1 = np.zeros(2) if corner[i] else (p2 - p0) / 6
        t2 = np.zeros(2) if corner[(i + 1) % n] else (p3 - p1) / 6
        c1, c2 = p1 + t1, p2 - t2
        d += f"C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}"
    return d + "Z"

def trace(mask):
    cnts, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return " ".join(smooth_path(c) for c in cnts if cv2.contourArea(c) > (K * K * 2))

def facets(mask, eps=K * 1.3):
    # shading regions are flat facets with straight edges: trace as clean polygons
    cnts, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cnts:
        if cv2.contourArea(c) < K * K * 40: continue
        p = cv2.approxPolyDP(c, eps, True)[:, 0, :] / K
        out.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in p) + "Z")
    return " ".join(out)

rib_all, rib_mid, rib_deep = trace(sil), facets(mid), facets(deep)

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
