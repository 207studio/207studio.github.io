import json
import struct
import sys
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True
from parts import ROOT, comparator

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_products/compare.json"
T = {
    "title": {"en": "Side by side with Hancom 한글.", "ko": "한글 12.30과 나란히."},
    "hint": {"en": "Drag the handle to move between the two outputs.", "ko": "손잡이를 밀어 두 출력을 비교해 보세요."},
    "docs": {"en": "Sample documents", "ko": "예시 문서"},
    "scale": {"en": "View", "ko": "보기"},
    "close": {"en": "Close-up", "ko": "확대"},
    "whole": {"en": "Whole page", "ko": "쪽 전체"},
    "page": {"en": "page", "ko": "쪽"},
    "file": {"en": "Sample .hwpx", "ko": "예시 .hwpx"},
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


def alt(key, sample, data, lang):
    who = {**data[key], **sample[key + "_meta"]}
    return f'{who["label"][lang]} {who["version"][lang]}: {sample["title"][lang]}, {T["page"][lang]} {sample["page"]}'


def source(key, sample, data, lang):
    who = {**data[key], **sample[key + "_meta"]}
    return (f'<li><b>{escape(who["label"][lang])} {escape(who["version"][lang])}</b><span class="compare-made">{escape(who["made"][lang])}</span>'
            f'<span class="compare-files"><a class="text-link" href="{escape(sample[key + "_pdf"])}" target="_blank" rel="noopener">PDF</a>'
            f'<a class="text-link" href="{escape(sample[key])}" target="_blank" rel="noopener">PNG</a></span></li>')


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
        note = f'<p class="compare-note">{escape(s["note"][lang])}</p>' if s.get("note") else ""
        view = comparator(s["hancom"], s["ttoryeot"], (alt("hancom", s, data, lang), alt("ttoryeot", s, data, lang)), lang, a, s["id"])
        out.append(f'<div class="compare-page" data-compare-page><h3 class="compare-name">{escape(s["title"][lang])}</h3>{view}'
                   f'<div class="compare-info">{note}<ul class="compare-sources">{source("hancom", s, data, lang)}{source("ttoryeot", s, data, lang)}'
                   f'<li><b>{T["file"][lang]}</b><span class="compare-files"><a class="text-link" href="{escape(s["file"])}" download>{escape(s["file"].rsplit("/", 1)[1])}</a></span></li></ul></div></div>')
    tabs = "".join(f'<button type="button" aria-pressed="{str(not n).lower()}">{escape(s["title"][lang])}</button>' for n, s in enumerate(samples))
    scales = "".join(f'<button type="button" value="{key}" aria-pressed="{str(key == "close").lower()}">{T[key][lang]}</button>' for key in ("close", "whole"))
    return f'''<section class="compare" id="compare" aria-labelledby="compare-title" data-compare data-scale="close"><div class="wrap">
<header class="sec-head sec-head-center"><h2 id="compare-title">{T["title"][lang]}</h2><p>{escape(data["caption"][lang])} <span class="js-only">{T["hint"][lang]}</span></p></header>
<div class="compare-bar js-only"><div class="seg" role="group" aria-label="{T["docs"][lang]}" data-compare-tabs>{tabs}</div><div class="seg" role="group" aria-label="{T["scale"][lang]}" data-compare-scale>{scales}</div></div>
<div class="compare-pages">{"".join(out)}</div>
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
