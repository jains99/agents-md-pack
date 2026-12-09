#!/usr/bin/env python3
"""Build docs/index.html from docs/tips.json.

Run after editing tips.json. No build step otherwise: the generated page is
committed, so GitHub Pages can serve docs/ as-is.
"""
import html
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))


def esc(s):
    return html.escape(str(s), quote=True)


def links_html(tip):
    out = [f'<a href="{esc(l["url"])}" target="_blank" rel="noopener">{esc(l["label"])}</a>' for l in tip.get("links", [])]
    return " ".join(out)


def card(tip):
    steps = "".join(f"<li>{esc(s)}</li>" for s in tip["steps"])
    status = {"done": "Done", "scheduled": "Scheduled", "idea": "Idea"}.get(tip.get("status", "idea"), tip.get("status", "idea"))
    links = f'<p class="links">{links_html(tip)}</p>' if tip.get("links") else ""
    return f'''<article class="card" id="tip-{esc(tip["id"])}" data-category="{esc(tip["category"])}">
      <header><span class="tag">{esc(tip["category"])}</span><span class="status">{esc(status)}</span><time>{esc(tip.get("date", ""))}</time></header>
      <h2>{esc(tip["title"])}</h2>
      <p>{esc(tip["summary"])}</p>
      <ol>{steps}</ol>
      <p class="effect"><strong>Expected effect.</strong> {esc(tip["effect"])}</p>
      <p class="meta"><span><strong>Cost:</strong> {esc(tip["cost"])}</span><span><strong>Time:</strong> {esc(tip["time"])}</span></p>
      {links}
    </article>'''


def main():
    path = os.path.join(BASE, "tips.json")
    with open(path, encoding="utf-8") as fh:
        tips = json.load(fh)["tips"]
    cat_order = ["Launch", "Listed", "Alive", "Contributions", "Paid"]
    sections = ""
    for cat in cat_order:
        items = [t for t in tips if t["category"] == cat]
        if items:
            sections += f'<section id="cat-{esc(cat.lower())}"><h2 class="cat">{esc(cat)} <span>({len(items)})</span></h2>' + "\n".join(card(t) for t in items) + "</section>"
    index_items = "".join(f'<li><a href="#tip-{esc(t["id"])}">{esc(t["title"])}</a> <span>{esc(t["category"])}</span></li>' for t in tips)
    page = PAGE.replace("__INDEX__", index_items).replace("__SECTIONS__", sections)
    out = os.path.join(BASE, "index.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"wrote {out} ({len(page)} bytes, {len(tips)} tips)")


PAGE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>GitHub growth tips for agents-md-pack</title>
<meta name="description" content="Every growth tactic for jains99/agents-md-pack in one place: launch, listings, contributions, paid options. Updated as new tactics arrive.">
<meta property="og:title" content="GitHub growth tips for agents-md-pack">
<meta property="og:description" content="Launch, listing, contribution and paid tactics for growing a GitHub repo, consolidated and kept current.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://github.com/jains99/agents-md-pack/blob/main/docs/index.html">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect width=%22100%22 height=%22100%22 rx=%2220%22 fill=%22%2324b26a%22/><text x=%2250%22 y=%2268%22 font-size=%2252%22 text-anchor=%22middle%22 fill=%22white%22 font-family=%22sans-serif%22 font-weight=%22bold%22>g</text></svg>">
<style>
:root{--bg:#0d1117;--card:#161b22;--text:#e6edf3;--muted:#9aa7b4;--accent:#3fb950;--border:#30363d;--link:#58a6ff}
@media(prefers-color-scheme:light){:root{--bg:#fff;--card:#f6f8fa;--text:#1f2328;--muted:#59636e;--accent:#1a7f37;--border:#d1d9e0;--link:#0969da}}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.65}
main{max-width:720px;margin:0 auto;padding:24px 18px 64px}
h1{font-size:clamp(26px,6vw,38px);line-height:1.15;margin:8px 0 8px}
.sub{color:var(--muted);margin:0 0 4px}.meta-line{color:var(--muted);font-size:14px;margin:0 0 20px}
a{color:var(--link)}code{background:var(--card);padding:2px 6px;border-radius:6px;font-size:.92em}
nav{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px 20px;margin:16px 0 28px}
nav h2{font-size:16px;margin:0 0 8px}nav ul{margin:0;padding-left:18px}nav li{margin:3px 0}nav span{color:var(--muted);font-size:13px}
h2.cat{font-size:20px;margin:34px 0 12px}h2.cat span{color:var(--muted);font-size:15px;font-weight:400}
.card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:18px 20px;margin:14px 0}
.card header{display:flex;gap:8px;align-items:center;font-size:13px}.tag{background:var(--accent);color:#fff;padding:2px 9px;border-radius:999px;font-weight:600}.status{border:1px solid var(--border);padding:2px 9px;border-radius:999px;color:var(--muted)}time{color:var(--muted)}
.card h2{font-size:19px;margin:10px 0 6px;line-height:1.3}.card p{margin:8px 0}.card ol{margin:8px 0;padding-left:22px}.card li{margin:4px 0}
.effect{border-left:3px solid var(--accent);padding-left:12px}.meta span{margin-right:16px}.meta{color:var(--muted);font-size:14px}.links a{margin-right:14px}
footer{color:var(--muted);font-size:14px;margin-top:36px}
</style></head><body><main>
<h1>GitHub growth tips</h1>
<p class="sub">Every tactic for growing <a href="https://github.com/jains99/agents-md-pack">jains99/agents-md-pack</a>, in one place. New tactics are added as they are found, and the page is reorganised as better ones arrive.</p>
<p class="meta-line" id="updated"></p>
<nav><h2>All tactics</h2><ul>__INDEX__</ul></nav>
__SECTIONS__
<footer><p>Maintained alongside <a href="https://github.com/jains99/agents-md-pack">agents-md-pack</a>. Source of truth: <code>docs/tips.json</code> in the repo. Page updated <span id="updated2"></span>.</p></footer>
<script>var d=document.lastModified;document.getElementById('updated').textContent='Last updated '+d;document.getElementById('updated2').textContent=d;</script>
</main></body></html>'''

if __name__ == "__main__":
    main()
