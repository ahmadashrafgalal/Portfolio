"""Build the public portfolio with Python 3.9+ and no external packages."""
import json
import re
import shutil
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
BASE = "https://" + (ROOT / "CNAME").read_text().strip() + "/"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def link(url):
    if not (url.startswith("https://") or url.startswith("http://")):
        raise ValueError(f"Expected a web link, got {url!r}")
    return e(url)


def head(d):
    p, contact = d["profile"], d["contact"]
    info = d["seo"]
    person = {"@type": "Person", "@id": BASE+"#ahmad", "name": p["name"], "url": BASE}
    person.update(image=BASE+"images/ahmad-900.webp", jobTitle=p["role"],
                  workLocation={"@type": "City", "name": p["location"]},
                  knowsAbout=info["topics"], sameAs=[contact["github"], contact["linkedin"]])
    aliases = ([info["alternateName"]] if info.get("alternateName") else []) + info.get("personAliases", [])
    if aliases:
        person["alternateName"] = aliases
    person["description"] = p["pitch"]
    if p.get("languages"):
        person["knowsLanguage"] = list(p["languages"])
    for job in d["experience"]:
        if job["end"].lower() == "present":
            person["worksFor"] = {"@type": "Organization", "name": job["company"]}
            if job.get("website"):
                person["worksFor"]["url"] = job["website"]
            break
    if d["education"]:
        person["alumniOf"] = {"@type": "CollegeOrUniversity", "name": d["education"][0]["institution"]}
    website = {"@type": "WebSite", "@id": BASE+"#site", "name": p["name"], "url": BASE, "inLanguage": "en"}
    website["publisher"] = {"@id": person["@id"]}
    if info.get("alternateName"):
        website["alternateName"] = info["alternateName"]
    schema = {"@graph": [
        website,
        {"@type": "ProfilePage", "@id": BASE+"#profile", "url": BASE, "name": info["title"],
         "description": info["description"], "inLanguage": "en", "isPartOf": {"@id": BASE+"#site"},
         "mainEntity": person}]}
    structured = json.dumps({"@context": "https://schema.org", **schema}, ensure_ascii=False).replace("<", r"\u003c")
    url = BASE
    title, desc = e(info["title"]), e(info["description"])
    name = e(p["name"])
    return f"""<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="{name}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{name}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{BASE}images/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{name}, {e(p['role'])} in {e(p['location'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE}images/share.jpg">
<script type="application/ld+json">{structured}</script>"""


def paragraphs(lines):
    return "".join("<p>" + re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s)) + "</p>" for s in lines)


def position(j):
    logo = f'<img src="{e(j["logo"])}" width="54" height="54" alt="">' if j.get("logo") else ""
    href = f' href="{link(j["website"])}"' if j.get("website") else ""
    end = e(j["end"])
    if end.lower() == "present":
        end = f'<b class="present">{end}</b>'
    bullets = "".join(f"<li>{e(s)}</li>" for s in j["responsibilities"])
    tags = "".join(f"<span>{e(s)}</span>" for s in j["technologies"])
    return f"""<article class="position" data-say="{e(j.get('message',''))}">
<a class="company"{href}>{logo}<h3>{e(j['company'])}</h3></a>
<details open><summary><b>{e(j['role'])}</b><span>{e(j['start'])} — {end}</span></summary>
<ul>{bullets}</ul><div class="tags">{tags}</div></details></article>"""


def project(p):
    badge = ""
    if p.get("logo"):
        badge = f'<span class="project-mark"><img src="{e(p["logo"])}" alt=""></span>'
    highlights = "".join(f"<li>{e(line)}</li>" for line in p["highlights"])
    tech = "".join(f"<span>{e(t)}</span>" for t in p["technologies"])
    return f"""<article id="{e(p['id'])}" data-say="{e(p.get('message',''))}">
<div class="project-heading">{badge}<div><small>{e(p['period'])}</small><h3>{e(p['name'])}</h3></div></div>
<div><p>{e(p['summary'])}</p><ul>{highlights}</ul>
<div class="tags">{tech}</div></div></article>"""


def sections(d):
    def section(key, title, body):
        return f'<section id="{key}" data-say="{e(d["messages"][key])}"><h2>{e(title)}<span>.</span></h2>{body}</section>\n'

    jobs = "\n".join(map(position, d["experience"]))
    icons = json.loads(read("templates/icons.json"))
    stack = ""
    for i, (category, names) in enumerate(d["stack"].items(), 1):
        tools = "".join(icons.get(n, f'<span class="tool-name">{e(n)}</span>') for n in names)
        stack += f'<div class="skillrow"><h3><small>{i:02}</small>{e(category)}</h3><div>{tools}</div></div>\n'
    degrees = ""
    for item in d["education"]:
        details = paragraphs(item.get("details", []))
        if any(p["id"] == "forsaty" for p in d["projects"]):
            details = details.replace("Forsaty", '<a href="#forsaty">Forsaty</a>')
        degrees += f"""<div class="degree"><small>{e(item['period'])}</small><div>
<h3>{e(item['institution'])}</h3><b>{e(item['degree'])}</b>{details}</div></div>"""
    languages = d["profile"].get("languages", {})
    if languages:
        labels = "".join(f"<span>{e(name)} · {e(level)}</span>" for name, level in languages.items())
        degrees += f'<div class="skillrow"><h3>Languages</h3><div class="tags">{labels}</div></div>'
    return (section("about", "About me", "<div>"+paragraphs(d["about"])+"</div>")
            + section("experience", "Experience", f'<div class="career">{jobs}</div>')
            + section("stack", "Tech stack", stack)
            + section("work", "Selected projects", "\n".join(map(project, d["projects"])))
            + section("education", "Education & training", degrees))


def render(d):
    p, c = d["profile"], d["contact"]
    first, _, rest = e(p["name"]).partition(" ")
    start, question, join, answer = map(e, p["tagline"])
    intro = f"""<h1>{first} <em>{rest}</em></h1><div class="role">{e(p['role'])}</div>
<div class="phrase"><h2 class="tagline">{start} <span class="journey">{question} {join} <em>{answer}</em>"""
    values = {k: e(p[k]) for k in ("name", "pitch", "location", "cv", "timezone")}
    values.update({k: link(c[k]) for k in ("github", "linkedin", "whatsapp")})
    values.update(base=e(BASE), email=e(c["email"]), message=e(c["message"]), contactLine=e(d["messages"]["contact"]),
                  intro=intro, sections=sections(d), head=head(d))
    return re.sub(r"{{(\w+)}}", lambda m: values[m[1]], read("templates/home.html"))


def build():
    d = json.loads(read("data.json"))
    html = render(d)
    assets = ["404.html", "CNAME", ".nojekyll", "robots.txt", "sitemap.xml", "mark.svg",
              "profile.css", "companion.css", "companion.js", d["profile"]["cv"]]
    assets.extend(j["logo"] for j in d["experience"] if j.get("logo"))
    assets.extend(p["logo"] for p in d["projects"] if p.get("logo"))
    assets.extend(f"images/ahmad-{w}.webp" for w in (160, 240, 320, 448, 576, 900, 1350))
    assets.extend(["images/share.jpg", "favicon.png"])
    for file in assets[9:]:
        if not re.fullmatch(r"(images/)?[\w .-]+\.(pdf|svg|png|jpe?g|webp)", file):
            raise ValueError(f"Invalid asset path: {file}")
    assets.extend(["favicon.ico", "apple-touch-icon.png", "icon-192.png", "icon-512.png"])
    manifest = {
        "name": d["profile"]["name"],
        "short_name": d["seo"].get("alternateName") or d["profile"]["name"],
        "start_url": "/", "scope": "/", "display": "browser",
        "theme_color": "#f6f3ec", "background_color": "#f6f3ec",
        "icons": [{"src": f"/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"}
                  for n in (192, 512)],
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "site.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    for file in assets:
        (OUT / file).parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / file, OUT / file)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    print("Built", OUT)


if __name__ == "__main__":
    build()
