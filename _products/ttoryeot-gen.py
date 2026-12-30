import json
import sys
from html import escape

sys.dont_write_bytecode = True
from parts import ROOT, copy_block, file_rows, replace_block

DATA = json.loads((ROOT / "_products/ttoryeot-desktop.json").read_text(encoding="utf-8"))
T = {
    "ko": {"download": "내려받기", "features": "할 수 있는 일", "cli": "CLI·MCP", "mcp": "MCP 서버 켜기"},
    "en": {"download": "Download", "features": "What it does", "cli": "CLI and MCP", "mcp": "Start the MCP server"},
}


def features(lang):
    groups = []
    for group in DATA["groups"]:
        points = "".join(f"<li>{escape(p[lang])}</li>" for p in DATA["points"] if p["group"] == group["id"])
        groups.append(f'<div class="feature"><h3>{escape(group[lang])}</h3><ul>{points}</ul></div>')
    return "".join(groups)


def downloads(lang):
    sums = DATA["checksums"]
    return (
        f'<div class="tt-dl" data-tt-dl>'
        f'<ul class="files">{file_rows(DATA["downloads"], lang)}</ul>'
        f'<p class="tt-dl-sums"><a href="{escape(sums["href"])}">{escape(sums[lang])}</a></p>'
        f'<p class="tt-dl-sums" data-tt-windows-sums hidden><a>{escape(DATA["windows_checksums"][lang])}</a></p>'
        f'<script src="/assets/ttoryeot-windows-release.js" defer></script></div>'
    )


def render(lang):
    t, source = T[lang], DATA["open_source"]
    links = "".join(f'<a class="text-link" href="{escape(l["href"])}">{escape(l[lang])}</a>' for l in source["links"])
    return f'''<section class="split wrap" id="features"><h2>{t["features"]}</h2><div class="split-body features">{features(lang)}</div></section>
<section class="split wrap" id="cli-mcp"><h2>{t["cli"]}</h2><div class="split-body">{copy_block("ttoryeot mcp", lang, t["mcp"])}<p>{escape(source[lang])}</p><p class="links">{links}</p></div></section>
<section class="split wrap" id="ttoryeot"><h2>{t["download"]}</h2><div class="split-body"><p class="split-lead">{escape(DATA["lead"][lang])}</p>{downloads(lang)}</div></section>'''


for path, lang in (("ttoryeot/index.html", "en"), ("ko/ttoryeot/index.html", "ko")):
    page = ROOT / path
    page.write_text(replace_block(page.read_text(encoding="utf-8"), "ttoryeot", render(lang)), encoding="utf-8")
    print("wrote", path)
