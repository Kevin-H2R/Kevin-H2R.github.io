#!/usr/bin/env python3
"""case-studies/N-slug.md -> slug.html via template.html; rewrites the case list in index.html.
Front matter between --- lines: summary, title, tag, stack (comma list). Page order = ORDER."""
import html, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).parent
ORDER = ["host-ai", "night", "payverse", "asiance", "legacy", "tagada"]
SMALL = {"tagada"}  # ponytail: thin case study, shown as a smaller row

def load(path):
    _, fm, body = path.read_text().split("---\n", 2)
    meta = dict(line.split(": ", 1) for line in fm.strip().splitlines())
    meta["slug"] = re.sub(r"^\d+-", "", path.stem)
    meta["body"] = subprocess.run(["npx", "-y", "marked", "--gfm"], input=body, text=True,
                                  capture_output=True, check=True).stdout
    return meta

cases = {c["slug"]: c for c in map(load, (ROOT / "case-studies").glob("*.md"))}
assert set(cases) == set(ORDER), set(cases) ^ set(ORDER)
assert not any("[check:" in c["body"] for c in cases.values()), "unresolved [check:] left"

tpl = (ROOT / "template.html").read_text()
rows = []
for i, slug in enumerate(ORDER):
    c, nxt = cases[slug], cases[ORDER[(i + 1) % len(ORDER)]]
    esc = {k: html.escape(c[k]) for k in ("title", "summary", "tag")}
    page = tpl
    for k, v in {**esc, "body": c["body"], "slug": slug, "next_slug": nxt["slug"], "next_title": html.escape(nxt["title"]),
                 "stack": "".join(f"<li>{html.escape(s.strip())}</li>" for s in c["stack"].split(","))}.items():
        page = page.replace("{{" + k + "}}", v)
    (ROOT / f"{slug}.html").write_text(page)
    cls = ' class="small"' if slug in SMALL else ""
    rows.append(f'<li{cls}><a href="{slug}.html"><span class="n">{i+1:02d}</span><h3>{esc["title"]}</h3>'
                f'<span class="eyebrow">{esc["tag"]}</span><p>{esc["summary"]}</p></a></li>')

idx = ROOT / "index.html"
s = idx.read_text()
s = re.sub(r'(<ol class="cases">).*?(</ol>)', lambda m: m[1] + "\n" + "\n".join(rows) + "\n" + m[2], s, flags=re.S)
idx.write_text(s)
urls = ["", *(f"{s}.html" for s in ORDER), "demo.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>https://kevin-h2r.github.io/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print("built", len(rows), "case studies")
