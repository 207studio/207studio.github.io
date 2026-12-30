import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = '<img src="/assets/logo.svg" width="26" height="26" alt="">'
INSET_ICONS = {"/assets/apps/checkyboard/icon-216.webp"}


def app_icon(src, size=""):
    natural = 168 if "168" in src else 216
    classes = " ".join(filter(None, ("app-icon", f"app-icon-{size}" if size else "", "app-icon-inset" if src in INSET_ICONS else "")))
    return f'<span class="{classes}"><img src="{escape(src)}" width="{natural}" height="{natural}" alt="" decoding="async"></span>'


def studio_mark():
    return '<span class="app-icon app-icon-hero app-icon-studio"><img src="/assets/logo.svg" width="512" height="512" alt=""></span>'


def replace_block(text, name, html):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"expected one {name} marker pair")
    before, _, rest = text.partition(start)
    _, found, after = rest.partition(end)
    if not found:
        raise ValueError(f"{name} end marker precedes start")
    return f"{before}{start}\n{html}\n{end}{after}"


def desktop_downloads(name):
    data = json.loads((ROOT / f"_products/{name}").read_text(encoding="utf-8"))
    return {item["os"]: item for item in data["downloads"] if item["os"] in ("mac", "windows")}


def os_button(name, lang, css_class="btn btn-primary", prefix=""):
    items = desktop_downloads(name)
    attrs = " ".join(
        f'data-href-{os}="{escape(items[os]["href"])}" data-label-{os}="{escape(prefix + items[os]["button"][lang])}"'
        for os in ("mac", "windows")
    )
    first = items["mac"]
    return f'<a class="{css_class}" data-os-dl {attrs} href="{escape(first["href"])}"><span data-os-label>{escape(prefix + first["button"][lang])}</span></a>'


def copy_block(code, lang, label=""):
    copy, copied = ("복사", "복사됨") if lang == "ko" else ("Copy", "Copied")
    head = f'<span class="term-label">{escape(label)}</span>' if label else ""
    return (
        f'<div class="term" data-copy><div class="term-bar">{head}'
        f'<button type="button" class="term-copy js-only" data-copy-button data-done="{copied}">{copy}</button></div>'
        f'<pre tabindex="0"><code>{escape(code)}</code></pre></div>'
    )


COMPARATOR = {
    "ko": {
        "grip": "비교 손잡이. 왼쪽은 한글 12.30, 오른쪽은 또렷입니다. 방향키로 움직입니다.",
        "hancom": "한글 12.30",
        "ttoryeot": "또렷",
    },
    "en": {
        "grip": "Comparison handle. Hancom 한글 12.30 is on the left and Ttoryeot on the right. Use the arrow keys to move it.",
        "hancom": "한글 12.30",
        "ttoryeot": "Ttoryeot",
    },
}
HANDLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 7.5 5 12l4.5 4.5M14.5 7.5 19 12l-4.5 4.5"/></svg>'


def comparator(hancom, ttoryeot, alts, lang, size=(1240, 1754), sample="notice", eager=False):
    t = COMPARATOR[lang]
    width, height = size
    loading = "" if eager else ' loading="lazy"'
    layers = "".join(
        f'<div class="cmp-layer cmp-{name}"><img src="{escape(src)}" width="{width}" height="{height}" alt="{escape(alt)}" decoding="async" draggable="false"{loading}></div>'
        for name, src, alt in (("a", hancom, alts[0]), ("b", ttoryeot, alts[1]))
    )
    return (
        f'<div class="cmp" data-cmp data-sample="{escape(sample)}">'
        f'<div class="cmp-tags"><span class="cmp-tag cmp-tag-a">{escape(t["hancom"])}</span><span class="cmp-tag cmp-tag-b">{escape(t["ttoryeot"])}</span></div>'
        f'<div class="cmp-view">{layers}'
        f'<input class="cmp-range js-only" type="range" min="0" max="100" step="1" value="50" aria-label="{escape(t["grip"])}">'
        f'<span class="cmp-line" aria-hidden="true"><i>{HANDLE}</i></span></div></div>'
    )


METRICS = {
    "ko": (
        ("0.33", "pt", "가정통신문 예시에서 한글 12.30과 가장 크게 벌어진 위치 차이. 약~0.1~mm입니다."),
        ("7", "ms", "이미지 80장이 든 문서의 이미지를 불러오는 시간. 이전에는 196~ms였습니다."),
        ("125", "MB", "대형 문서를 20회 연속으로 열 때의 최대 메모리."),
        ("무료", "", "macOS·Windows 데스크톱 앱. 서버용 엔진은 Linux Docker로 제공합니다."),
    ),
    "en": (
        ("0.33", "pt", "The widest position offset from 한글 12.30 on the school notice. About 0.1~mm."),
        ("7", "ms", "To load the images in an 80-image document. It used to take 196~ms."),
        ("125", "MB", "Peak memory across 20 consecutive opens of large documents."),
        ("Free", "", "Desktop app for macOS and Windows. The server engine ships as a Linux Docker image."),
    ),
}


def metrics(lang):
    rows = "".join(
        f'<div><dt>{escape(value)}{f"<small>{escape(unit)}</small>" if unit else ""}</dt><dd>{escape(what).replace("~", "&nbsp;")}</dd></div>'
        for value, unit, what in METRICS[lang]
    )
    return f'<dl class="metrics">{rows}</dl>'


def split(title, body, section_id="", css_class="split"):
    anchor = f' id="{section_id}"' if section_id else ""
    return f'<section class="{css_class} wrap"{anchor}><h2>{escape(title)}</h2><div class="split-body">{body}</div></section>'


def file_rows(items, lang):
    return "".join(
        f'<li><a href="{escape(d["href"])}" data-tt-os="{d["os"]}" data-tt-button="{escape(d["button"][lang])}">'
        f'<b>{escape(d["name"][lang])}</b><span>{escape(d["detail"][lang])}</span></a>'
        + (f'<p class="tt-dl-note">{escape(d["note"][lang])}</p>' if d.get("note") else "")
        + "</li>"
        for d in items
    )


def main_download(name, lang):
    item = desktop_downloads(name)["mac"]
    return (
        f'<a class="btn btn-primary" data-tt-main href="{escape(item["href"])}">'
        f'<span data-tt-label>{escape(item["button"][lang])}</span></a>'
    )
