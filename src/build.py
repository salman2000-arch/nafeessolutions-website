#!/usr/bin/env python3
"""Builds the static website from content.json into ../docs.

Every page shares one header, footer, stylesheet and contact form, so the theme
stays the same everywhere. To add a service, add an entry to content.json and
run:  python3 src/build.py
No installs needed (Python 3 standard library only).
"""
import html
import json
import shutil
from pathlib import Path

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "docs"
C = json.loads((SRC / "content.json").read_text(encoding="utf-8"))
SITE, TALENT, VALUES = C["site"], C["talent"], C["values"]
# Only services marked "enabled": true are published. Flip a flag in content.json to add one back.
SERVICES = [s for s in C["services"] if s.get("enabled", True)]
WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight"}

# Strict security policy. GitHub Pages cannot send headers, so it is set as a meta tag.
# Only this site's own files load; forms may post only to Formspree.
# Visitor log (aws/visitor-log.yaml). Empty endpoint = logging switched off.
VISIT_LOG = "" if SITE.get("maintenance") else SITE.get("visit_log_endpoint", "").strip()
_log_origin = "/".join(VISIT_LOG.split("/")[:3]) if VISIT_LOG else ""
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       f"font-src 'self'; connect-src https://formspree.io{(' ' + _log_origin) if _log_origin else ''}; "
       "form-action https://formspree.io; base-uri 'self'; object-src 'none'; upgrade-insecure-requests")
e = html.escape

ICONS = {
    "cloud": '<path d="M7 18a5 5 0 1 1 .9-9.9A6 6 0 0 1 19 9.5 4.3 4.3 0 0 1 18 18H7Z"/>',
    "shield": '<path d="M12 3 4 6v6c0 5 3.4 8.4 8 9 4.6-.6 8-4 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
    "flow": '<rect x="3" y="3" width="6" height="6" rx="1.5"/><rect x="15" y="15" width="6" height="6" rx="1.5"/><path d="M9 6h5a3 3 0 0 1 3 3v6"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
    "people": '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20a6 6 0 0 1 12 0M10 20a6 6 0 0 1 12 0"/>',
}


def icon(name):
    return ('<span class="icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS.get(name, "")}</svg></span>')


def slugify(text):
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in text).strip("-").replace("--", "-")


def logo(p):
    first, _, rest = SITE["brand"].partition(" ")
    return (f'<a class="logo" href="{p}index.html" aria-label="{e(SITE["brand"])} home">'
            f'<img src="{p}assets/img/logo-mark.svg" alt="" width="38" height="38">'
            f'<span class="logo-text"><b>{e(first)}</b><small>{e(rest)}</small></span></a>')


def header(p, current):
    def cur(key):
        return ' aria-current="page"' if key == current else ""
    items = "".join(f'<li><a href="{p}services/{s["slug"]}.html">{e(s["name"])}</a></li>' for s in SERVICES)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container nav">
    {logo(p)}
    <button class="nav-toggle" aria-label="Open menu" aria-expanded="false">&#9776;</button>
    <ul class="menu">
      <li class="has-dropdown"><button aria-expanded="false">Services &#9662;</button>
        <ul class="dropdown">{items}<li class="sep"></li><li><a href="{p}services/index.html">All services</a></li></ul>
      </li>
      <li><a href="{p}talent.html"{cur("talent")}>IT Talent</a></li>
      <li><a href="{p}about.html"{cur("about")}>About</a></li>
      <li class="cta"><a href="{p}contact.html"{cur("contact")}>Contact us</a></li>
    </ul>
  </div>
</header>"""


def footer(p):
    svc = "".join(f'<li><a href="{p}services/{s["slug"]}.html">{e(s["name"])}</a></li>' for s in SERVICES)
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        {logo(p)}
        <p>{e(SITE["tagline"])}</p>
        <p>{e(SITE["location"])}</p>
      </div>
      <div><h4>Services</h4><ul>{svc}</ul></div>
      <div><h4>Company</h4><ul>
        <li><a href="{p}talent.html">IT Talent &amp; Resources</a></li>
        <li><a href="{p}about.html">About us</a></li>
        <li><a href="{p}contact.html">Contact</a></li>
        <li><a href="{p}privacy.html">Privacy</a></li>
      </ul></div>
    </div>
    <div class="footer-bottom">
      <span>&copy; {e(SITE["year"])} {e(SITE["legal_name"])}. All rights reserved.</span>
      <span>{e(SITE["domain"])}</span>
    </div>
  </div>
</footer>
<script src="{p}assets/js/main.js"></script>"""


def page(p, title, description, current, body):
    visit_meta = f'\n<meta name="visit-log" content="{e(VISIT_LOG)}">' if VISIT_LOG else ""
    full_title = f"{title} | {SITE['brand']}" if title != SITE["brand"] else title
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">{visit_meta}
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<link rel="icon" href="{p}assets/img/favicon.svg" type="image/svg+xml">
<meta property="og:image" content="https://{SITE["domain"]}/assets/img/logo.svg">
<link rel="stylesheet" href="{p}assets/css/style.css">
</head>
<body>
{header(p, current)}
<main id="main">
{body}
</main>
{footer(p)}
</body>
</html>
"""


# Small animated banners for the home page. Pure SVG + CSS (no scripts),
# so they pass the strict security policy; motion stops for visitors who
# ask their device for reduced motion.
def banner(kind):
    if kind == "network":
        pts = [(30, 62), (140, 26), (255, 58), (370, 22), (490, 54), (610, 30)]
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        nodes = "".join(f'<circle class="node d{i}" cx="{x}" cy="{y}" r="6"/>' for i, (x, y) in enumerate(pts, 1))
        body = f'<path class="ln" d="{d}"/><path class="flow" d="{d}"/>{nodes}'
    elif kind == "practices":
        xs = [50, 230, 410, 590]
        hubs = "".join(f'<circle class="ring d{i*2}" cx="{x}" cy="45" r="14"/><circle class="hub" cx="{x}" cy="45" r="14"/>'
                       f'<circle class="core" cx="{x}" cy="45" r="5"/>' for i, x in enumerate(xs, 1))
        body = f'<path class="ln" d="M50 45 H590"/>{hubs}<circle class="travel" cx="50" cy="45" r="5"/>'
    elif kind == "timeline":
        xs = [60, 233, 406, 580]
        stones = "".join(f'<circle class="node d{i*2}" cx="{x}" cy="45" r="9"/>' for i, x in enumerate(xs, 1))
        body = f'<path class="ln" d="M60 45 H580"/><path class="draw" d="M60 45 H580"/>{stones}'
    elif kind == "growth":
        hs = [22, 30, 27, 38, 44, 41, 55, 64]
        bars = "".join(f'<rect class="bar d{i}" x="{40 + (i-1)*72}" y="{80-h}" width="34" height="{h}" rx="4"/>' for i, h in enumerate(hs, 1))
        line = "M57 " + " L".join(f"{57 + (i)*72} {70 - h}" for i, h in enumerate(hs))
        body = f'{bars}<path class="flow" d="{line}"/>'
    elif kind == "wave":
        xs = [70, 170, 270, 370, 470, 570]
        dots = "".join(f'<circle class="node d{i}" cx="{x}" cy="45" r="7"/>' for i, x in enumerate(xs, 1))
        w = "M20 45 C 45 15, 95 15, 120 45 S 195 75, 220 45 S 295 15, 320 45 S 395 75, 420 45 S 495 15, 520 45 S 595 75, 620 45"
        body = f'<path class="ln" d="{w}"/><path class="flow" d="{w}"/>{dots}'
    else:  # send
        body = ('<path class="ln dash" d="M40 60 H600"/>'
                '<g class="plane"><path d="M30 60 L58 48 L46 60 L58 72 Z" class="plane-shape"/></g>'
                '<circle class="node d6" cx="600" cy="60" r="7"/>')
    dark = " banner-dark" if kind == "network" else ""
    return f'<div class="banner{dark}" aria-hidden="true"><svg viewBox="0 0 640 90" focusable="false">{body}</svg></div>'


def contact_form(topic, heading="Tell us about your project", blurb=None, art=""):
    """The one shared inquiry form. `topic` pre-selects the area of interest."""
    blurb = blurb or "Share a few details and we will get back to you within one business day with next steps."
    names = [s["name"] for s in SERVICES] + [TALENT["name"], "General inquiry"]
    opts = "".join(f'<option{" selected" if n == topic else ""}>{e(n)}</option>' for n in names)
    return f"""<section class="section soft" id="contact">
  <div class="container contact-wrap">
    <div>
      <span class="eyebrow">Get in touch</span>
      <h2>{e(heading)}</h2>
      {art}
      <p class="lead">{e(blurb)}</p>
      <ul class="checklist">
        <li>A free 30-minute discovery call</li>
        <li>A clear proposal with scope, timeline and cost</li>
        <li>Senior consultants on every engagement</li>
      </ul>
    </div>
    <form class="form js-contact" action="{e(SITE["form_endpoint"])}" method="POST">
      <input type="hidden" name="_subject" value="Website inquiry: {e(topic)}">
      <input type="hidden" name="page_section" value="{e(topic)}">
      <div class="hp" aria-hidden="true"><input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></div>
      <div class="row">
        <div class="field"><label for="f-name">Full name</label><input id="f-name" name="name" required autocomplete="name"></div>
        <div class="field"><label for="f-email">Work email</label><input id="f-email" type="email" name="email" required autocomplete="email"></div>
      </div>
      <div class="row">
        <div class="field"><label for="f-company">Company</label><input id="f-company" name="company" autocomplete="organization"></div>
        <div class="field"><label for="f-phone">Phone (optional)</label><input id="f-phone" type="tel" name="phone" autocomplete="tel"></div>
      </div>
      <div class="field"><label for="f-topic">I'm interested in</label><select id="f-topic" name="interest">{opts}</select></div>
      <div class="field"><label for="f-msg">How can we help?</label><textarea id="f-msg" name="message" required></textarea></div>
      <button class="btn btn-primary" type="submit">Send inquiry</button>
      <p class="note">We use your details only to reply to this inquiry.</p>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>
  </div>
</section>"""


HOW_WE_WORK = """<div class="steps">
  <div class="step"><h3>Discover</h3><p>A short call and assessment to understand your goals, systems and constraints.</p></div>
  <div class="step"><h3>Plan</h3><p>A fixed-scope proposal with clear deliverables, timeline and cost. No surprises.</p></div>
  <div class="step"><h3>Deliver</h3><p>Senior consultants build in short iterations, with weekly progress you can see.</p></div>
  <div class="step"><h3>Support</h3><p>Hand-over, training and optional ongoing support so the results last.</p></div>
</div>"""


def service_cards(p):
    cards = ""
    for s in SERVICES + [TALENT]:
        href = f'{p}talent.html' if s is TALENT else f'{p}services/{s["slug"]}.html'
        cards += (f'<a class="card card-link" href="{href}">{icon(s["icon"])}'
                  f'<h3>{e(s["name"])}</h3><p>{e(s["short"])}</p><span class="more">Explore &rarr;</span></a>')
    return f'<div class="grid">{cards}</div>'


def nafees_section(soft=True, art=""):
    tiles = "".join(f'<div class="value"><span class="value-letter">{e(v["letter"])}</span>'
                    f'<div><h3>{e(v["name"])}</h3><p>{e(v["text"])}</p></div></div>' for v in VALUES["items"])
    word = "".join(e(v["letter"]) for v in VALUES["items"])
    return f"""<section class="section{' soft' if soft else ''}"><div class="container">
  <div class="center"><span class="eyebrow">Our promise</span><h2>{e(VALUES["title"])}</h2>{art}
  <p class="lead">{e(VALUES["lead"])}</p><p class="value-word" aria-hidden="true">{word}</p></div>
  <div class="values mt">{tiles}</div>
</div></section>"""


def cta_band(p, text="Not sure where to start?", sub="Book a free discovery call and get a practical plan within a week."):
    return f"""<section class="section"><div class="container"><div class="cta-band">
  <div><h2>{e(text)}</h2><p>{e(sub)}</p></div>
  <a class="btn" href="{p}contact.html">Book a discovery call</a>
</div></div></section>"""


def build_home():
    p = ""
    body = f"""<section class="hero">
  <div class="container">
    <span class="eyebrow">IT consulting &amp; talent</span>
    <h1>Cloud, data, security and AI solutions that deliver real business results.</h1>
    {banner("network")}
    <p class="lead">{e(SITE["brand"])} helps growing companies modernize their technology, protect their data and launch AI with confidence, with experienced consultants and flexible IT talent when you need it.</p>
    <div class="actions">
      <a class="btn btn-primary" href="contact.html">Talk to an expert</a>
      <a class="btn btn-ghost" href="services/index.html">Explore services</a>
    </div>
    <div class="stats">
      <div class="stat"><strong>20+ years</strong><span>of enterprise IT delivery</span></div>
      <div class="stat"><strong>{len(SERVICES)} practices</strong><span>from cloud to AI</span></div>
      <div class="stat"><strong>North America</strong><span>remote, hybrid or on-site</span></div>
    </div>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="center"><span class="eyebrow">What we do</span><h2>Services built for repeatable results</h2>
    {banner("practices")}
    <p class="lead">Focused practices with proven playbooks, so every project starts fast and finishes on plan.</p></div>
    <div class="mt">{service_cards(p)}</div>
  </div>
</section>
<section class="section soft">
  <div class="container">
    <div class="center"><span class="eyebrow">How we work</span><h2>A simple, transparent process</h2>{banner("timeline")}</div>
    <div class="mt">{HOW_WE_WORK}</div>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="center"><span class="eyebrow">Why {e(SITE["brand"])}</span><h2>Enterprise-grade results, delivered by the experts you meet</h2>{banner("growth")}</div>
    <div class="grid mt">
      <div class="card"><h3>Hands-on senior consultants</h3><p>The people who scope your project are the people who deliver it.</p></div>
      <div class="card"><h3>Security built in</h3><p>Every design follows security and compliance best practice from day one.</p></div>
      <div class="card"><h3>Vendor neutral</h3><p>We recommend what fits your needs and budget across AWS, Azure, Google Cloud and leading SaaS platforms.</p></div>
      <div class="card"><h3>Flexible engagement</h3><p>Fixed-price projects, monthly retainers or individual specialists added to your team.</p></div>
    </div>
  </div>
</section>
{nafees_section(art=banner("wave"))}
{contact_form("General inquiry", art=banner("send"))}"""
    return page(p, SITE["brand"], f'{SITE["brand"]}: IT consulting in ' + ', '.join(x['name'].lower() for x in SERVICES) + ', plus IT talent and resourcing.', "home", body)


def offerings_layout(s):
    sub = "".join(f'<li><a href="#{slugify(o["name"])}">{e(o["name"])}</a></li>' for o in s["offerings"])
    items = "".join(f'<div class="offering" id="{slugify(o["name"])}"><h3>{e(o["name"])}</h3><p>{e(o["text"])}</p></div>'
                    for o in s["offerings"])
    return f"""<section class="section">
  <div class="container service-layout">
    <nav class="submenu" aria-label="{e(s["name"])} services"><h4>In this practice</h4><ul>{sub}<li><a href="#contact">Contact us</a></li></ul></nav>
    <div>{items}</div>
  </div>
</section>"""


def page_hero(p, crumbs, title, lead):
    trail = " / ".join(f'<a href="{href}">{e(t)}</a>' if href else e(t) for t, href in crumbs)
    return f"""<section class="hero page-hero"><div class="container">
  <div class="breadcrumb">{trail}</div>
  <h1>{e(title)}</h1><p class="lead">{e(lead)}</p>
  <div class="actions"><a class="btn btn-primary" href="#contact">Start a conversation</a></div>
</div></section>"""


def build_service(s):
    p = "../"
    body = (page_hero(p, [("Home", "../index.html"), ("Services", "index.html"), (s["name"], None)], s["name"], s["intro"])
            + offerings_layout(s)
            + f'<section class="section soft"><div class="container"><div class="center"><span class="eyebrow">How it works</span><h2>From first call to results</h2></div><div class="mt">{HOW_WE_WORK}</div></div></section>'
            + contact_form(s["name"], f'Talk to us about {s["name"].lower()}'))
    body = body.replace('class="section soft" id="contact"', 'class="section" id="contact"')
    return page(p, s["name"], s["short"], "services", body)


def build_services_index():
    p = "../"
    body = (f"""<section class="hero page-hero"><div class="container">
  <div class="breadcrumb"><a href="../index.html">Home</a> / Services</div>
  <h1>Our services</h1><p class="lead">{WORDS.get(len(SERVICES), len(SERVICES))} focused consulting practices and a talent arm, each with a clear menu of offerings you can start with right away.</p>
</div></section>
<section class="section"><div class="container">{service_cards(p)}</div></section>"""
            + contact_form("General inquiry"))
    return page(p, "Services", 'Our consulting services: ' + ', '.join(x['name'] for x in SERVICES) + ', and IT talent.', "services", body)


def build_talent():
    p = ""
    roles = "".join(f"<li>{e(r)}</li>" for r in TALENT["roles"])
    body = (page_hero(p, [("Home", "index.html"), (TALENT["name"], None)], TALENT["name"], TALENT["intro"])
            + offerings_layout(TALENT)
            + f"""<section class="section soft"><div class="container">
  <div class="center"><span class="eyebrow">Skills on demand</span><h2>Roles we provide</h2></div>
  <ul class="tags tags-center mt">{roles}</ul>
</div></section>
<section class="section"><div class="container">
  <div class="center"><span class="eyebrow">How it works</span><h2>The right person, fast</h2></div>
  <div class="steps mt">
    <div class="step"><h3>Share the need</h3><p>Tell us the role, skills, start date and how you want to work.</p></div>
    <div class="step"><h3>Meet candidates</h3><p>We send a short list of screened, available professionals.</p></div>
    <div class="step"><h3>Start work</h3><p>We handle the contract, onboarding and administration.</p></div>
    <div class="step"><h3>Scale up or down</h3><p>Add people, extend or wrap up as your project changes.</p></div>
  </div>
</div></section>"""
            + contact_form(TALENT["name"], "Request IT talent", "Tell us the roles and skills you need, and we will come back with available, screened professionals."))
    return page(p, TALENT["name"], TALENT["short"], "talent", body)


def build_about():
    p = ""
    body = f"""<section class="hero page-hero"><div class="container">
  <div class="breadcrumb"><a href="index.html">Home</a> / About</div>
  <h1>About {e(SITE["brand"])}</h1>
  <p class="lead">An IT consulting and talent company founded by enterprise technology leaders with more than two decades of experience delivering cloud, security, data and large-scale programs.</p>
</div></section>
<section class="section"><div class="container">
  <div class="grid">
    <div class="card"><h3>Our mission</h3><p>Make enterprise-grade technology practical and affordable for growing organizations.</p></div>
    <div class="card"><h3>Our approach</h3><p>Clear scope, senior people and short delivery cycles that show progress every week.</p></div>
    <div class="card"><h3>Our experience</h3><p>Programs delivered for large technology, healthcare research, education and aerospace organizations.</p></div>
  </div>
</div></section>
{nafees_section(soft=False)}
{cta_band(p)}
{contact_form("General inquiry")}"""
    return page(p, "About us", f"About {SITE['brand']}, an IT consulting and talent company.", "about", body)


def build_contact():
    p = ""
    body = f"""<section class="hero page-hero"><div class="container">
  <div class="breadcrumb"><a href="index.html">Home</a> / Contact</div>
  <h1>Contact us</h1><p class="lead">Tell us what you are working on. We reply to every inquiry within one business day.</p>
</div></section>
{contact_form("General inquiry", "Send us a message")}"""
    return page(p, "Contact", f"Contact {SITE['brand']}.", "contact", body)


VISIT_NOTE = ("""  <p>To understand how our website is used, we keep a basic record of each page visit: the page viewed, the page you came from, your browser and device type, language, screen size, time zone and a shortened form of your IP address that does not identify your exact connection. These records are stored privately on Amazon Web Services and are deleted automatically after 90 days. We do not use cookies or tracking across other websites. If your browser sends a Do Not Track or Global Privacy Control signal, no record is kept.</p>"""
              if VISIT_LOG else "")


def build_privacy():
    p = ""
    body = f"""<section class="hero page-hero"><div class="container">
  <div class="breadcrumb"><a href="index.html">Home</a> / Privacy</div><h1>Privacy notice</h1>
</div></section>
<section class="section"><div class="container narrow">
  <p>{e(SITE["legal_name"])} collects the information you choose to send through our contact forms (such as your name, email, company, phone number and message) only to respond to your inquiry and discuss our services with you.</p>
  <p>We do not sell your information. Form submissions are delivered to us through a third-party form service, which processes them on our behalf. We keep inquiry records only as long as needed for business purposes.</p>
{VISIT_NOTE}
  <p>You can ask us to access, correct or delete your information at any time by sending a request through our <a href="contact.html">contact page</a>.</p>
</div></section>"""
    return page(p, "Privacy", "How we handle information sent through this website.", "privacy", body)


def build_404():
    p = "/"
    body = """<section class="hero page-hero"><div class="container">
  <h1>Page not found</h1><p class="lead">The page you are looking for has moved or no longer exists.</p>
  <div class="actions"><a class="btn btn-primary" href="/index.html">Go to the home page</a></div>
</div></section>"""
    return page(p, "Page not found", "Page not found.", "", body)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "services").mkdir(parents=True)
    shutil.copytree(SRC / "assets", OUT / "assets")
    pages = {
        "index.html": build_home(),
        "services/index.html": build_services_index(),
        "talent.html": build_talent(),
        "about.html": build_about(),
        "contact.html": build_contact(),
        "privacy.html": build_privacy(),
        "404.html": build_404(),
    }
    for s in SERVICES:
        pages[f"services/{s['slug']}.html"] = build_service(s)
    # Maintenance switch: set "maintenance": true in content.json to replace
    # every page with a calm "back shortly" notice (no forms, no visit log).
    if SITE.get("maintenance"):
        for path in pages:
            p = "../" if path.startswith("services/") else ("/" if path == "404.html" else "")
            body = (f'<section class="hero page-hero"><div class="container">'
                    f'<h1>We\'ll be back shortly</h1><p class="lead">{e(SITE.get("maintenance_message", ""))}</p>'
                    f'</div></section>')
            pages[path] = page(p, "We'll be back shortly", SITE.get("maintenance_message", ""), "", body)
    for path, content in pages.items():
        (OUT / path).write_text(content, encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    if SITE.get("domain"):
        (OUT / "CNAME").write_text(SITE["domain"] + "\n")
    print(f"Built {len(pages)} pages into {OUT}")


if __name__ == "__main__":
    main()
