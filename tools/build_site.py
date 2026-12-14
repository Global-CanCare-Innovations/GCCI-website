"""Build the multi-page Global CanCare Innovations site.

    python3 tools/build_site.py            # production build into the repo (pretty URLs: /about/)
    python3 tools/build_site.py preview    # preview build into /tmp/preview (relative links: about/index.html)

Set LAUNCH = True when the site is approved, to drop the noindex tag and the draft banners.
"""
import os, sys, json, re, shutil, posixpath
sys.path.insert(0, os.path.dirname(__file__))
from site_parts import CO, ADDRESS, VISION, RD, OF, UD, P, ORDER, MOTIF, svg, vis_cgt, vis_radio, vis_immuno, vis_clin

LAUNCH = False          # remove noindex everywhere
LEGAL_REVIEWED = False  # hide the "draft for legal review" banners
V = '21'                # cache-busting tag for css/js
SITE = 'https://cancareinnovations.com/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'prod'
OUT = ROOT if MODE == 'prod' else '/home/claude/preview'

CUR = ''  # site path of the page being built, e.g. 'about/'

IC = {
  'phone': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 3.6l2.6-.4 1.6 4.1-2 1.5a12.5 12.5 0 0 0 6.4 6.4l1.5-2 4.1 1.6-.4 2.6c-.2 1.1-1.2 1.9-2.3 1.8C10.9 18.8 5.2 13.1 4.8 5.9c-.1-1.1.7-2.1 1.8-2.3z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
  'mail': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5.5" width="17" height="13" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M4.5 7.5l7.5 5.5 7.5-5.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
  'arrow': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  'down': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}
def ic(k): return f'<i>{IC[k]}</i>'

def u(target):
    """Link from the current page to a site path ('' = home, 'about/', 'assets/x.css', 'about/#contact')."""
    path, _, frag = target.partition('#')
    frag = '#' + frag if frag else ''
    if MODE == 'prod':
        return '/' + path + frag
    rel = posixpath.relpath(path or '.', CUR or '.') if path else posixpath.relpath('.', CUR or '.')
    if path == '' or path.endswith('/'):
        rel = (rel.rstrip('/') + '/' if rel != '.' else '') + 'index.html'
    return rel + frag

# ---------------- head ----------------
def org_ld():
    return {"@type": "Organization", "@id": SITE + "#org", "name": CO['name'], "legalName": CO['legal'], "url": SITE,
            "description": "Global CanCare Innovations is a life sciences, healthcare technology and clinical development company working on cell and gene therapy, radiopharmaceuticals, immunotherapy, AI-powered medical imaging (RadIQ) and clinical research in India.",
            "email": CO['email'], "telephone": "+91-9755504005",
            "address": {"@type": "PostalAddress", "streetAddress": "Plot No. B-10 and B-11, IT Park, Badwai, Jail Road, RGPV, Huzur", "addressLocality": "Bhopal", "postalCode": "462033", "addressRegion": "Madhya Pradesh", "addressCountry": "IN"},
            "identifier": {"@type": "PropertyValue", "propertyID": "CIN", "value": CO['cin']},
            "logo": {"@type": "ImageObject", "url": SITE + "assets/brand/gcci-logo-teal-ink.png", "width": 2412, "height": 1416},
            "knowsAbout": ["Precision oncology", "Cell and gene therapy", "CAR-T", "NK cell therapy", "TIL therapy", "Radiopharmaceuticals", "Radioligand therapy", "Theranostics", "Immunotherapy", "Monoclonal antibodies", "AI medical imaging", "Clinical research in India"]}

def head(title, desc, path, crumbs=None, noindex=False, intro=False, extra_ld=None):
    url = SITE + path
    graph = [org_ld(),
             {"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": CO['name'], "publisher": {"@id": SITE + "#org"}, "inLanguage": "en"},
             {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc, "isPartOf": {"@id": SITE + "#site"}, "about": {"@id": SITE + "#org"}, "inLanguage": "en"}]
    if crumbs:
        items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE}] + [
            {"@type": "ListItem", "position": i + 2, "name": n, "item": SITE + p} for i, (n, p) in enumerate(crumbs)]
        graph.append({"@type": "BreadcrumbList", "itemListElement": items})
    if extra_ld: graph.append(extra_ld)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    robots = '<meta name="robots" content="noindex, nofollow">' if (noindex or not LAUNCH) else ''
    introjs = ("<script>try{if(!sessionStorage.getItem('gcci-intro')&&!matchMedia('(prefers-reduced-motion: reduce)').matches){"
               "var h=document.documentElement;h.classList.add('intro');setTimeout(function(){if(h.classList.contains('intro')){h.classList.add('play');window.__introT=performance.now()}},400)}}catch(e){}</script>") if intro else ''
    def ua(p):  # import-map URL: must start with / or ./ and never gets index.html
        if MODE == 'prod': return '/' + p
        r = posixpath.relpath(p, CUR or '.') + ('/' if p.endswith('/') else '')
        return r if r.startswith('.') else './' + r
    if MODE == 'prod':
        imp = json.dumps({"imports": {"three": ua('assets/vendor/three/three.module.min.js'), "three/addons/": ua('assets/vendor/three/addons/')}})
        fontlink = f'<link rel="preload" href="{u("assets/fonts/Geist-Variable.woff2")}" as="font" type="font/woff2" crossorigin>'
    else:  # the private preview host only serves our own files plus public CDNs
        imp = json.dumps({"imports": {"three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js", "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}})
        fontlink = '<link href="https://fonts.googleapis.com/css2?family=Geist:wght@200..600&amp;display=swap" rel="stylesheet">\n<meta name="claude:search" content="Private preview of the Global CanCare Innovations website: a light teal, multi-page company profile with a 3D glass cell, five innovation platform pages, RadIQ imaging, About, legal drafts and a hidden blog. Like a biotech company website.">'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f2f6f5">
<meta name="color-scheme" content="light">
<title>{title}</title>
{robots}
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="{u('favicon.ico')}" sizes="48x48">
<link rel="icon" href="{u('favicon.svg')}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{u('apple-touch-icon.png')}">
<link rel="manifest" href="{u('site.webmanifest')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{CO['name']}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="en">
<meta property="og:image" content="{SITE}assets/brand/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Global CanCare Innovations: engineering the future of precision oncology">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}assets/brand/og-image.jpg">
<script type="application/ld+json">{ld}</script>
{fontlink}
<link rel="stylesheet" href="{u('assets/css/site.css')}?v={V}">
{introjs}
<script type="importmap">{imp}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

NAV = [('About', 'about/'), ('Platforms', 'platforms/'), ('RadIQ', 'radiq/'), ('Clinical R&amp;D', 'clinical-research/'), ('Projects', 'projects/')]

def nav(active=''):
    links = ''.join(f'<a href="{u(p)}"{" aria-current=page" if p == active else ""}>{n}</a>' for n, p in NAV)
    return f"""<nav class="top" aria-label="Main"><div class="bar">
  <a class="brand" href="{u('')}" aria-label="Global CanCare Innovations home">
    <img class="lock" src="{u('assets/brand/gcci-logo-nav.svg')}" alt="Global CanCare Innovations" width="143" height="34">
    <img class="rib" src="{u('favicon.svg')}" alt="Global CanCare Innovations" width="30" height="30">
  </a>
  <div class="links">{links}</div>
  <a class="pill dark navcta" href="#contact">{ic("phone")}<span class="lg">Contact us</span><span class="sm">Contact</span></a>
  <button class="menubtn" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Open menu"><span></span><span></span></button>
</div></nav>
<div class="msheet" id="mnav" hidden>{links}<a class="pill dark" href="#contact">{ic("phone")}Contact us</a></div>
"""

def footer():
    plat = ''.join(f'<a href="{u(P[k]["slug"])}">{P[k]["short"]}</a><br>' for k in ORDER)
    return f"""<footer>
  <div class="giant" aria-hidden="true"><svg viewBox="0 0 1000 250"><defs><linearGradient id="gg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#127a6e"/><stop offset=".62" stop-color="#7fd6c8"/><stop offset="1" stop-color="#7fd6c8" stop-opacity=".25"/></linearGradient></defs>
    <text x="500" y="150" text-anchor="middle" textLength="984" lengthAdjust="spacingAndGlyphs" font-size="150" font-weight="300" letter-spacing="-7" fill="url(#gg)">Global CanCare</text>
    <text x="500" y="226" text-anchor="middle" textLength="976" lengthAdjust="spacing" font-size="42" font-weight="400" fill="#3fae9f">INNOVATIONS</text></svg></div>
  <div class="flegal">
    <div><b>{CO['name']}</b><a href="mailto:{CO['email']}">{CO['email']}</a><br><a href="tel:{CO['tel']}">{CO['tel_txt']}</a><br><a href="{u('about/#contact')}">Company information</a></div>
    <div><b>Platforms</b>{plat}</div>
    <div><b>Company</b><a href="{u('about/')}">About us</a><br><a href="{u('projects/')}">Projects</a><br><a href="#contact">Contact</a></div>
    <div><b>Legal</b><a href="{u('privacy/')}">Privacy notice</a><br><a href="{u('terms/')}">Terms of use</a><br><a href="{u('medical-disclaimer/')}">Medical disclaimer</a><br><a href="{u('accessibility/')}">Accessibility</a></div>
  </div>
  <div class="fine"><span>© <span id="yr">2026</span> {CO['short']}</span></div>
</footer>
<script type="module" src="{u('assets/js/main.js')}?v={V}"></script>
</body>
</html>
"""

def conn(a=.5, b=.5):
    return f'<div class="conn" data-from="{a}" data-to="{b}"></div>'

def contact(label, short, h, text, btn='Start a conversation'):
    return f"""<section class="panel contact" id="contact">
  <div class="rglow" aria-hidden="true"></div>
  <img class="rib3d" src="{u('assets/img/ribbon-3d.png')}" alt="" width="700" height="727">
  <div class="meta"><span>{label}</span><span></span><span>{short}</span></div>
  <div class="cwrap">
    <h2>{h}</h2>
    <p class="lead">{text}</p>
    <div class="cbtns"><a class="pill dark" href="mailto:{CO['email']}">{ic('mail')}{btn}</a><a class="pill glass" href="tel:{CO['tel']}">{ic('phone')}{CO['tel_txt']}</a></div>
    <span class="mail">{CO['email']}</span>
  </div>
</section>"""

def crumb(*parts):
    out = [f'<a href="{u("")}">Home</a>']
    for n, p in parts[:-1]:
        out.append(f'<a href="{u(p)}">{n}</a>')
    out.append(f'<span aria-current="page" style="color:var(--ink)">{parts[-1][0]}</span>')
    return '<nav class="crumb" aria-label="Breadcrumb">' + ' <span class="soft">/</span> '.join(out) + '</nav>'

def card(i, t, x, n=True):
    return f'<div class="card">{f"<div class=num>{i + 1:02d}</div>" if n else ""}<b style="font-weight:500;font-size:19px;letter-spacing:-.02em">{t}</b><p>{x}</p></div>'

# ---------------- pages ----------------
def page_home():
    pc = ''
    for k in ['cgt', 'rad', 'imm']:
        d = P[k]
        pc += f"""<a class="card" href="{u(d['slug'])}">
<div class="shot"><img src="{u(f'assets/img/p-{k}.jpg')}" alt="" width="1200" height="800" loading="lazy"></div>
<div class="num">{d['n']} · {d['tag'].rstrip('.')}</div>
<h3>{d['name'].replace(' &amp; Therapeutics', '')}</h3>
<p>{d['blurb']}</p>
<div class="chips">{''.join(f'<span>{c}</span>' for c in d['chips'])}</div>
<div class="foot">{d['status']}<span class="go">Explore →</span></div></a>"""
    pc += f"""<a class="card" href="{u('radiq/')}">
<div class="shot"><img src="{u('assets/img/p-radiq.jpg')}" alt="" width="1200" height="800" loading="lazy"></div>
<div class="num">04 · Intelligent medical imaging</div>
<h3>Rad<span style="color:var(--teal-d)">IQ</span></h3>
<p>AI enhancement, reconstruction and analysis for medical images. Our own software brand.</p>
<div class="chips"><span>CT</span><span>MRI</span><span>X-ray</span><span>Mammography</span></div>
<div class="foot">{RD}<span class="go">Visit RadIQ →</span></div></a>"""
    chips = ''.join(f'<span>{c}</span>' for c in ['Feasibility &amp; sites', 'Investigator partnerships', 'Trial coordination', 'Regulatory &amp; ethics', 'CRO / CDMO', 'Entering India'])
    pc += f"""<div class="card wide">
<div class="wv shot"><img src="{u('assets/img/p-clin.jpg')}" alt="" width="1200" height="800" loading="lazy"></div>
<div class="wb"><div class="num">05 · Your development partner in India</div>
<h3>Clinical Research &amp; Development</h3>
<p>For global biotechnology and pharmaceutical innovators running clinical programmes in India: sites, investigators, coordination and regulatory support.</p>
<div class="chips">{chips}</div>
<div class="foot">{OF}<a class="pill dark sm" href="{u('clinical-research/')}">{ic("arrow")}Plan a study in India</a></div></div></div>"""
    A = ['Clinical research and trial facilitation', 'Clinical development services', 'Technology partnerships', 'Licensing and distribution', 'Research and development collaborations', 'Software licensing and subscriptions', 'Technology and project management services']
    B = ['Proprietary cell and gene therapies', 'Radiopharmaceutical molecules and technologies', 'Immunotherapy drugs and biologics', 'RadIQ imaging software and AI algorithms', 'Licensing, commercialisation and manufacturing of our technologies']
    rows = [('cgt', 'CAR-T, NK-cell and TIL approaches, designed for affordability.'), ('rad', 'Radioligands, targeted alpha and beta therapies, theranostics.'), ('imm', 'Antibodies, biologics and combination approaches.'), ('radiq', 'AI enhancement and reconstruction for medical imaging.')]
    nr = ''.join(f'<a class="nrow" href="{u(P[k]["slug"])}"><span class="num">{i + 1:02d}</span><span class="t">{P[k]["name"]}</span><span class="d">{x}</span><span class="dot" aria-hidden="true"></span></a>' for i, (k, x) in enumerate(rows))
    return head('Global CanCare Innovations · Engineering the future of precision oncology',
                'Global CanCare Innovations develops advanced therapies, radiopharmaceuticals and AI-powered medical imaging, and supports clinical development in India for global innovators.',
                '', intro=True) + nav() + f"""
<div class="veil" aria-hidden="true">
{INTRO_RINGS}
<div class="ldt">Loading…</div>
<div class="ilk">{INTRO_LOCKUP}</div>
</div>
<main class="page" id="main">

<header class="panel hero" id="top">
  <div class="fig" id="heroFig"></div>
  <svg class="rings" aria-hidden="true" viewBox="0 0 400 400">
    <circle cx="200" cy="200" r="198"/><circle cx="200" cy="200" r="150"/><circle cx="200" cy="200" r="104" class="dash"/>
    <path d="M200 0V400M0 200H400"/>
    <circle cx="200" cy="2" r="3" class="dot"/><circle cx="398" cy="200" r="3" class="dot"/><circle cx="200" cy="398" r="3" class="dot"/><circle cx="2" cy="200" r="3" class="dot"/>
  </svg>
  <div class="tagpill"><i></i>Targeted therapy</div>
  <div class="meta"><span>Global CanCare Innovations</span><span>Therapies · Imaging AI · Clinical development</span><span>[ 01 / 07 ]</span></div>
  <h1><span class="hl hl-l">Engineering<br>the future</span><span class="hl hl-r">of precision<br>oncology</span></h1>
  <div class="hfocus">
    <svg class="elbow" viewBox="0 0 120 70" aria-hidden="true"><path d="M0 1H56Q70 1 70 15V69"/><circle cx="70" cy="66" r="4"/></svg>
    <b>Our focus</b>
    <p>Advanced therapies, AI imaging and clinical development, built to make cancer care precise and accessible.</p>
  </div>
  <a class="pill glass discover" href="#vision">{ic("down")}Discover more</a>
  <button class="motionbtn" type="button" aria-pressed="false"><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 2v8M9 2v8" stroke="currentColor" stroke-width="2"/></svg><span>Pause motion</span></button>
</header>

{conn(.22, .58)}

<section class="panel vision off-r3 rv" id="vision">
  <div class="meta"><span>Our vision</span><span></span><span>[ 02 / 07 ]</span></div>
  <p class="statement" id="stmt">{VISION}</p>
</section>

{conn(.8, .3)}

<section class="panel off-l2 rv" id="platforms">
  <div class="meta"><span>Our Innovation Platforms</span><span></span><span>[ 03 / 07 ]</span></div>
  <div class="head2"><h2>Five platforms.<br><span class="soft">One company.</span></h2><p class="lead">Each platform has its own page. New platforms slot into the grid as the company grows.</p></div>
  <div class="pgrid">{pc}</div>
</section>

{conn(.3, .5)}

<section class="field" id="motion">
  <div class="fsticky">
    <div class="panel fpanel">
      <div class="fig" id="fieldFig"></div>
      <div class="meta"><span>Our strategic approach</span><span></span><span class="fcount">[ 01 / 04 ]</span></div>
      <div class="phases">
        <div class="phase on"><b>Discover.</b><p>Innovative technologies, molecules and therapeutic opportunities.</p></div>
        <div class="phase"><b>Develop.</b><p>Proprietary technologies and products, through research and global partnerships.</p></div>
        <div class="phase"><b>Validate.</b><p>Scientific research, clinical development and clinical trials.</p></div>
        <div class="phase"><b>Commercialise.</b><p>Licensing, manufacturing, distribution and strategic partnerships.</p></div>
      </div>
      <div class="fbar"><i></i></div>
    </div>
  </div>
</section>

{conn(.5, .4)}

<section class="model off-l3 rv" aria-label="Business model">
  <div class="a"><div class="meta"><span>Business model · A</span><span>[ 05 / 07 ]</span></div><h3>Service &amp; partnership revenue</h3><ul>{''.join(f'<li>{x}</li>' for x in A)}</ul></div>
  <div class="b"><div class="meta"><span>Business model · B</span></div><h3>Proprietary IP &amp; product development</h3><ul>{''.join(f'<li>{x}</li>' for x in B)}</ul></div>
</section>

{conn(.4, .6)}

<section class="panel off-r3 rv" id="projects">
  <div class="meta"><span>Our projects</span><span></span><span>[ 06 / 07 ]</span></div>
  <div class="now"><div><h2>What we're<br><span class="soft">working on now.</span></h2><p class="lead" style="margin-top:20px">The areas our teams are actively researching and developing today.</p></div><div class="nrows">{nr}</div></div>
</section>

{conn(.6, .5)}

{contact('Contact us', '[ 07 / 07 ]', 'Selective<br><span class="soft">by design.</span>', 'Partnerships, clinical development in India, RadIQ, investment or careers: tell us which, and the right person replies.')}

</main>
""" + footer()

def page_platform(k):
    d = P[k]
    flip = k in ('rad', 'clin')
    trials = ''
    if k == 'clin':
        tr = ''.join(f'<div class="trow"><span class="num" style="padding-top:3px">{i + 1:02d}</span><span>{t}</span></div>' for i, t in enumerate(d['trials']))
        trials = f"""{conn(.4, .6)}
<section class="panel off-r2 rv"><div class="meta"><span>Therapy areas</span><span></span><span>Clinical trials we support</span></div>
<div class="two"><h2 class="h2s" style="margin:0">Built around<br><span class="soft">advanced therapies.</span></h2><div>{tr}</div></div></section>"""
    chain = ''
    if d.get('chain'):
        chain = '<div class="chain">' + ''.join(f'<div>{c}</div>' for c in d['chain']) + '</div>'
    rel = ''.join(f'<a class="card" href="{u(P[r]["slug"])}"><div class="num">{P[r]["n"]}</div><h3>{P[r]["name"]}</h3><p>{P[r]["focus"]}</p><span class="go" style="margin-top:6px">Explore →</span></a>' for r in d['rel'])
    idx = ORDER.index(k)
    prv = ORDER[idx - 1] if idx > 0 else None
    nxt = ORDER[idx + 1] if idx < len(ORDER) - 1 else None
    pn = (f'<a href="{u(P[prv]["slug"])}">← {P[prv]["n"]} · {P[prv]["short"]}</a>' if prv else f'<a href="{u("platforms/")}">← All platforms</a>') + \
         (f'<a href="{u(P[nxt]["slug"])}">{P[nxt]["n"]} · {P[nxt]["short"]} →</a>' if nxt else f'<a href="{u("platforms/")}">All platforms →</a>')
    label = 'Services' if k == 'clin' else 'Areas of interest'
    sub = '' if k == 'clin' else '<p class="lead">Each area is in active research and development. None is presented here as a finished product.</p>'
    extra = '<p class="lead" style="margin-top:18px;font-size:14px;max-width:none">Also: research collaborations with hospitals, universities and scientific institutions. We work with qualified CROs, hospitals, investigators and research institutions to run each programme.</p>' if k == 'clin' else ''
    crumbs = [('Platforms', 'platforms/'), (d['plain'], d['slug'])] if k != 'clin' else [(d['plain'], d['slug'])]
    cr = crumb(('Platforms', 'platforms/'), (d['plain'], '')) if k != 'clin' else crumb((d['plain'], ''))
    return head(f"{d['plain']} · Global CanCare Innovations", d['desc'], d['slug'], crumbs=crumbs) + nav('clinical-research/' if k == 'clin' else 'platforms/') + f"""
<main class="page" id="main">
{cr}
<header class="panel phero">
  <div class="fig" id="platFig" data-kind="{k}"></div>
  <div class="meta"><span>Innovation platform {d['n']}</span><span>{d['name']}</span><span>[ {d['n']} / 05 ]</span></div>
  <div class="pin{' flip' if flip else ''}">
    <div><h1>{d['h1']}</h1><div class="tagl">{d['tag']}</div><p class="lead">{d['focus']}</p><div class="stat">{d['status']}</div></div>
    <div class="vis"><div class="vbox" role="img" aria-label="{d['label']}"><img class="fb" src="{u(f'assets/img/p-{k}.jpg')}" alt="" width="1200" height="800"></div></div>
  </div>
</header>

{conn(.5, .4)}

<section class="panel off-l3 rv"><div class="meta"><span>{label}</span><span></span><span>{d['short']}</span></div>
<div class="head2"><h2 class="h2s" style="margin:0">{d['ah']}</h2>{sub}</div>
<div class="grid3">{''.join(card(i, t, x) for i, (t, x) in enumerate(d['areas']))}</div>{extra}</section>
{trials}
{conn(.4 if k != 'clin' else .6, .6)}

<section class="panel off-r3 rv"><div class="meta"><span>Our objective</span><span></span><span>{d['short']}</span></div>
<p class="obj">{d['obj']}</p>{chain}</section>

{conn(.6, .4)}

<section class="panel off-l3 rv"><div class="meta"><span>Connected platforms</span></div>
<div class="rel"><h2 class="h2s" style="margin:0;font-size:clamp(32px,3.2vw,44px)">Part of<br><span class="soft">one company.</span></h2>{rel}</div></section>

{conn(.4, .5)}

{contact('Work with us', d['short'], d['cta'], d['who'] + ' Tell us what you are working on.')}
<div class="pn">{pn}</div>
</main>
""" + footer()

def page_radiq():
    caps = [('Enhancement &amp; noise reduction', 'Cleaner images from faster or lower-dose scans.'), ('CT &amp; MRI reconstruction', 'Advanced, AI-based reconstruction of raw scan data.'), ('AI-assisted analysis', 'Help for radiologists in reading complex studies.'), ('Detection &amp; quantification', 'Automated finding, measuring and tracking of imaging findings.'), ('Workflow optimisation', 'Smarter worklists and fewer bottlenecks in busy departments.'), ('Reporting &amp; decision support', 'AI-assisted reporting and clinical decision-support tools.')]
    steps = ''.join(f'<div><img src="{u(f"assets/img/mri-step{i + 1}.jpg")}" alt="{a}" width="320" height="320" loading="lazy"><span{" style=color:var(--teal-d)" if i == 3 else ""}>{n}</span></div>' for i, (n, a) in enumerate([('Raw', 'Illustrative MRI slice, very noisy'), ('Pass 1', 'The same slice, less noisy'), ('Pass 2', 'The same slice, nearly clear'), ('Enhanced', 'The same slice, clear')]))
    who = ''.join(f'<div>{x}</div>' for x in ['Hospitals', 'Diagnostic centres', 'Radiology networks', 'Medical equipment companies'])
    mods = ''.join(f'<div><small>Modality</small><b>{m}</b></div>' for m in ['CT', 'MRI', 'X-ray', 'Mammography'])
    sw = {"@type": "SoftwareApplication", "name": "RadIQ", "applicationCategory": "HealthApplication", "description": "AI-powered medical imaging software under development: image enhancement and noise reduction, CT and MRI reconstruction, AI-assisted analysis, detection and quantification, workflow and reporting support.", "publisher": {"@id": SITE + "#org"}}
    return head('RadIQ · Intelligent Medical Imaging · Global CanCare Innovations',
                'RadIQ is a proprietary AI medical imaging platform under development by Global CanCare Innovations: enhancement, reconstruction and AI-assisted analysis for CT, MRI, X-ray and mammography.',
                'radiq/', crumbs=[('Platforms', 'platforms/'), ('RadIQ', 'radiq/')], extra_ld=sw) + nav('radiq/') + f"""
<main class="page" id="main">
{crumb(('Platforms', 'platforms/'), ('RadIQ', ''))}
<header class="panel phero">
  <div class="meta"><span>Innovation platform 04</span><span>A proprietary technology platform of {CO['short']}</span><span>[ 04 / 05 ]</span></div>
  <div class="pin">
    <div><h1 style="font-size:clamp(72px,9vw,124px);line-height:.95;letter-spacing:-.055em">Rad<span style="color:var(--teal-d)">IQ</span></h1><div class="tagl">Intelligent Medical Imaging</div>
    <p class="lead">AI-powered imaging. Smarter diagnostics. Proprietary algorithms that enhance, reconstruct and help read CT, MRI, X-ray and mammography images.</p><div class="stat">{UD}</div></div>
    <div class="vis"><div class="viewer" id="viewer" style="--x:50%">
      <img class="clear" src="{u('assets/img/mri-clear.jpg')}" alt="" width="800" height="800" fetchpriority="high">
      <img class="noisy" src="{u('assets/img/mri-noisy.jpg')}" alt="" width="800" height="800" fetchpriority="high">
      <span class="split"></span><span class="knob" aria-hidden="true">⇆</span>
      <span class="ov" style="left:14px;top:12px">MR · AX T1<br>SL 14 / 28</span><span class="ov" style="right:14px;top:12px;text-align:right">RadIQ<br>ENHANCE ON</span>
      <span class="lab" style="left:14px;color:#9cb8c1">Fast, low-signal scan</span><span class="lab" style="right:14px;color:#9ff0ff">RadIQ enhanced</span>
      <input type="range" min="0" max="100" value="50" aria-label="Compare the noisy scan with the enhanced scan">
    </div></div>
  </div>
  <span class="note">Illustrative image, not patient data. Drag to compare.</span>
</header>

{conn(.5, .6)}

<section class="panel off-r2 rv"><div class="meta"><span>From noise to clarity</span><span></span><span>RadIQ</span></div>
<div class="two c37" style="align-items:center"><div><h2 class="h2s" style="margin:0">Getting<br><span class="soft">clearer.</span></h2><p class="lead" style="margin-top:18px">Faster or lower-dose scans are noisier. RadIQ is being built to recover the detail, so clinicians see more from every scan.</p></div>
<div class="strip">{steps}</div></div></section>

{conn(.6, .4)}

<section class="panel off-l2 rv"><div class="meta"><span>Capabilities in development</span><span></span><span>RadIQ</span></div>
<h2 class="h2s">What RadIQ<br><span class="soft">is being built to do.</span></h2>
<div class="grid3">{''.join(card(i, t, x) for i, (t, x) in enumerate(caps))}</div></section>

{conn(.4, .6)}

<section class="panel off-r2 rv"><div class="meta"><span>Who it's for · how it's licensed</span><span></span><span>RadIQ</span></div>
<div class="two"><div><h2 class="h2s" style="margin:0">Licensed to<br><span class="soft">imaging teams.</span></h2><p class="lead" style="margin-top:18px">Software licences for imaging teams and equipment makers, in India first and then internationally.</p></div><div class="rows">{who}</div></div>
<div class="mods">{mods}</div></section>

{conn(.6, .4)}

<section class="panel off-l3 rv"><div class="meta"><span>Where RadIQ is today</span><span></span><span>RadIQ</span></div>
<div class="two"><h2 class="h2s" style="margin:0">Under<br><span class="soft">development.</span></h2><p class="lead" style="max-width:none">RadIQ is under development. Each module will be released once it has the regulatory clearance required where it is used. We are speaking with hospitals and imaging partners interested in validation studies and pilot sites.</p></div></section>

{conn(.4, .5)}

{contact('Work with RadIQ', 'RadIQ', 'Become a<br><span class="soft">validation partner.</span>', 'Hospitals, diagnostic centres and equipment companies interested in validation studies or pilot sites.', 'Request a briefing')}
<div class="pn"><a href="{u(P['imm']['slug'])}">← 03 · Immunotherapy</a><a href="{u(P['clin']['slug'])}">05 · Clinical R&amp;D →</a></div>
</main>
""" + footer()

def page_platforms():
    cards = ''
    for k in ORDER:
        d = P[k]
        art = f'<img src="{u(f"assets/img/p-{k}.jpg")}" alt="" width="1200" height="800" loading="lazy">'
        st = OF if k == 'clin' else RD
        cards += f'<a class="card" href="{u(d["slug"])}"><div class="shot">{art}</div><div class="num">{d["n"]}</div><h3>{d["name"]}</h3><p>{d["focus"]}</p><div class="foot">{st}<span class="go">Explore →</span></div></a>'
    steps = ['Discover', 'Develop', 'Validate', 'Commercialise', 'Patients']
    return head('Innovation Platforms · Global CanCare Innovations',
                'The five innovation platforms of Global CanCare Innovations: cell and gene therapy, radiopharmaceuticals, immunotherapy and therapeutics, RadIQ AI imaging, and clinical research and development in India.',
                'platforms/', crumbs=[('Platforms', 'platforms/')]) + nav('platforms/') + f"""
<main class="page" id="main">
{crumb(('Platforms', ''))}
<header class="panel phero" style="min-height:0">
  <div class="meta"><span>Our Innovation Platforms</span><span></span><span>[ 5 ]</span></div>
  <div style="padding:110px clamp(20px,6vw,80px) 60px;position:relative;z-index:2"><h1>Innovation<br>Platforms</h1><div class="tagl">Five platforms. One company.</div>
  <p class="lead" style="margin-top:18px">Advanced therapies, radiopharmaceuticals, AI imaging and clinical development, each with its own page. Every capability is labelled for what it is today.</p></div>
</header>
{conn(.5, .5)}
<section class="panel rv"><div class="meta"><span>All platforms</span></div>
<div class="pgrid" style="margin-top:30px;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))">{cards}</div></section>
{conn(.5, .5)}
{contact('Contact us', 'Platforms', 'Looking for<br><span class="soft">a capability?</span>', 'Tell us which platform, and what you need. The right person replies.')}
</main>
""" + footer()

def page_projects():
    rows = [('cgt', 'CAR-T, NK-cell and TIL approaches, designed for affordability.'), ('rad', 'Radioligands, targeted alpha and beta therapies, theranostics.'), ('imm', 'Antibodies, biologics and combination approaches.'), ('radiq', 'AI enhancement and reconstruction for medical imaging.')]
    nr = ''.join(f'<a class="nrow" href="{u(P[k]["slug"])}"><span class="num">{i + 1:02d}</span><span class="t">{P[k]["name"]}</span><span class="d">{x}</span><span class="dot" aria-hidden="true"></span></a>' for i, (k, x) in enumerate(rows))
    return head('Our Projects · Global CanCare Innovations',
                'The areas Global CanCare Innovations is actively researching and developing: cell and gene therapy, radiopharmaceuticals, immunotherapy and the RadIQ imaging platform.',
                'projects/', crumbs=[('Projects', 'projects/')]) + nav('projects/') + f"""
<main class="page" id="main">
{crumb(('Projects', ''))}
<section class="panel" style="padding-top:clamp(28px,4vw,48px)"><div class="meta"><span>Our projects</span><span></span><span>[ 4 ]</span></div>
<div class="now"><div><h1 style="font-size:clamp(44px,5.2vw,76px);line-height:1.02">What we're<br><span class="soft">working on now.</span></h1><p class="lead" style="margin-top:20px">The areas our teams are actively researching and developing today. Project pages will follow as each programme matures.</p></div><div class="nrows">{nr}</div></div></section>
{conn(.5, .5)}
<section class="panel off-r3 rv"><div class="meta"><span>Also offered today</span></div>
<div class="two"><h2 class="h2s" style="margin:0">Clinical development<br><span class="soft">in India.</span></h2><div><p class="lead" style="max-width:none">Alongside our own research, we support global innovators running clinical programmes in India: feasibility, sites, investigators, coordination and regulatory support.</p><p style="margin-top:20px"><a class="pill dark" href="{u('clinical-research/')}">{ic("arrow")}Clinical Research &amp; Development</a></p></div></div></section>
{conn(.6, .5)}
{contact('Contact us', 'Projects', 'Interested in<br><span class="soft">a programme?</span>', 'Research collaborations, co-development, licensing or investment: tell us which programme, and the right person replies.')}
</main>
""" + footer()

def page_about():
    pr = [('Honest about stage', 'Every capability we describe is labelled for what it is today: in research, or offered as a service.'), ('Access first', 'An advanced treatment only helps if patients can reach it. Affordability is part of the design.'), ('Built with partners', 'We work with research institutions, technology developers, hospitals and manufacturers.'), ('Evidence before launch', 'Discoveries are tested through research and clinical development before they are brought to market.')]
    steps = [('Discover.', 'We look for innovative technologies, molecules and therapeutic opportunities, in India and abroad.'), ('Develop.', 'We build proprietary technologies and products through our own research and global partnerships.'), ('Validate.', 'We test them through scientific research, clinical development and clinical trials.'), ('Commercialise.', 'We bring them to patients through licensing, manufacturing, distribution and strategic partnerships.')]
    st = ''.join(f'<div class="arow"><span style="font-weight:300;font-size:clamp(26px,2.6vw,34px);letter-spacing:-.04em">{a}</span><span class="lead" style="max-width:none">{x}</span></div>' for a, x in steps)
    facts = [('Legal name', CO['legal']), ('Corporate Identity Number (CIN)', CO['cin']), ('Registered office', ADDRESS), ('Email', f'<a href="mailto:{CO["email"]}">{CO["email"]}</a>'), ('Phone', f'<a href="tel:{CO["tel"]}">{CO["tel_txt"]}</a>'), ('Alternate phone', f'<a href="tel:{CO["tel2"]}">{CO["tel2_txt"]}</a>')]
    ff = ''.join(f'<div><span>{a}</span><span>{x}</span></div>' for a, x in facts)
    return head('About us · Global CanCare Innovations',
                'About Global CanCare Innovations Pvt Ltd: vision, mission, principles and approach of an integrated life sciences, healthcare technology and clinical development company based in Bhopal, India.',
                'about/', crumbs=[('About us', 'about/')]) + nav('about/') + f"""
<main class="page" id="main">
{crumb(('About us', ''))}
<header class="panel phero">
  <div class="meta"><span>About us</span><span>{CO['short']}</span><span>[ 01 / 05 ]</span></div>
  <div class="pin flip">
    <div><h1 style="font-size:clamp(56px,7vw,96px)">About us</h1><div class="tagl">Building an integrated life sciences company.</div>
    <p class="lead">Global CanCare Innovations works across advanced therapies, radiopharmaceuticals, AI-powered imaging and clinical development, with one aim: to make the next generation of cancer care more accessible and affordable.</p></div>
    <div class="vis"><svg viewBox="0 0 500 500" aria-hidden="true" style="width:min(100%,480px)"><defs><radialGradient id="ag"><stop offset="0" stop-color="#1fae9c" stop-opacity=".22"/><stop offset="1" stop-color="#1fae9c" stop-opacity="0"/></radialGradient></defs><circle cx="250" cy="250" r="246" fill="none" stroke="rgba(13,43,42,.1)"/><circle cx="250" cy="250" r="190" fill="none" stroke="rgba(13,43,42,.14)" stroke-dasharray="2 7"/><path d="M250 0V500M0 250H500" stroke="rgba(13,43,42,.07)"/><circle cx="250" cy="250" r="170" fill="url(#ag)"/><image href="{u('assets/brand/gcci-ribbon.svg')}" x="135" y="125" width="230" height="230"/></svg></div>
  </div>
</header>
{conn(.5, .4)}
<section class="panel off-l3 rv"><div class="meta"><span>Vision &amp; mission</span><span></span><span>[ 02 / 05 ]</span></div>
<div class="two"><div><div class="num" style="margin-bottom:14px">Vision</div><p class="obj" style="margin:0;font-size:clamp(22px,2vw,26px);line-height:1.3">{VISION}</p></div>
<div><div class="num" style="margin-bottom:14px">Mission</div><p class="obj" style="margin:0;font-size:clamp(22px,2vw,26px);line-height:1.3">To discover, develop, validate and commercialise new therapies and medical technologies, <span class="soft">working with partners around the world.</span></p></div></div></section>
{conn(.4, .6)}
<section class="panel off-r2 rv"><div class="meta"><span>What guides us</span><span></span><span>[ 03 / 05 ]</span></div>
<h2 class="h2s">Four<br><span class="soft">principles.</span></h2><div class="grid4">{''.join(card(i, t, x) for i, (t, x) in enumerate(pr))}</div></section>
{conn(.6, .4)}
<section class="panel off-l3 rv"><div class="meta"><span>Our approach</span><span></span><span>[ 04 / 05 ]</span></div>
<div class="two c64"><h2 class="h2s" style="margin:0">From idea<br><span class="soft">to patient.</span></h2><div>{st}</div></div></section>
{conn(.4, .5)}
<section class="panel rv" id="contact"><div class="meta"><span>Company information</span><span></span><span>[ 05 / 05 ]</span></div>
<div class="two c46"><div><h2 class="h2s" style="margin:0">Who we<br><span class="soft">are, on paper.</span></h2><p class="lead" style="margin:18px 0 24px">Registered under the Companies Act, 2013.</p><a class="pill dark" href="mailto:{CO['email']}">{ic("mail")}{CO['email']}</a></div>
<div class="facts" style="border-bottom:1px solid var(--line)">{ff}</div></div></section>
</main>
""" + footer()

# ---------- legal (drafts) ----------
LEGAL = {
 'privacy/': ('Privacy notice', 'How Global CanCare Innovations handles personal data on this website.', [
  ('Who we are', f'This website is run by {CO["legal"]} (CIN {CO["cin"]}), {ADDRESS}. In this notice, "we" means that company.'),
  ('What we collect', 'This website has no forms, no accounts and no tracking cookies. We collect personal data only when you choose to contact us, for example by email or phone. Then we receive what you send: usually your name, email address, organisation and your message.'),
  ('Why we use it', 'We use your details only to reply to you and to follow up on what you asked about, such as a partnership, a clinical study or a RadIQ briefing. We do not sell your data or use it for advertising.'),
  ('How long we keep it', 'We keep correspondence for as long as it is needed for the conversation and any relationship that follows, and then delete it unless the law requires us to keep it longer.'),
  ('Website hosting', 'The site is hosted on GitHub Pages. Like most hosts, it may record technical data such as IP addresses in its server logs to keep the service secure. Our fonts and code are served from our own site, so loading a page does not send your data to other companies.'),
  ('Your rights', 'You can ask us to tell you what personal data we hold about you, to correct it, or to delete it, and you can withdraw your consent at any time. Write to us at the address below and we will reply within a reasonable time.'),
  ('Grievances and contact', f'For any question or complaint about your personal data, write to {CO["email"]} or to our registered office above. If you are not satisfied with our answer, you may contact the Data Protection Board of India.'),
  ('Changes', 'If we start collecting more data, for example through a contact form or privacy-friendly analytics, we will update this notice before we do.'),
 ]),
 'terms/': ('Terms of use', 'Terms that apply when you use the Global CanCare Innovations website.', [
  ('About this website', f'This website is provided by {CO["legal"]} to describe our work. It is for general information only and is not an offer to sell any product or service.'),
  ('Not medical advice', 'Nothing on this website is medical advice. Our therapies and technologies are in research and development and are not available for patient use. Please read our medical disclaimer.'),
  ('Accuracy', 'We work to keep the content accurate and up to date, but we do not guarantee that it is complete or current, and we may change it at any time.'),
  ('Intellectual property', 'The content, design, logos and the names Global CanCare Innovations and RadIQ belong to us or our licensors. You may share links to the website, but you may not copy or reuse its content for commercial purposes without our written permission.'),
  ('Links to other sites', 'Where we link to other websites, we are not responsible for their content or their privacy practices.'),
  ('Liability', 'To the extent the law allows, we are not liable for any loss arising from the use of this website or reliance on its content.'),
  ('Governing law', 'These terms are governed by the laws of India. Any dispute is subject to the jurisdiction of the courts at Bhopal, Madhya Pradesh.'),
 ]),
 'medical-disclaimer/': ('Medical disclaimer', 'Important information about the status of the therapies and technologies described on this website.', [
  ('Research, not treatment', 'The cell and gene therapies, radiopharmaceuticals, immunotherapies and RadIQ imaging software described on this website are in research and development. None of them is approved by a regulator or available for use in patients.'),
  ('Not medical advice', 'Content on this website, including blog articles, is general information. It is not medical advice and does not replace advice from a qualified doctor. Do not use it to make decisions about diagnosis or treatment.'),
  ('Clinical studies', 'We do not recruit patients through this website. Our clinical research and development services are for companies and institutions planning clinical programmes.'),
  ('If you are a patient', 'If you have questions about cancer care, please speak to your doctor or treating hospital.'),
 ]),
 'accessibility/': ('Accessibility', 'How we make this website usable for everyone, and how to tell us when it is not.', [
  ('Our aim', 'We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2 at level AA.'),
  ('What we have done', 'Text and controls are sized and coloured to be readable; every page works with a keyboard and shows where the focus is; there is a "skip to content" link; images have text descriptions; and motion is reduced when your device asks for less motion. The animated 3D on the home page is decorative and has a pause button.'),
  ('Known limits', 'The 3D scenes and the RadIQ comparison image are visual. Their meaning is also given in text next to them.'),
  ('Tell us', f'If something on this website is hard to use, write to {CO["email"]} and tell us the page and the problem. We will reply and fix what we can.'),
 ]),
}

def page_legal(path):
    title, desc, parts = LEGAL[path]
    body = ''.join(f'<h2>{h}</h2><p>{t}</p>' for h, t in parts)
    draft = '' if LEGAL_REVIEWED else '<p style="margin-top:18px"><span class="draft">Draft for legal review, not yet final</span></p>'
    return head(f'{title} · Global CanCare Innovations', desc, path, crumbs=[(title, path)]) + nav() + f"""
<main class="page" id="main">
{crumb((title, ''))}
<section class="panel" style="padding:clamp(28px,4vw,56px) clamp(20px,6vw,80px)"><div class="meta" style="margin:0 calc(-1*clamp(0px,3vw,40px))"><span>{title}</span><span></span><span>Last updated 14 December 2026</span></div>
<h1 style="font-size:clamp(44px,5vw,72px);line-height:1.02;margin-top:48px">{title}</h1>{draft}
<div class="prose" style="margin-top:24px">{body}</div></section>
{conn(.5, .5)}
{contact('Contact us', title, 'Questions?<br><span class="soft">Write to us.</span>', 'We reply to every message about privacy, accessibility or these terms.', 'Email us')}
</main>
""" + footer()

# ---------- blog (built, hidden) ----------
POSTS = [('cgt', 'Cell &amp; Gene Therapy', 'What CAR-T cell therapy is, in plain words', '5 min'), ('radiq', 'RadIQ', 'Why faster, low-dose scans need smarter software', '4 min'), ('clin', 'Clinical R&amp;D', 'Running a clinical trial in India: a first guide for global innovators', '8 min'), ('rad', 'Radiopharmaceuticals', 'Alpha and beta: two ways to deliver targeted radiation', '5 min'), ('imm', 'Immunotherapy', 'Antibodies, biologics and why affordability matters', '6 min')]

def thumb(k):
    return f'<div class="shot"><img src="{u(f"assets/img/p-{k}.jpg")}" alt="" width="1200" height="800" loading="lazy"></div>'

def page_blog():
    cards = ''.join(f'<a class="card" href="{u("blog/theranostics-explained/")}">{thumb(k)}<div class="num" style="margin-top:6px">{c}</div><b style="font-weight:400;font-size:21px;letter-spacing:-.02em;line-height:1.25">{t}</b><span style="font-size:13px;color:var(--mute);margin-top:auto">Date · {m} read</span></a>' for k, c, t, m in POSTS)
    return head('Blog · Global CanCare Innovations', 'Plain-language notes on advanced therapies, imaging AI and clinical development.', 'blog/', noindex=True) + nav() + f"""
<main class="page" id="main">
{crumb(('Blog', ''))}
<header class="panel phero" style="min-height:0"><div class="meta"><span>Blog</span><span>Hidden until the first real post</span><span>[ Blog ]</span></div>
<div style="padding:110px clamp(20px,6vw,80px) 56px;position:relative;z-index:2"><h1 style="font-size:clamp(72px,9vw,120px);line-height:.95">Blog</h1><div class="tagl">Plain-language notes on advanced therapies, imaging AI and clinical development.</div></div></header>
{conn(.5, .5)}
<section class="panel rv"><div class="meta"><span>Latest</span><span></span><span>Sample topics: replace with real posts</span></div>
<div class="grid3" style="margin-top:30px">{cards}</div></section>
</main>
""" + footer()

def page_article():
    return head('Theranostics, explained · Blog · Global CanCare Innovations', 'Article template with sample text.', 'blog/theranostics-explained/', noindex=True) + nav() + f"""
<main class="page" id="main">
{crumb(('Blog', 'blog/'), ('Theranostics, explained', ''))}
<header class="panel phero"><div class="meta"><span>Radiopharmaceuticals · Explainer</span><span>Template with sample text</span><span>6 min read</span></div>
<div class="pin"><div><h1>Theranostics, explained</h1><div class="tagl">One molecule to find the cancer, and the same molecule to treat it.</div>
<p class="lead" style="font-size:13px;line-height:1.7">By the Global CanCare Innovations team<br>Medically reviewed by name, qualification<br>Published date · Last reviewed date</p></div>
<div class="vis"><div class="shot" style="width:100%"><img src="{u('assets/img/p-rad.jpg')}" alt="" width="1200" height="800"></div></div></div></header>
{conn(.5, .4)}
<section class="panel off-l2"><div class="meta"><span>Article</span></div>
<article class="prose" style="margin:30px auto 0">
<div style="background:#e9f6f3;border-radius:16px;padding:22px 26px;font-size:16px"><b style="font-weight:500">Key takeaways</b><ul style="margin:10px 0 0;padding-left:18px"><li>Theranostics pairs a diagnostic and a therapeutic version of the same targeting molecule.</li><li>The diagnostic scan shows whether the target is present before treatment starts.</li><li>It is one of the most active areas in radiopharmaceutical research.</li></ul></div>
<h2>What theranostics means</h2><p>The word joins therapy and diagnostics. A targeting molecule is attached first to an isotope that can be seen on a scan, and then to one that delivers radiation to the same cells.</p>
<h2>How it works</h2><p>Body text continues here, with figures, captions, alt text and sources cited inline.</p>
<h2>References</h2><p>1. Author, title, journal, year, link.</p>
<p><b>This article is general information, not medical advice.</b> It does not describe any product of Global CanCare Innovations as approved or available.</p>
</article></section>
</main>
""" + footer()

def page_404():
    return head('Page not found · Global CanCare Innovations', 'This page does not exist.', '404.html', noindex=True) + nav() + f"""
<main class="page" id="main">
<section class="panel phero" style="min-height:0"><div class="meta"><span>404</span><span></span><span>Not found</span></div>
<div style="padding:120px clamp(20px,6vw,80px) 80px;position:relative;z-index:2"><h1 style="font-size:clamp(64px,9vw,120px);line-height:.95">Off target.</h1><div class="tagl">This page does not exist, or has moved.</div>
<p style="margin-top:28px;display:flex;gap:10px;flex-wrap:wrap"><a class="pill dark" href="{u('')}">{ic("arrow")}Back to home</a><a class="pill glass" href="{u('platforms/')}">{ic("arrow")}Our platforms</a></p></div></section>
{conn(.5, .5)}
{contact('Contact us', '404', 'Looking for<br><span class="soft">something?</span>', 'Tell us what you were looking for and we will point you to it.', 'Email us')}
</main>
""" + footer()

# ---------------- intro artwork ----------------
def build_intro():
    from nav_logo import rib_all, rib_mid, rib_deep, run, fit
    x0 = 222.0
    g1, r1 = run("GLOBAL", x0, 104, 46, 660)
    g2, r2 = run("CANCARE", r1 + 17, 104, 46, 800)
    inn = fit("INNOVATIONS", x0, r2, 168, 34, 600)
    W = r2 + 8
    subs = ['M' + p for p in rib_all.split('M') if p.strip()]
    outline = ''.join(f'<path pathLength="1" d="{p}"/>' for p in subs)
    L = re.findall(r'<path [^>]+/>', g1 + g2); I = re.findall(r'<path [^>]+/>', inn)
    lt = ''.join(f'<g class="lt" style="animation-delay:{1.7 + i * 0.04:.2f}s">{p}</g>' for i, p in enumerate(L))
    it = ''.join(f'<g class="lt" style="animation-delay:{1.95 + i * 0.03:.2f}s">{p}</g>' for i, p in enumerate(I))
    lock = f'''<svg viewBox="4 10 {W - 4:.1f} 206"><defs><clipPath id="rcI"><path d="{rib_all}" clip-rule="evenodd"/></clipPath>
<mask id="riseI" maskUnits="userSpaceOnUse" x="0" y="0" width="215" height="230"><rect class="riser" x="0" y="0" width="215" height="230" fill="#ffffff"/></mask>
<linearGradient id="shI" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".55"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient></defs>
<g mask="url(#riseI)"><g clip-path="url(#rcI)"><rect x="0" y="0" width="215" height="230" fill="#17a391"/><path d="{rib_mid}" fill="#0f7f71" fill-rule="evenodd"/><path d="{rib_deep}" fill="#0b5f56" fill-rule="evenodd"/><rect class="sheen" x="-90" y="0" width="70" height="230" fill="url(#shI)"/></g></g>
<g class="outline" fill="none" stroke="#17a391" stroke-width="2.4" stroke-linejoin="round">{outline}</g>
<g fill="#0d2b2a">{lt}</g><g fill="#127a6e">{it}</g></svg>'''
    rings = '''<svg class="rings2" viewBox="0 0 400 400"><circle cx="200" cy="200" r="196" fill="none" stroke="rgba(13,43,42,.1)"/><g class="spin"><circle cx="200" cy="200" r="160" fill="none" stroke="rgba(13,43,42,.16)" stroke-dasharray="2 7"/></g><circle class="prog" pathLength="1" cx="200" cy="200" r="196" fill="none" stroke="#1fae9c" stroke-width="1.6" transform="rotate(-90 200 200)"/><path d="M200 0V24M200 376V400M0 200H24M376 200H400" stroke="rgba(13,43,42,.25)"/></svg>'''
    return lock, rings

INTRO_LOCKUP, INTRO_RINGS = build_intro()

# ---------------- write ----------------
PAGES = {
    '': page_home, 'about/': page_about, 'platforms/': page_platforms,
    P['cgt']['slug']: lambda: page_platform('cgt'), P['rad']['slug']: lambda: page_platform('rad'), P['imm']['slug']: lambda: page_platform('imm'),
    'radiq/': page_radiq, P['clin']['slug']: lambda: page_platform('clin'), 'projects/': page_projects,
    'blog/': page_blog, 'blog/theranostics-explained/': page_article,
    **{p: (lambda p=p: page_legal(p)) for p in LEGAL},
}

def main():
    global CUR
    if MODE != 'prod':
        if os.path.exists(OUT): shutil.rmtree(OUT)
        os.makedirs(OUT)
        for f in ['assets/css', 'assets/js', 'assets/img', 'assets/brand/gcci-logo-nav.svg', 'assets/brand/gcci-ribbon.svg', 'favicon.ico', 'favicon.svg', 'apple-touch-icon.png', 'site.webmanifest']:
            src = os.path.join(ROOT, f); dst = os.path.join(OUT, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, dst)
        css = os.path.join(OUT, 'assets/css/site.css')
        txt = open(css).read()
        open(css, 'w').write(re.sub(r'@font-face\{[^}]*\}\n?', '', txt, count=1))
    for path, fn in PAGES.items():
        CUR = path
        html = fn()
        d = os.path.join(OUT, path)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(html)
    CUR = ''
    open(os.path.join(OUT, '404.html'), 'w').write(page_404())
    if MODE == 'prod':
        pub = [p for p in PAGES if not p.startswith('blog/')]
        sm = '\n'.join(f'  <url><loc>{SITE}{p}</loc><changefreq>monthly</changefreq><priority>{"1.0" if p == "" else "0.8" if p.count("/") <= 2 and p not in LEGAL else "0.3"}</priority></url>' for p in pub)
        open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
    print('built', len(PAGES) + 1, 'pages into', OUT)

if __name__ == '__main__':
    main()
