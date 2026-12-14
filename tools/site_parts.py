"""Shared content and SVG visuals for the multi-page site (used by build_site.py)."""
import math, re

# ---------------- company ----------------
CO = dict(
    name='Global CanCare Innovations', legal='Global CanCare Innovations Private Limited', short='Global CanCare Innovations Pvt Ltd',
    cin='U72100MP2026PTC087812',
    street='Plot No. B-10 &amp; B-11, IT Park, Badwai, Jail Road, RGPV, Huzur', city='Bhopal', pin='462033', region='Madhya Pradesh', country='India',
    email='info@globalcancare.com', tel='+919755504005', tel_txt='+91&nbsp;97555&nbsp;04005', tel2='+918120115666', tel2_txt='+91&nbsp;81201&nbsp;15666',
)
ADDRESS = f"{CO['street']}, {CO['city']} {CO['pin']}, {CO['region']}, {CO['country']}"
VISION = ('To build a globally connected healthcare innovation company developing and commercialising advanced therapies, '
          'radiopharmaceuticals, AI-powered medical technologies and innovative healthcare solutions, '
          'making the next generation of healthcare more accessible and affordable.')

RD = '<span class="st rd"><i></i>In research &amp; development</span>'
OF = '<span class="st of"><i></i>Service offered</span>'
UD = '<span class="st rd"><i></i>Under development</span>'

# ---------------- signature visuals (viewBox 0 0 560 560) ----------------
def defs(p):
    return f"""<defs>
<radialGradient id="{p}gl" cx="38%" cy="32%" r="72%"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#c9f1e9"/><stop offset="1" stop-color="#2aa897"/></radialGradient>
<radialGradient id="{p}nu" cx="45%" cy="40%" r="60%"><stop offset="0" stop-color="#a6e3d8"/><stop offset="1" stop-color="#2f8f85"/></radialGradient>
<radialGradient id="{p}glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#1fae9c" stop-opacity=".55"/><stop offset=".5" stop-color="#7fd6c8" stop-opacity=".25"/><stop offset="1" stop-color="#bfeee6" stop-opacity="0"/></radialGradient>
<linearGradient id="{p}ab" gradientUnits="userSpaceOnUse" x1="280" y1="130" x2="280" y2="480"><stop offset="0" stop-color="#bdece2"/><stop offset=".5" stop-color="#7fd3c4"/><stop offset="1" stop-color="#2aa897"/></linearGradient>
</defs>"""

def rings():
    return '<circle cx="280" cy="280" r="270" fill="none" stroke="rgba(13,43,42,.1)"/><circle cx="280" cy="280" r="214" fill="none" stroke="rgba(13,43,42,.14)" stroke-dasharray="2 7"/><path d="M280 0V560M0 280H560" stroke="rgba(13,43,42,.07)"/>'

def vis_cgt(p='c'):
    s = [defs(p), rings(), f'<circle cx="280" cy="280" r="190" fill="url(#{p}glow)"/><g class="v-float">']
    s.append(f'<circle cx="280" cy="280" r="140" fill="url(#{p}gl)"/><ellipse cx="300" cy="292" rx="58" ry="50" fill="url(#{p}nu)" opacity=".85"/><circle cx="236" cy="226" r="22" fill="#ffffff" opacity=".7"/>')
    for k in range(14):
        a = k / 14 * 2 * math.pi + 0.2
        P = lambda r, da=0: (280 + r * math.cos(a + da), 280 + r * math.sin(a + da))
        (x0, y0), (x1, y1), (xl, yl), (xr, yr) = P(138), P(162), P(178, -0.07), P(178, 0.07)
        cls = ' class="lit"' if k in (1, 2) else ''
        s.append(f'<path{cls} d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}M{xl:.1f} {yl:.1f}L{x1:.1f} {y1:.1f}L{xr:.1f} {yr:.1f}" fill="none" stroke="#245b56" stroke-width="4" stroke-linecap="round"/>')
    s.append('</g><path d="M410 380Q440 410 448 432" fill="none" stroke="#1fae9c" stroke-width="2" stroke-dasharray="3 6"/>')
    s.append('<circle cx="468" cy="462" r="40" fill="#ffffff" stroke="rgba(13,43,42,.2)"/><circle cx="468" cy="462" r="40" fill="none" stroke="#1fae9c" stroke-width="2" stroke-dasharray="4 5"/><circle cx="458" cy="452" r="12" fill="#e3ecea"/>')
    return ''.join(s)

def vis_radio(p='r'):
    s = [defs(p), rings(), f'<circle cx="280" cy="280" r="160" fill="url(#{p}glow)"/>']
    s.append('<g class="v-orbit">')
    for rot, o in ((-24, .55), (36, .4)):
        s.append(f'<ellipse cx="280" cy="280" rx="210" ry="62" fill="none" stroke="#1fae9c" stroke-opacity="{o}" stroke-width="1.5" transform="rotate({rot} 280 280)"/>')
    s.append('<circle cx="482" cy="452" r="5" fill="#0d2b2a"/></g><g class="v-orbit r2">')
    s.append('<ellipse cx="280" cy="280" rx="210" ry="62" fill="none" stroke="#1fae9c" stroke-opacity=".3" stroke-width="1.5" transform="rotate(90 280 280)"/><circle cx="92" cy="330" r="5" fill="#0d2b2a"/></g>')
    s.append(f'<circle cx="280" cy="280" r="64" fill="url(#{p}gl)"/><circle cx="280" cy="280" r="20" fill="#0d2b2a"/><circle cx="273" cy="273" r="5" fill="#ffffff" opacity=".6"/><g class="v-comet">')
    for i in range(9):
        t = i / 8
        x = 360 + t * 110; y = 240 - t * 120 + 30 * math.sin(t * 3)
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2 + 4 * t:.1f}" fill="#1fae9c" style="animation-delay:{t * 1.2:.2f}s"/>')
    s.append('</g><circle cx="476" cy="104" r="36" fill="#ffffff" stroke="rgba(13,43,42,.2)"/><circle cx="476" cy="104" r="36" fill="none" stroke="#1fae9c" stroke-width="2" stroke-dasharray="4 5"/>')
    return ''.join(s)

def vis_immuno(p='i'):
    s = [defs(p), rings(), f'<circle cx="280" cy="290" r="200" fill="url(#{p}glow)"/><g class="v-float">']
    hx, hy = 280, 300
    s.append(f'<path d="M{hx} 470V{hy}" stroke="url(#{p}ab)" stroke-width="40" stroke-linecap="round"/>')
    for sgn, (ex, ey) in [(-1, (160, 150)), (1, (400, 150))]:
        s.append(f'<path d="M{hx} {hy}L{ex} {ey}" stroke="url(#{p}ab)" stroke-width="40" stroke-linecap="round"/>')
        dx, dy = ex - hx, ey - hy; L = math.hypot(dx, dy); nx, ny = sgn * -dy / L, sgn * dx / L
        ox, oy = nx * 44, ny * 44
        x0, y0 = hx + dx * .35 + ox, hy + dy * .35 + oy
        x1, y1 = ex + ox * .9, ey + oy * .9
        s.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="url(#{p}ab)" stroke-width="26" stroke-linecap="round" opacity=".9"/>')
        s.append(f'<circle cx="{(ex + x1) / 2 + dx / L * 26:.1f}" cy="{(ey + y1) / 2 + dy / L * 26:.1f}" r="9" fill="#0d2b2a"/>')
    s.append(f'<path d="M{hx - 8} 458V{hy + 10}M{hx - 8} {hy + 4}L184 176" stroke="#ffffff" stroke-opacity=".7" stroke-width="5" stroke-linecap="round" fill="none"/></g>')
    return ''.join(s)

def vis_clin(p='n'):
    s = [defs(p), rings()]
    nodes = [(280, 280, 16), (150, 190, 9), (410, 170, 9), (440, 330, 8), (330, 440, 8), (170, 390, 9), (90, 280, 6), (250, 110, 7), (500, 240, 6), (470, 450, 6), (110, 460, 6), (300, 520, 5)]
    edges = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (1, 6), (1, 7), (2, 7), (2, 8), (3, 8), (3, 9), (4, 9), (5, 10), (4, 11), (5, 6), (3, 4)]
    for a, b in edges:
        (x0, y0, _), (x1, y1, _) = nodes[a], nodes[b]
        lit = a == 0
        s.append(f'<path d="M{x0} {y0}L{x1} {y1}" stroke="{"#1fae9c" if lit else "rgba(13,43,42,.22)"}" stroke-width="{1.6 if lit else 1.2}"/>')
    s.append(f'<circle cx="280" cy="280" r="90" fill="url(#{p}glow)"/>')
    for i, (x, y, r) in enumerate(nodes):
        if i == 0:
            s.append(f'<circle cx="{x}" cy="{y}" r="34" fill="url(#{p}gl)"/><circle cx="{x}" cy="{y}" r="10" fill="#0d2b2a"/>')
        elif r >= 8:
            s.append(f'<g class="v-node" style="animation-delay:{i * 0.4:.1f}s"><circle cx="{x}" cy="{y}" r="{r + 9}" fill="none" stroke="#1fae9c" stroke-opacity=".35"/><circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" stroke="#1fae9c" stroke-width="3"/></g>')
        else:
            s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#0d2b2a"/>')
    return ''.join(s)

def svg(inner, cls='', label=''):
    a = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 560 560"{a}>{inner}</svg>'

MOTIF = {
 'cgt': '<svg viewBox="0 0 240 150" aria-hidden="true"><defs><radialGradient id="m1" cx="38%" cy="32%" r="70%"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#bfeee6"/><stop offset="1" stop-color="#3aa99b"/></radialGradient></defs><circle cx="120" cy="75" r="50" fill="url(#m1)"/><circle cx="106" cy="66" r="17" fill="#ffffff" opacity=".7"/><g stroke="#245b56" stroke-width="2.5" stroke-linecap="round" fill="none"><path d="M120 25V15M114 9L120 15L126 9"/><path d="M168 64L178 61M180 54L178 61L184 66"/><path d="M158 108L166 115M172 112L166 115L165 122"/><path d="M80 110L72 117M66 113L72 117L73 124"/><path d="M73 55L63 51M60 58L63 51L58 45"/></g></svg>',
 'rad': '<svg viewBox="0 0 240 150" aria-hidden="true"><defs><radialGradient id="m2" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#1fae9c"/><stop offset=".4" stop-color="#7fd6c8" stop-opacity=".7"/><stop offset="1" stop-color="#bfeee6" stop-opacity="0"/></radialGradient></defs><circle cx="120" cy="75" r="60" fill="none" stroke="rgba(13,43,42,.14)" stroke-dasharray="2 6"/><circle cx="120" cy="75" r="38" fill="url(#m2)"/><circle cx="120" cy="75" r="8" fill="#0d2b2a"/><ellipse cx="120" cy="75" rx="66" ry="22" fill="none" stroke="#1fae9c" stroke-opacity=".6" transform="rotate(-24 120 75)"/><circle cx="178" cy="53" r="4" fill="#1fae9c"/></svg>',
 'imm': '<svg viewBox="0 0 240 150" aria-hidden="true"><defs><linearGradient id="m3" gradientUnits="userSpaceOnUse" x1="80" y1="30" x2="160" y2="130"><stop offset="0" stop-color="#d9f6f0"/><stop offset="1" stop-color="#2aa897"/></linearGradient></defs><g fill="none" stroke="url(#m3)" stroke-width="16" stroke-linecap="round"><path d="M120 128V80"/><path d="M120 80L84 40"/><path d="M120 80L156 40"/></g><g fill="none" stroke="#ffffff" stroke-opacity=".75" stroke-width="3" stroke-linecap="round"><path d="M116 120V84"/><path d="M114 76L88 47"/></g><circle cx="80" cy="34" r="6" fill="#0d2b2a"/><circle cx="160" cy="34" r="6" fill="#0d2b2a"/></svg>',
}

# ---------------- platforms ----------------
P = {
 'cgt': dict(n='01', slug='platforms/cell-gene-therapy/', name='Cell &amp; Gene Therapy', plain='Cell & Gene Therapy', short='Cell &amp; Gene Therapy', h1='Cell &amp; Gene<br>Therapy', tag='Living medicines, made accessible.',
   focus='Development and commercialisation of advanced cellular and gene therapies.', status=RD, vis=vis_cgt, label='An engineered immune cell with receptors on its surface, approaching a target cell',
   blurb='Affordable cellular and gene therapies, built with international technology partners.', chips=['CAR-T', 'NK cells', 'TIL', 'GMP manufacturing'],
   ah='What we are<br><span class="soft">researching.</span>',
   areas=[('CAR-T cell therapies', 'For haematological malignancies and solid tumours.'), ('NK-cell therapies', 'Natural killer cell approaches to cancer.'), ('TIL therapies', 'Tumour-infiltrating lymphocytes, expanded to fight the tumour they came from.'), ('Next-generation therapies', 'New cell and gene therapy constructs and approaches.'), ('Affordable, accessible therapies', 'Cellular therapies designed to reach far more patients.'), ('GMP manufacturing &amp; partnerships', 'Manufacturing infrastructure and technology partnerships.')],
   obj='We aim to develop indigenous capabilities, and to collaborate with international technology partners, research institutions and <span class="soft">biotechnology companies.</span>',
   rel=['clin', 'imm'], cta='Building cell therapy<br><span class="soft">with us?</span>',
   who='Technology partners, research institutions and biotechnology companies working on cellular and gene therapies.',
   desc='Cell and gene therapy research at Global CanCare Innovations: CAR-T, NK-cell and TIL therapies, next-generation and affordable cellular therapies, and GMP manufacturing partnerships.'),
 'rad': dict(n='02', slug='platforms/radiopharmaceuticals/', name='Radiopharmaceuticals', plain='Radiopharmaceuticals', short='Radiopharmaceuticals', h1='Radiopharma&shy;ceuticals', tag='Targeted radiation.',
   focus='Development of radiopharmaceuticals and targeted nuclear medicine therapies.', status=RD, vis=vis_radio, label='An isotope core with orbits, and a ligand travelling to a target',
   blurb='The value chain from isotope production to radioligand discovery and theranostics.', chips=['Cyclotron &amp; isotopes', 'Radioligands', 'Alpha &amp; beta', 'Theranostics'],
   ah='Across the<br><span class="soft">value chain.</span>',
   areas=[('Isotopes &amp; cyclotron technology', 'Radioisotope production and the technology behind it.'), ('Radiopharmaceutical R&amp;D', 'Research into new radiopharmaceuticals.'), ('Radioligand discovery', 'Discovering and developing molecules that carry isotopes to their target.'), ('Targeted alpha &amp; beta therapies', 'Radiation delivered precisely where it is needed.'), ('Theranostics', 'One molecule to image and to treat: precision oncology.'), ('Radiochemistry &amp; manufacturing', 'Laboratories and manufacturing infrastructure.')],
   obj='Our objective is to build capabilities across the radiopharmaceutical value chain, from discovery and isotope production to clinical development and <span class="soft">commercialisation.</span>',
   chain=['Isotope', 'Radiochemistry', 'Radioligand', 'Clinical development', 'Commercialisation'],
   rel=['clin', 'cgt'], cta='Working on radioligands<br><span class="soft">or isotopes?</span>',
   who='Isotope producers, radiochemistry groups, research institutions and pharmaceutical companies.',
   desc='Radiopharmaceutical research at Global CanCare Innovations: isotope and cyclotron technology, radioligand discovery, targeted alpha and beta therapies, theranostics and radiochemistry.'),
 'imm': dict(n='03', slug='platforms/immunotherapy/', name='Immunotherapy &amp; Therapeutics', plain='Immunotherapy & Therapeutics', short='Immunotherapy', h1='Immunotherapy<br>&amp; Therapeutics', tag='Accessible therapeutics.',
   focus='Development of innovative and affordable cancer therapeutics.', status=RD, vis=vis_immuno, label='A glass antibody shaped like the letter Y',
   blurb='Immunotherapies, antibodies and biologics, developed and licensed to reach more patients.', chips=['Monoclonal antibodies', 'Biologics', 'Combinations', 'Licensing'],
   ah='What we are<br><span class="soft">researching.</span>',
   areas=[('Immunotherapy drugs', 'Innovative drugs that help the immune system fight cancer.'), ('Monoclonal antibodies &amp; biologics', 'Targeted biologic medicines.'), ('Novel cancer therapeutics', 'New therapeutic approaches to cancer.'), ('Combination immunotherapy', 'Therapies designed to work better together.'), ('Affordable cancer treatments', 'Development and commercialisation with access in mind.'), ('Collaborations &amp; licensing', 'Research collaborations and licensing of drug technologies.')],
   obj='Our long-term objective is to develop and commercialise affordable therapies that make advanced cancer treatment <span class="soft">more accessible.</span>',
   rel=['cgt', 'clin'], cta='Have a drug technology<br><span class="soft">to develop?</span>',
   who='Innovators with immunotherapy, antibody or biologic technologies looking for development and licensing partners.',
   desc='Immunotherapy and therapeutics research at Global CanCare Innovations: immunotherapy drugs, monoclonal antibodies and biologics, combination approaches, and licensing of drug technologies.'),
 'radiq': dict(n='04', slug='radiq/', name='RadIQ', plain='RadIQ', short='RadIQ', focus='Intelligent medical imaging: AI enhancement, reconstruction and analysis for CT, MRI, X-ray and mammography.'),
 'clin': dict(n='05', slug='clinical-research/', name='Clinical Research &amp; Development', plain='Clinical Research & Development', short='Clinical R&amp;D', h1='Clinical Research<br>&amp; Development', tag='Your development partner in India.',
   focus='Clinical development and research support for global biotechnology and pharmaceutical innovators.', status=OF, vis=vis_clin, label='A network of linked clinical sites',
   ah='What we<br><span class="soft">offer.</span>',
   areas=[('Feasibility &amp; site identification', 'Finding the right hospitals and sites for your study.'), ('Hospital &amp; investigator partnerships', 'Introductions to experienced investigators.'), ('Trial coordination', 'Clinical trial coordination and project management.'), ('Regulatory &amp; ethics', 'Coordination with regulators and ethics committees.'), ('CRO &amp; CDMO partnerships', 'Access to qualified research and manufacturing partners.'), ('Entering India', 'Clinical development support for international biotechnology companies.')],
   trials=['Cell and gene therapy, including CAR-T and NK cells', 'Radiopharmaceutical and radioligand therapy', 'Immunotherapy and biologics', 'Novel oncology drugs and therapeutics', 'Clinical validation of medical technologies and diagnostics'],
   obj='Our objective is to build a network of clinical research partners, and to become a preferred India development partner for <span class="soft">international innovators.</span>',
   rel=['cgt', 'rad'], cta='Planning a study<br><span class="soft">in India?</span>',
   who='Biotechnology, pharmaceutical and medical technology companies planning clinical programmes in India.',
   desc='Clinical research and development in India for global innovators: feasibility and site identification, investigator partnerships, trial coordination, regulatory and ethics coordination, and CRO/CDMO partnerships.'),
}
ORDER = ['cgt', 'rad', 'imm', 'radiq', 'clin']
