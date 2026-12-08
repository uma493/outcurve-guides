#!/usr/bin/env python3
"""Builds the Outcurve guides site (guides.outcurve.ai) as plain static HTML."""
import json, os, shutil, html, re

OUT = "/home/claude/outcurve-guides"
BASE = "https://guides.outcurve.ai"
SUBSTACK = "https://outcurve.substack.com"
SUBSCRIBE = SUBSTACK + "/subscribe"
APP = "https://apps.apple.com/app/id6755358407"
INSTA = "https://instagram.com/outcurvehealth"
UPDATED = "2026-12-07"

ORG = {
    "@type": "Organization",
    "@id": "https://outcurve.ai/#org",
    "name": "Outcurve",
    "legalName": "Health Cloud GmbH",
    "url": "https://outcurve.ai/",
    "email": "uma@outcurve.ai",
    "description": "Outcurve makes a weekly Berlin health guide, sent every Monday, and an iOS app for daily coaching across training, nutrition and recovery.",
    "areaServed": {"@type": "City", "name": "Berlin"},
    "sameAs": [SUBSTACK, INSTA, APP],
}


def esc(s):
    return html.escape(s, quote=True)


def breadcrumbs(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u}
            for i, (n, u) in enumerate(items)
        ],
    }


def faq_schema(faqs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs
        ],
    }


def faq_html(faqs, heading="Questions people ask"):
    items = "".join(
        f'<details><summary><h3>{esc(q)}</h3></summary><p>{esc(a)}</p></details>'
        for q, a in faqs
    )
    return f'<section class="faq"><h2>{heading}</h2>{items}</section>'


SIGNUP = f"""
<aside class="signup" aria-label="Subscribe to the newsletter">
  <div>
    <h2>Get the Outcurve weekly guide</h2>
    <p>One way to move in Berlin, every Monday: where to go, how to dress for the weather and what's on this week.</p>
  </div>
  <a class="btn" href="{SUBSCRIBE}">Subscribe on Substack</a>
</aside>"""

HOME_SIGNUP = """
<section class="home-signup" aria-label="Subscribe to the newsletter">
  <iframe src="https://outcurve.substack.com/embed" title="Subscribe to Outcurve on Substack" width="480" height="320" frameborder="0" scrolling="no" loading="lazy"></iframe>
</section>"""

NUDGE = f'<p class="nudge">Like this? We send a new Berlin guide every Monday. <a href="{SUBSCRIBE}">Subscribe on Substack</a></p>'


def recap(rows, title="The recap"):
    items = "".join(f"<div><dt>{esc(k)}</dt><dd>{v}</dd></div>" for k, v in rows)
    return f'<section class="recap" aria-label="{esc(title)}"><h2>{esc(title)}</h2><dl>{items}</dl></section>{NUDGE}'


def page(path, title, description, body, schemas=(), crumbs=None):
    url = BASE + path
    blocks = [dict(s) for s in schemas]
    if crumbs:
        blocks.append(breadcrumbs(crumbs))
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False, indent=1)}</script>'
        for b in blocks
    )
    crumb_html = ""
    if crumbs and len(crumbs) > 1:
        parts = [f'<a href="{u}">{esc(n)}</a>' for n, u in crumbs[:-1]]
        crumb_html = f'<nav class="crumbs" aria-label="Breadcrumb">{" / ".join(parts)}</nav>'
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Outcurve">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#F5F4EE">
<link rel="preload" href="/fonts/archivo-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/styles.css">
{ld}
</head>
<body>
<header class="site">
  <a class="logo" href="/">outcurve<span>guides</span></a>
  <nav>
    <a href="/guides/">Guides</a>
    <a href="/faq/">FAQ</a>
    <a href="/about/">About</a>
    <a class="btn small" href="{SUBSCRIBE}">Subscribe</a>
  </nav>
</header>
<main>
{crumb_html}
{body}
</main>
<footer class="site">
  <div>
    <a class="logo" href="/">outcurve</a>
    <p>A Berlin health guide designed to keep you moving, every Monday.</p>
  </div>
  <nav>
    <a href="{SUBSTACK}">Newsletter</a>
    <a href="{APP}">The app</a>
    <a href="{INSTA}">Instagram</a>
    <a href="https://outcurve.ai/imprint/">Imprint</a>
    <a href="https://outcurve.ai/privacy/">Privacy</a>
  </nav>
  <p class="legal">© 2026 Health Cloud GmbH</p>
</footer>
</body>
</html>
"""
    dest = os.path.join(OUT, path.strip("/"), "index.html") if path != "/404" else os.path.join(OUT, "404.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        f.write(doc)


def article(headline, description, path, date=UPDATED):
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": headline,
        "description": description,
        "url": BASE + path,
        "mainEntityOfPage": BASE + path,
        "datePublished": date,
        "dateModified": date,
        "inLanguage": "en",
        "author": {"@id": ORG["@id"], "@type": "Organization", "name": "Outcurve"},
        "publisher": {"@id": ORG["@id"], "@type": "Organization", "name": "Outcurve"},
        "about": {"@type": "City", "name": "Berlin"},
    }


# ---------------------------------------------------------------- guides data
HAMMAM_PATH = "/guides/hammams-steam-rooms-berlin/"
HAMMAM_ISSUE = SUBSTACK + "/p/lets-ice-dip-november-30th-to-december"
VENUES = [
    {
        "name": "Hamam Schokofabrik", "area": "Kreuzberg",
        "best": "FLINTA* guests, a classic scrub",
        "hours": "Mon 15:00–21:00, Tue–Sun 12:00–22:00", "price": "See venue",
        "text": "Steaming since 1988 and billed as Germany's first hammam. It's a feminist space for FLINTA* guests. Book a kese scrub if you want the full ritual.",
    },
    {
        "name": "Sultan Hamam", "area": "Schöneberg (Bülowstraße)",
        "best": "Best value",
        "hours": "Mostly women-only; open to everyone Wednesdays from 16:00", "price": "From €28 for 3 hours",
        "text": "Marble rooms and a scrub-and-foam ritual, with three hours from €28. It's mostly women-only, but Wednesday evenings from 16:00 are open to everyone.",
    },
    {
        "name": "Stadtbad Neukölln", "area": "Neukölln",
        "best": "Historic bathhouse, late visits",
        "hours": "Daily 10:00–22:30; Mondays from 12:00 women only", "price": "See venue",
        "text": "A century-old bathhouse with a steam bath, a caldarium and a plunge pool. Open daily until 22:30. Mondays from 12:00 are women only.",
    },
    {
        "name": "The Spa at Hotel de Rome", "area": "Mitte",
        "best": "A treat",
        "hours": "Daily 07:00–21:00", "price": "Day spa €90",
        "text": "Steam in a former bank vault, then swim in a 20-metre pool lined with marble columns. Day spa access costs €90.",
    },
    {
        "name": "Sky Spa & Fitnesslounge", "area": "Near Hauptbahnhof",
        "best": "Views, saunas and steam in one",
        "hours": "Weekdays 14:00–22:00, weekends 10:00–22:00", "price": "See venue",
        "text": "Three saunas, a new steam bath and a terrace over the government quarter. Day guests need to book ahead.",
    },
]
HAMMAM_FAQ = [
    ("What is the difference between a hammam, a steam room and a sauna?",
     "A hammam is a Turkish-style bath with warm, humid rooms, usually paired with a kese scrub and a foam wash. A steam room is humid heat at a lower temperature than a sauna, which uses dry heat. Many people find steam feels softer to breathe than the dry heat of a sauna."),
    ("Are there women-only hammams in Berlin?",
     "Yes. Hamam Schokofabrik in Kreuzberg is a space for FLINTA* guests. Sultan Hamam in Schöneberg is mostly women-only, with mixed sessions on Wednesdays from 16:00. Stadtbad Neukölln is women only on Mondays from 12:00."),
    ("How much does a hammam cost in Berlin?",
     "Sultan Hamam in Schöneberg starts at €28 for three hours, the cheapest option on this list. Day spa access at the Hotel de Rome in Mitte costs €90."),
    ("Which Berlin hammam is open latest?",
     "Stadtbad Neukölln is open daily until 22:30. Hamam Schokofabrik and Sky Spa are open until 22:00 most days."),
    ("Do I need to book?",
     "Sky Spa requires day guests to book ahead. For the others, check the venue's own website before you go, especially at weekends."),
]


def hammam_page():
    sections = "".join(
        f"""<section class="venue" id="v{i+1}">
  <p class="eyebrow">{esc(v['area'])}</p>
  <h2>{esc(v['name'])}</h2>
  <p>{esc(v['text'])}</p>
  <p class="details"><span><b>Hours</b> {esc(v['hours'])}</span><span><b>Price</b> {esc(v['price'])}</span></p>
</section>""" for i, v in enumerate(VENUES))
    desc = "The best hammams and steam rooms in Berlin, with hours, prices and women-only times: Hamam Schokofabrik, Sultan Hamam, Stadtbad Neukölln and more."
    rc = recap([
        ("Best value", '<a href="#v2">Sultan Hamam</a>, Schöneberg. Three hours from €28.'),
        ("FLINTA* & women", '<a href="#v1">Hamam Schokofabrik</a> any day, or <a href="#v3">Stadtbad Neukölln</a> on Mondays from 12:00.'),
        ("Open latest", '<a href="#v3">Stadtbad Neukölln</a>, daily until 22:30.'),
        ("A treat", '<a href="#v4">The Spa at Hotel de Rome</a>, Mitte. Day spa €90.'),
        ("With a view", '<a href="#v5">Sky Spa</a> by Hauptbahnhof. Book ahead.'),
    ])
    body = f"""
<article class="guide">
  <header class="g-head">
    <p class="eyebrow">Recovery guide</p>
    <h1>The best hammams and steam rooms in Berlin</h1>
    <p class="meta">Updated 7 December 2026 · From the Outcurve weekly guide</p>
    <p class="lede">Our favourite places to steam in Berlin are Hamam Schokofabrik, Sultan Hamam, Stadtbad Neukölln, The Spa at Hotel de Rome and Sky Spa. Here's what each is like, when to go and what it costs.</p>
  </header>
  {rc}
  {sections}
  {SIGNUP}
  {faq_html(HAMMAM_FAQ)}
  {related_html(["cold-plunge-berlin", "indoor-pools-berlin", "yin-yoga-berlin"])}
  <p class="source">Hours and prices as listed in <a href="{HAMMAM_ISSUE}">the Outcurve issue of 30 November 2026</a>. They change, so check with the venue before you go.</p>
</article>"""
    itemlist = {
        "@context": "https://schema.org", "@type": "ItemList",
        "name": "The best hammams and steam rooms in Berlin",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "item": {"@type": "HealthAndBeautyBusiness", "name": v["name"],
                      "address": {"@type": "PostalAddress", "addressLocality": "Berlin", "addressRegion": v["area"]},
                      "description": v["text"]}}
            for i, v in enumerate(VENUES)],
    }
    page(HAMMAM_PATH, "Best Hammams and Steam Rooms in Berlin | Outcurve", desc, body,
         [article("The best hammams and steam rooms in Berlin", desc, HAMMAM_PATH), itemlist, faq_schema(HAMMAM_FAQ)],
         [("Home", "/"), ("Guides", "/guides/"), ("Hammams and steam rooms", HAMMAM_PATH)])


WALK_PATH = "/guides/wannsee-gatow-winter-walk/"
WALK_FAQ = [
    ("How long is the Wannsee to Gatow walk?",
     "The full loop from the Alt-Kladow pier to Breitehorn and back through the Gatow woods is about 8.5 km. For a shorter walk, turn around at Breitehorn and return the way you came."),
    ("Does a normal BVG ticket cover the Wannsee ferry?",
     "Yes. The F10 ferry from Wannsee to Alt-Kladow is covered by a regular Berlin AB ticket."),
    ("How often does the F10 ferry run?",
     "Hourly, and the crossing takes about 20 minutes. In winter the last crossings are around 19:00. Check the BVG timetable before you set off."),
    ("Is the walk hard?",
     "No. The route is flat and quiet, mostly along the water, so it suits any fitness level."),
    ("What should I wear in winter?",
     "Expect grey, near-freezing weather by the water. Wear full winter layers, a hat and gloves, and start late morning so you're back on the boat while it's still light."),
]


def walk_page():
    desc = "A flat 8.5 km winter walk on the Havel: take the S-Bahn to Wannsee, the F10 ferry to Alt-Kladow, and walk to Breitehorn and back through the Gatow woods."
    rc = recap([
        ("Distance", "About 8.5 km loop, or shorter if you turn back at Breitehorn."),
        ("Getting there", "S1 or S7 to Wannsee, then the F10 ferry to Alt-Kladow (about 20 minutes, hourly)."),
        ("Last ferry", "Around 19:00 in winter, so plan to be back at the Alt-Kladow pier in time."),
        ("Ticket", "A regular Berlin AB ticket covers the ferry. Short-trip tickets aren't valid."),
        ("Terrain", "Flat and quiet, mostly along the water."),
        ("When", "Start late morning in winter, so you're back on the boat in daylight."),
    ])
    body = f"""
<article class="guide">
  <header class="g-head">
    <p class="eyebrow">Walking route</p>
    <h1>Wannsee to Gatow: a winter walk with a ferry ride</h1>
    <p class="meta">Updated 7 December 2026 · From the Outcurve weekly guide</p>
    <p class="lede">A flat, quiet loop along the Havel that starts with a 20-minute ferry crossing. It's an easy half day out of the city, even in the cold.</p>
  </header>
  {rc}
  <section>
    <h2>The route</h2>
    <ol class="steps">
      <li><b>Get to Wannsee.</b> Take the S1 or S7 to Wannsee station.</li>
      <li><b>Take the F10 ferry to Alt-Kladow.</b> It runs hourly and the crossing takes about 20 minutes, passing Schwanenwerder island.</li>
      <li><b>Walk north from the pier.</b> Follow Imchenallee to the old Gutspark Neu-Kladow.</li>
      <li><b>Follow the water to Breitehorn.</b> Take Ernst-Liesegang-Ufer along the Havel, with wide views across the water the whole way.</li>
      <li><b>Loop back through the Gatow woods</b> to the pier, or turn around at Breitehorn for a shorter walk.</li>
    </ol>
  </section>
  <section>
    <h2>What to wear</h2>
    <p>Expect grey, near-freezing weather by the water. Wear full winter layers, a hat and gloves.</p>
  </section>
  {SIGNUP}
  {faq_html(WALK_FAQ)}
  {related_html(["koepenick-gruenau-walk", "muggelsee-walk", "teufelsberg-teufelssee-walk"])}
  <p class="source">From <a href="{HAMMAM_ISSUE}">the Outcurve issue of 30 November 2026</a>. Ferry details checked in December 2026. Check the BVG app for the timetable and any weekend engineering works before you go.</p>
</article>"""
    page(WALK_PATH, "Wannsee to Gatow Winter Walk by Ferry | Outcurve", desc, body,
         [article("Wannsee to Gatow: a winter walk with a ferry ride", desc, WALK_PATH), faq_schema(WALK_FAQ)],
         [("Home", "/"), ("Guides", "/guides/"), ("Wannsee to Gatow walk", WALK_PATH)])


HOME_FEATURED = ["christmas-markets-berlin", "run-clubs-berlin", "pilates-studios-berlin", "teufelsberg-teufelssee-walk", "cold-plunge-berlin", "hammams-steam-rooms-berlin"]


def cards(slugs=None):
    slugs = slugs or HOME_FEATURED
    return '<div class="cards">' + "".join(card_html(x) for x in slugs) + "</div>"


def home_page():
    desc = "Berlin health guides from Outcurve: the best places to move, sweat, walk and recover in Berlin, with up-to-date hours, prices and routes."
    body = f"""
<section class="hero">
  <p class="eyebrow">Berlin health guides</p>
  <h1>Where to move, sweat, walk and recover in Berlin.</h1>
  <p class="lede">Outcurve is a weekly Berlin health guide, sent every Monday. These guides collect the best of it, with hours, prices and routes you can act on.</p>
  <a class="btn" href="{SUBSCRIBE}">Subscribe on Substack</a>
</section>
<section>
  <h2>Latest guides</h2>
  {cards()}
  <p><a class="more" href="/guides/">All guides →</a></p>
</section>
<section class="split">
  <div>
    <h2>What's in the newsletter</h2>
    <ul>
      <li><strong>Weekly Guide:</strong> one way to move in Berlin each Monday, with the weather and how to dress for it, where to go and something to try.</li>
      <li><strong>Studio Features:</strong> one Berlin training studio, up close.</li>
      <li><strong>In Conversation:</strong> long-form talks with health practitioners and specialists.</li>
    </ul>
    <p><a class="more" href="{SUBSTACK}">Read the latest issue →</a></p>
  </div>
  <div class="app">
    <h2>The Outcurve app</h2>
    <p>Daily coaching across training, nutrition and recovery that adjusts to how your body changes. Available on iOS.</p>
    <a class="btn ghost" href="{APP}">Get it on the App Store</a>
  </div>
</section>
{HOME_SIGNUP}"""
    website = {"@context": "https://schema.org", "@type": "WebSite", "name": "Outcurve Guides",
               "url": BASE + "/", "publisher": {"@id": ORG["@id"]}, "inLanguage": "en"}
    page("/", "Berlin Health Guides: Where to Move and Recover | Outcurve", desc, body,
         [dict(ORG, **{"@context": "https://schema.org"}), website])


def guides_index():
    desc = "All Outcurve guides to staying active in Berlin: the best places to move and recover, walking routes and straight answers."
    groups = [("The best places", "list"), ("Walking routes", "route"), ("Explainers", "qa")]
    sec = ""
    for title, kind in groups:
        slugs = [k for k, v in REG.items() if v["kind"] == kind]
        sec += f"<section><h2>{title}</h2>{cards(slugs)}</section>"
    body = f"""
<section class="hero small">
  <p class="eyebrow">All guides</p>
  <h1>Berlin health guides</h1>
  <p class="lede">The best places to move and recover, walking routes and straight answers, built from the Outcurve weekly guide.</p>
</section>
{sec}
{SIGNUP}"""
    page("/guides/", "All Berlin Health Guides | Outcurve", desc, body,
         [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Berlin health guides",
           "url": BASE + "/guides/", "publisher": {"@id": ORG["@id"]}}],
         [("Home", "/"), ("Guides", "/guides/")])


def about_page():
    desc = "Outcurve is a weekly Berlin health guide, sent every Monday, and an iOS app for daily coaching. Formerly Rareform."
    body = f"""
<article class="guide">
  <p class="eyebrow">About</p>
  <h1>About Outcurve</h1>
  <p class="lede">Outcurve is a weekly health guide to Berlin, sent every Monday, and an iOS app for daily coaching across training, nutrition and recovery. The newsletter was previously called Rareform: same Berlin, same Mondays, same community built around a shared interest in health.</p>
  <h2>What we cover</h2>
  <p>Every Monday we pick one way to move in Berlin, from run clubs and kickboxing to yin yoga and ice dipping, and pair it with the weather and how to dress for it, where to go and events across the city. We also profile one Berlin training studio at a time and publish long-form conversations with health practitioners and specialists.</p>
  <h2>How we make these guides</h2>
  <p>Each guide on this site starts from a newsletter issue. We expand it into an evergreen page, list our source issue, and date every update. Hours and prices change, so we say when we last checked.</p>
  <h2>Contact</h2>
  <p>Suggestions for a studio, an event or a walk? Email <a href="mailto:uma@outcurve.ai">uma@outcurve.ai</a> or find us on <a href="{INSTA}">Instagram @outcurvehealth</a>.</p>
</article>
{SIGNUP}"""
    page("/about/", "About Outcurve | Berlin Health Guide", desc, body,
         [{"@context": "https://schema.org", "@type": "AboutPage", "url": BASE + "/about/",
           "mainEntity": ORG}],
         [("Home", "/"), ("About", "/about/")])


FAQ = [
    ("What is Outcurve?",
     "Outcurve is a weekly Berlin health guide, sent every Monday on Substack, and an iOS app that gives daily coaching across training, nutrition and recovery."),
    ("When does the Outcurve newsletter come out?",
     "Every Monday. Each issue covers one way to move in Berlin, the week's weather and how to dress for it, and events across the city."),
    ("Is Outcurve the same as Rareform?",
     "Yes. The newsletter was called Rareform and was renamed Outcurve in November 2026. Same Berlin, same Mondays, same community."),
    ("What's in each issue?",
     "A Weekly Guide with one way to move in Berlin, Studio Features profiling one Berlin training studio, and In Conversation, long-form talks with health practitioners and specialists."),
    ("Where can I get the Outcurve app?",
     "The Outcurve app is available on iOS from the App Store."),
    ("How can I suggest a studio, event or walk?",
     "Email uma@outcurve.ai or message @outcurvehealth on Instagram."),
]


def faq_page():
    desc = "Answers about Outcurve: the weekly Berlin health newsletter, the rename from Rareform, what's in each issue and the Outcurve app."
    body = f"""
<article class="guide">
  <p class="eyebrow">FAQ</p>
  <h1>Outcurve FAQ</h1>
  {faq_html(FAQ, "About the newsletter and the app")}
</article>
{SIGNUP}"""
    page("/faq/", "Outcurve FAQ: Newsletter, App and Rareform | Outcurve", desc, body,
         [faq_schema(FAQ)], [("Home", "/"), ("FAQ", "/faq/")])


def not_found():
    body = f"""<section class="hero small"><h1>Page not found</h1>
<p class="lede">That page doesn't exist. Try the <a href="/guides/">guides</a> or the <a href="/">homepage</a>.</p></section>"""
    page("/404", "Page not found | Outcurve", "Page not found.", body)


def extras():
    urls = ["/", "/guides/"] + [f"/guides/{k}/" for k in REG] + ["/about/", "/faq/"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{BASE}{u}</loc><lastmod>{UPDATED}</lastmod></url>" for u in urls]
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(
        "# Search engines and AI search tools are welcome.\n"
        "# To opt out of AI *training* only, uncomment the lines below.\n"
        "# This does not remove you from ChatGPT, Claude or Perplexity search answers.\n"
        "# User-agent: GPTBot\n# Disallow: /\n"
        "# User-agent: ClaudeBot\n# Disallow: /\n"
        "# User-agent: Google-Extended\n# Disallow: /\n\n"
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {BASE}/sitemap.xml\n")


# ---------------------------------------------------------------- generic launch pages
from pages_data import PAGES

REG = {
    "hammams-steam-rooms-berlin": dict(title="The best hammams and steam rooms in Berlin", eyebrow="Recovery guide", card="Hours, prices and women-only times for Berlin's best places to steam.", kind="list"),
    "wannsee-gatow-winter-walk": dict(title="Wannsee to Gatow: a winter walk with a ferry ride", eyebrow="Walking route", card="A flat 8.5 km loop on the Havel, reached by S-Bahn and the F10 ferry.", kind="route"),
}
for _p in PAGES:
    REG[_p["slug"]] = dict(title=_p["h1"], eyebrow=_p["category"], card=_p["card"], kind=_p["kind"])


def card_html(slug):
    r = REG[slug]
    return f'<a class="card" href="/guides/{slug}/"><span class="eyebrow">{esc(r["eyebrow"])}</span><h3>{esc(r["title"])}</h3><p>{esc(r["card"])}</p></a>'


def related_html(slugs):
    return '<section class="related"><h2>Keep reading</h2><div class="cards">' + "".join(card_html(x) for x in slugs) + "</div></section>"


def details_html(details):
    if not details:
        return ""
    return '<p class="details">' + "".join(f"<span><b>{esc(k)}</b> {v}</span>" for k, v in details) + "</p>"


def render_generic(p):
    path = f"/guides/{p['slug']}/"
    body = []
    n = 0
    if p["kind"] == "list":
        for heading, items in p["groups"]:
            if heading:
                body.append(f'<h2 class="group">{esc(heading)}</h2>')
            for it in items:
                n += 1
                body.append(f"""<section class="venue" id="v{n}">
  <p class="eyebrow">{esc(it['area'])}</p>
  <h2>{esc(it['name'])}</h2>
  <p>{it['text']}</p>
  {details_html(it['details'])}
</section>""")
    if p["kind"] == "route":
        steps = "".join(f"<li>{x}</li>" for x in p["steps"])
        body.append(f'<section><h2>The route, step by step</h2><ol class="steps">{steps}</ol></section>')
    for h, html_ in p.get("sections", []):
        body.append(f"<section><h2>{esc(h)}</h2>{html_}</section>")
    extra = "".join(f"<section><h2>{esc(h)}</h2>{html_}</section>" for h, html_ in p.get("extra", []))
    srcs = ", ".join(f'<a href="{u}">{esc(t)}</a>' for t, u in p["sources"])
    doc = f"""
<article class="guide">
  <header class="g-head">
    <p class="eyebrow">{esc(p['category'])}</p>
    <h1>{esc(p['h1'])}</h1>
    <p class="meta">Updated 7 December 2026 · From the Outcurve weekly guide</p>
    <p class="lede">{p['lede']}</p>
  </header>
  {recap(p['recap'])}
  {''.join(body)}
  {extra}
  {SIGNUP}
  {faq_html(p['faq'])}
  {related_html(p['related'])}
  <p class="source">Sources: {srcs}. {esc(p['note'])}</p>
</article>"""
    schemas = [article(p["h1"], p["meta"], path), faq_schema(p["faq"])]
    if p["kind"] == "list":
        items = [it for _, its in p["groups"] for it in its]
        schemas.append({"@context": "https://schema.org", "@type": "ItemList", "name": p["h1"],
                        "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                             "item": {"@type": p.get("item_type", "Place"), "name": it["name"],
                                                      "address": {"@type": "PostalAddress", "addressLocality": "Berlin"},
                                                      "description": html.unescape(re.sub("<[^>]+>", "", it["text"]))}}
                                            for i, it in enumerate(items)]})
    crumb = REG[p["slug"]]["title"]
    page(path, p["title_tag"], p["meta"], doc, schemas, [("Home", "/"), ("Guides", "/guides/"), (crumb, path)])


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT + "/fonts")
    import glob
    for pat in ("archivo-latin*-wdth-normal.woff2", "hanken-grotesk-latin*-wght-normal.woff2", "geist-mono-latin*-wght-normal.woff2"):
        for f in glob.glob("/home/claude/fontdl/fontsource-variable-*/package/files/" + pat):
            shutil.copy(f, OUT + "/fonts/")
    shutil.copy("/home/claude/build/styles.css", OUT + "/styles.css")
    home_page(); guides_index(); hammam_page(); walk_page(); [render_generic(p) for p in PAGES]; about_page(); faq_page(); not_found(); extras()
    print("built", OUT)
