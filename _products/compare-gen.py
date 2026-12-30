import json
import struct
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_products/compare.json"
T = {
    "title": {"en": "The same file, twice.", "ko": "같은 파일, 두 번."},
    "hint": {"en": "Move over either page to enlarge the same spot from both, and see them overprinted.", "ko": "어느 쪽이든 짚어 보세요. 양쪽의 같은 자리를 확대하고, 겹쳐 찍어 보여 줍니다."},
    "both": {"en": "Overprinted", "ko": "겹침"},
    "docs": {"en": "Sample documents", "ko": "예시 문서"},
    "full": {"en": "Full size", "ko": "원본 크기"},
    "page": {"en": "page", "ko": "쪽"},
    "file": {"en": "Sample file (.hwpx)", "ko": "예시 파일(.hwpx)"},
    "pdf": {"en": "PDF", "ko": "PDF"},
    "how": {"en": "How these were made", "ko": "만든 방법"},
}


def image_size(path):
    data = path.read_bytes()[:64]
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        if data[12:16] == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if data[12:16] == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if data[12:16] == b"VP8L":
            b = int.from_bytes(data[21:25], "little")
            return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    raise SystemExit(f"{path}: only PNG or WebP renders are supported")


def site_file(src):
    path = ROOT / src.lstrip("/")
    if not src.startswith("/assets/apps/ttoryeot/compare/") or not path.is_file():
        raise SystemExit(f"missing or misplaced file: {src}")
    return path


def side(key, sample, data, lang, size):
    who = {**data[key], **sample[key + "_meta"]}
    label = (f'<b>{escape(who["label"][lang])}</b> <span>{escape(who["version"][lang])}</span>'
             f'<span class="compare-made">{escape(who["made"][lang])}</span>')
    alt = f'{who["label"][lang]} {who["version"][lang]}: {sample["title"][lang]}, {T["page"][lang]} {sample["page"]}'
    w, h = size
    return (f'<figure class="compare-side" data-side="{key}">'
            f'<figcaption>{label}</figcaption>'
            f'<div class="compare-shot"><img src="{escape(sample[key])}" width="{w}" height="{h}" alt="{escape(alt)}" loading="lazy" decoding="async"></div>'
            f'<p class="compare-links"><a href="{escape(sample[key])}" target="_blank" rel="noopener">{T["full"][lang]}</a>'
            f'<a href="{escape(sample[key + "_pdf"])}" target="_blank" rel="noopener">{T["pdf"][lang]}</a></p>'
            f'</figure>')


def render(data, lang):
    samples = data.get("samples") or []
    if not samples:
        return ""
    out = []
    for s in samples:
        a, b = image_size(site_file(s["hancom"])), image_size(site_file(s["ttoryeot"]))
        if a != b:
            raise SystemExit(f'{s["id"]}: renders differ in size {a} vs {b}; export both at the same pixel size')
        for k in ("file", "hancom_pdf", "ttoryeot_pdf"):
            site_file(s[k])
        fx, fy = s["focus"]
        out.append(f'<div class="compare-page" data-compare-page data-focus="{fx} {fy}" data-n="{escape(s["id"])}">'
                   f'<p class="compare-note"><b>{escape(s["title"][lang])}</b> {escape(s["note"][lang]) if s.get("note") else ""} '
                   f'<a class="text-link" href="{escape(s["file"])}" download>{T["file"][lang]}</a></p>'
                   f'<div class="compare-pair" tabindex="0" aria-describedby="compare-hint">{side("hancom", s, data, lang, a)}{side("ttoryeot", s, data, lang, b)}</div>'
                   f'</div>')
    names = {key: escape(data[key]["label"][lang]) for key in ("hancom", "ttoryeot")}
    lens = (
        '<div class="compare-lens" data-compare-lens aria-hidden="true">'
        '<div class="lens lens-both"><span class="lens-ply lens-a"><i data-pane="hancom"></i></span><span class="lens-ply lens-b"><i data-pane="ttoryeot"></i></span>'
        f'<b>{T["both"][lang]}</b></div>'
        f'<div class="lens"><i data-pane="hancom"></i><b>{names["hancom"]}</b></div>'
        f'<div class="lens"><i data-pane="ttoryeot"></i><b>{names["ttoryeot"]}</b></div></div>'
    )
    tabs = "".join(f'<button type="button" data-n="{escape(s["id"])}">{escape(s["title"][lang])}</button>' for s in samples)
    return f'''<section class="compare" id="compare" aria-labelledby="compare-title" data-compare><div class="wrap">
<header class="compare-head"><h2 id="compare-title">{T["title"][lang]}</h2><div><p>{escape(data["caption"][lang])}</p><p class="js-only" id="compare-hint">{T["hint"][lang]}</p></div></header>
<div class="compare-tabs js-only" role="group" aria-label="{T["docs"][lang]}" data-compare-tabs>{tabs}</div>
<div class="compare-body"><div class="compare-pages">{"".join(out)}</div>{lens}</div>
<details class="compare-how"><summary>{T["how"][lang]}</summary><p>{escape(data["method"][lang])}</p></details>
</div></section>
'''


def write(path, lang, data):
    text = path.read_text(encoding="utf-8")
    start, end = "<!-- compare:start -->\n", "<!-- compare:end -->"
    i, j = text.index(start) + len(start), text.index(end)
    path.write_text(text[:i] + render(data, lang) + text[j:], encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


data = json.loads(DATA.read_text(encoding="utf-8"))
write(ROOT / "ttoryeot/index.html", "en", data)
write(ROOT / "ko/ttoryeot/index.html", "ko", data)
