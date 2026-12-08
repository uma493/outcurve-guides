import re, html, sys
sys.argv=['x']
import build
from build import PAGES, VENUES, HAMMAM_FAQ, WALK_FAQ, BASE

def md(s):
    s = re.sub(r'<a href="(/[^"]*)">(.*?)</a>', lambda m: f"[{m.group(2)}]({BASE}{m.group(1)})" if not m.group(1).startswith('/guides/') or True else m.group(2), s)
    s = re.sub(r'<a href="#v\d+">(.*?)</a>', r'\1', s)
    s = re.sub(r'<a href="(http[^"]*)">(.*?)</a>', r'[\2](\1)', s)
    s = re.sub(r'</?strong>', '**', s)
    s = s.replace('<li>', '\n- ').replace('</li>', '')
    s = re.sub(r'</?(ul|ol)[^>]*>', '\n', s)
    s = re.sub(r'<p[^>]*>', '\n\n', s).replace('</p>', '')
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    return re.sub(r'\n{3,}', '\n\n', s).strip()

def header(path, title_tag, meta):
    return f"> **For review** · URL: `{path}` · Title tag: {title_tag} · Meta description: {meta}\n\n---\n"

def recap_md(rows):
    return "## The recap\n" + "\n".join(f"- **{md(k)}:** {md(v)}" for k, v in rows) + "\n\n*Like this? We send a new Berlin guide every Monday. Subscribe on Substack.*\n"

def faq_md(faq):
    return "## Questions people ask\n" + "\n\n".join(f"**{q}**\n{a}" for q, a in faq) + "\n"

SIGN = "> **Subscribe box:** Get the Outcurve weekly guide. One way to move in Berlin, every Monday: where to go, how to dress for the weather and what's on this week. [Subscribe on Substack](https://outcurve.substack.com/subscribe)\n"

def out(slug, text):
    open(f"md/{slug}.md", "w").write(text.strip() + "\n")

for p in PAGES:
    t = header(f"/guides/{p['slug']}/", p['title_tag'], p['meta'])
    t += f"*{p['category']} · Updated 7 December 2026 · From the Outcurve weekly guide*\n\n# {p['h1']}\n\n{md(p['lede'])}\n\n" + recap_md(p['recap']) + "\n"
    if p['kind'] == 'list':
        for heading, items in p['groups']:
            if heading: t += f"## {heading}\n\n"
            for it in items:
                t += f"### {it['name']}\n*{it['area']}*\n\n{md(it['text'])}\n"
                if it['details']: t += "\n" + " · ".join(f"**{k}:** {md(v)}" for k, v in it['details']) + "\n"
                t += "\n"
    if p['kind'] == 'route':
        t += "## The route, step by step\n" + "\n".join(f"{i+1}. {md(x)}" for i, x in enumerate(p['steps'])) + "\n\n"
    for h, h_ in p.get('sections', []) + p.get('extra', []):
        t += f"## {h}\n{md(h_)}\n\n"
    t += SIGN + "\n" + faq_md(p['faq']) + "\n"
    t += "**Sources:** " + "; ".join(f"[{a}]({u})" for a, u in p['sources']) + f". {p['note']}\n"
    out(p['slug'], t)

# hammams
t = header("/guides/hammams-steam-rooms-berlin/", "Best Hammams and Steam Rooms in Berlin | Outcurve", "The best hammams and steam rooms in Berlin, with hours, prices and women-only times: Hamam Schokofabrik, Sultan Hamam, Stadtbad Neukölln and more.")
t += "*Recovery guide · Updated 7 December 2026 · From the Outcurve weekly guide*\n\n# The best hammams and steam rooms in Berlin\n\nOur favourite places to steam in Berlin are Hamam Schokofabrik, Sultan Hamam, Stadtbad Neukölln, The Spa at Hotel de Rome and Sky Spa. Here's what each is like, when to go and what it costs.\n\n"
t += recap_md([("Best value","Sultan Hamam, Schöneberg. Three hours from €28."),("FLINTA* & women","Hamam Schokofabrik any day, or Stadtbad Neukölln on Mondays from 12:00."),("Open latest","Stadtbad Neukölln, daily until 22:30."),("A treat","The Spa at Hotel de Rome, Mitte. Day spa €90."),("With a view","Sky Spa by Hauptbahnhof. Book ahead.")]) + "\n"
for v in VENUES:
    t += f"### {v['name']}\n*{v['area']}*\n\n{v['text']}\n\n**Hours:** {v['hours']} · **Price:** {v['price']}\n\n"
t += SIGN + "\n" + faq_md(HAMMAM_FAQ) + "\n**Sources:** [let's ice dip! (30 November 2026)](https://outcurve.substack.com/p/lets-ice-dip-november-30th-to-december). Hours and prices change, so check with the venue before you go.\n"
out("hammams-steam-rooms-berlin", t)

# wannsee
t = header("/guides/wannsee-gatow-winter-walk/", "Wannsee to Gatow Winter Walk by Ferry | Outcurve", "A flat 8.5 km winter walk on the Havel: take the S-Bahn to Wannsee, the F10 ferry to Alt-Kladow, and walk to Breitehorn and back through the Gatow woods.")
t += "*Walking route · Updated 7 December 2026 · From the Outcurve weekly guide*\n\n# Wannsee to Gatow: a winter walk with a ferry ride\n\nA flat, quiet loop along the Havel that starts with a 20-minute ferry crossing. It's an easy half day out of the city, even in the cold.\n\n"
t += recap_md([("Distance","About 8.5 km loop, or shorter if you turn back at Breitehorn."),("Getting there","S1 or S7 to Wannsee, then the F10 ferry to Alt-Kladow (about 20 minutes, hourly)."),("Last ferry","Around 19:00 in winter, so plan to be back at the Alt-Kladow pier in time."),("Ticket","A regular Berlin AB ticket covers the ferry. Short-trip tickets aren't valid."),("Terrain","Flat and quiet, mostly along the water."),("When","Start late morning in winter, so you're back on the boat in daylight.")]) + "\n"
t += """## The route
1. **Get to Wannsee.** Take the S1 or S7 to Wannsee station.
2. **Take the F10 ferry to Alt-Kladow.** It runs hourly and the crossing takes about 20 minutes, passing Schwanenwerder island.
3. **Walk north from the pier.** Follow Imchenallee to the old Gutspark Neu-Kladow.
4. **Follow the water to Breitehorn.** Take Ernst-Liesegang-Ufer along the Havel, with wide views across the water the whole way.
5. **Loop back through the Gatow woods** to the pier, or turn around at Breitehorn for a shorter walk.

## What to wear
Expect grey, near-freezing weather by the water. Wear full winter layers, a hat and gloves.

"""
t += SIGN + "\n" + faq_md(WALK_FAQ) + "\n**Sources:** [let's ice dip! (30 November 2026)](https://outcurve.substack.com/p/lets-ice-dip-november-30th-to-december). Check the BVG timetable before you go.\n"
out("wannsee-gatow-winter-walk", t)
