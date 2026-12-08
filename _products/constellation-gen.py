import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "_products/constellation-download.json").read_text(encoding="utf-8"))
PAGE = next(a["page"] for a in json.loads((ROOT / "_products/apps.json").read_text(encoding="utf-8"))["apps"] if a["id"] == "byeolchae")
START, END = "  <!-- constellation-download:start -->\n", "  <!-- constellation-download:end -->"


def downloads(lang):
    items = DATA["downloads"]
    first = items[0]
    rows = "".join(
        f'<li><a href="{escape(d["href"])}" data-tt-os="{d["os"]}" data-tt-button="{escape(d["button"][lang])}">'
        f'<b>{escape(d["name"][lang])}</b><span>{escape(d["detail"][lang])}</span></a>'
        + (f'<p class="tt-dl-note">{escape(d["note"][lang])}</p>' if d.get("note") else "")
        + "</li>"
        for d in items)
    releases, sums = DATA["releases"], DATA["checksums"]
    return (f'<div class="tt-dl-block">'
            f'<div class="tt-dl" data-tt-dl>'
            f'<a class="btn btn-primary tt-dl-main" data-tt-main href="{escape(first["href"])}">'
            f'<span data-tt-label>{escape(first["button"][lang])}</span> <span class="btn-arrow" aria-hidden="true">↓</span></a>'
            f'<details class="tt-dl-more"><summary>{escape(DATA["more"][lang])}</summary><ul>{rows}</ul></details>'
            f'</div>'
            f'<p class="tt-dl-sums"><a href="{escape(sums["href"])}">{escape(sums[lang])}'
            f' <span aria-hidden="true">↗</span></a></p>'
            f'<p class="tt-dl-sums"><a href="{escape(releases["href"])}" target="_blank" rel="noopener">{escape(releases[lang])}'
            f' <span aria-hidden="true">↗</span></a></p>'
            f'</div>')


def render(lang):
    return (f'  <section class="tt" id="download" aria-labelledby="download-title">\n'
            f'    <div class="wrap">\n'
            f'      <p class="eyebrow">{escape(DATA["eyebrow"][lang])}</p>\n'
            f'      <h2 id="download-title">{escape(DATA["title"][lang])}</h2>\n'
            f'      <div class="tt-body tt-text">\n'
            f'        <div class="tt-copy"><p class="tt-lead">{escape(DATA["lead"][lang])}</p>{downloads(lang)}</div>\n'
            f'      </div>\n'
            f'    </div>\n'
            f'  </section>\n')


def write(path, lang):
    text = path.read_text(encoding="utf-8")
    i, j = text.index(START) + len(START), text.index(END)
    path.write_text(text[:i] + render(lang) + text[j:], encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


write(ROOT / PAGE["href"].strip("/") / "index.html", "en")
write(ROOT / PAGE["href_ko"].strip("/") / "index.html", "ko")
