import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAR_PATH = "M12 1c.4 5.6 2.6 8 11 11-8.4 3-10.6 5.4-11 11-.4-5.6-2.6-8-11-11 8.4-3 10.6-5.4 11-11z"
DIEUT = "h84v25h-58v70h58v25h-84z"

FIGURES = {
    "ttoryeot": f'<path class="fa" d="M36 40{DIEUT}"/><path class="fb" d="M82 40{DIEUT}"/>',
    "byeolchae": '<path class="sb" stroke-width="30" d="M22 116 100 46l78 70"/><path class="fa" d="M100 50l15.5 34.7 37.8 4-28.3 25.4 8 37.2-33-19-33 19 8-37.2-28.3-25.4 37.8-4z"/>',
    "chalkieboard": '<path class="fb" d="M30 46h140v96H30z"/><path class="sa round-line" stroke-width="17" d="M12 132C44 44 70 50 80 98s34 62 60 4 34-54 50-50"/>',
    "pairy": '<path class="fb" d="M18 38h138v96H18z"/><path class="fa" d="M104 78h78v88h-78z"/>',
    "checkyboard": '<circle class="sb" stroke-width="26" cx="82" cy="100" r="50"/><path class="sa" stroke-width="26" d="M74 54l92 92M166 54l-92 92"/>',
    "stonewars": '<circle class="fa" cx="36" cy="164" r="27"/><circle class="fb" cx="68" cy="132" r="27"/><circle class="fa" cx="100" cy="100" r="27"/><circle class="fb" cx="132" cy="68" r="27"/><circle class="fa" cx="164" cy="36" r="27"/>',
    "engine": f'<path class="sb" stroke-width="24" d="M68 40h100v120H68z"/><path class="fa" d="M16 40{DIEUT}"/>',
    "studio": f'<g transform="translate(-4 4) scale(8)"><path class="fa" d="{STAR_PATH}"/><path class="fb" transform="translate(2)" d="{STAR_PATH}"/></g>',
    "gas-island-play": '<circle class="fa" cx="74" cy="122" r="52"/><circle class="fb" cx="130" cy="92" r="42"/><circle class="fa" cx="106" cy="38" r="18"/>',
    "eco-rescue": '<path class="fb" d="M100 24l82 142H18z"/><circle class="fa" cx="100" cy="118" r="46"/>',
    "polar-bear-guard": '<circle class="fa" cx="120" cy="72" r="46"/><path class="fb" d="M14 110l56-24 46 18 70-10-22 76H38z"/>',
    "orbit-gate-academy": '<circle class="fa" cx="100" cy="100" r="46"/><ellipse class="sb" stroke-width="17" cx="100" cy="100" rx="84" ry="27" transform="rotate(-24 100 100)"/>',
    "ongi-postbox": '<path class="fb" d="M20 48h160v108H20z"/><path class="fa" d="M20 48h160l-80 76z"/>',
    "toto-class": '<path class="fa" d="M10 156L62 44h42L52 156z"/><path class="fb" d="M52 156l52-112h42L94 156z"/><path class="fa" d="M94 156l52-112h42l-52 112z"/><path class="fb" d="M36 100h130v18H28z"/>',
    "aether": '<path class="sb" stroke-width="13" d="M58 100h130M58 100l118-56M58 100l118 56M58 100l78-84M58 100l78 84"/><circle class="fa" cx="58" cy="100" r="42"/>',
    "houston": '<path class="fa" d="M22 36l104 64-104 64z"/><path class="fb" d="M76 36l104 64-104 64z"/>',
    "vein": '<path class="sb" stroke-width="24" d="M100 184v-70L42 34"/><path class="sa" stroke-width="24" d="M100 184v-70l58-80"/>',
    "word": '<path class="sa" stroke-width="24" d="M18 44l46 104 46-104"/><path class="sb" stroke-width="24" d="M90 44l46 104 46-104"/>',
    "starfall": '<path class="fb" d="M64 48v124l31-28 21 46 23-11-21-45 42-3z"/><path class="fa" d="M64 4c2 32 12 42 44 44-32 2-42 12-44 44-2-32-12-42-44-44 32-2 42-12 44-44z"/>',
}

BRAND = (
    '<svg viewBox="-3 0 30 24" aria-hidden="true" focusable="false">'
    f'<path class="fa" d="{STAR_PATH}"/><path class="fb" d="{STAR_PATH}"/></svg>'
)


def figure(name, css_class="fig"):
    return f'<svg class="{css_class}" viewBox="0 0 200 200" aria-hidden="true" focusable="false">{FIGURES[name]}</svg>'


def replace_block(text, name, html):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"expected one {name} marker pair")
    before, _, rest = text.partition(start)
    _, found, after = rest.partition(end)
    if not found:
        raise ValueError(f"{name} end marker precedes start")
    return f"{before}{start}\n{html}\n{end}{after}"


def registered(text):
    return f'<span class="reg" data-t="{escape(text)}">{escape(text)}</span>'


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


OVERPRINT = {
    "ko": {
        "label": "가정통신문 한 쪽을 한글 12.30과 또렷으로 각각 그려 서로 다른 색 잉크로 겹쳐 찍은 모습. 두 결과가 일치해 거의 모든 글자와 표 선에서 색이 사라진다.",
        "hancom": "한글 12.30",
        "both": "겹침",
        "ttoryeot": "또렷",
        "views": "보이는 판",
        "grip": "또렷 판을 움직여 어긋나게 하기. 방향키로 1pt씩 움직이고, 손을 떼면 제자리로 돌아갑니다.",
        "hint": "끌어서 어긋나게 해 보세요",
        "gap": "이 쪽에서 가장 크게 어긋난 곳",
        "gap_link": "비교 과정 보기",
        "href": "/ko/ttoryeot/#compare",
    },
    "en": {
        "label": "One page of a Korean school notice drawn by Hancom 한글 12.30 and by Ttoryeot, printed over each other in two ink colours. The two agree, so the colour disappears from nearly every letter and table rule.",
        "hancom": "한글 12.30",
        "both": "Overprint",
        "ttoryeot": "Ttoryeot",
        "views": "Visible plate",
        "grip": "Move the Ttoryeot plate out of register. Arrow keys move it 1 pt; let go and it returns.",
        "hint": "Drag to pull them apart",
        "gap": "Widest gap on this page",
        "gap_link": "How we compared",
        "href": "/ttoryeot/#compare",
    },
}
GRIP = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="10"/><path d="M20 2v36M2 20h36"/></svg>'


def overprint(lang):
    t = OVERPRINT[lang]
    views = "".join(
        f'<button type="button" data-op-view="{key}" aria-pressed="{str(key == "both").lower()}"><i class="ink ink-{key}" aria-hidden="true"></i>{escape(t[key])}</button>'
        for key in ("hancom", "both", "ttoryeot")
    )
    return f'''<div class="op" data-op data-view="both">
<div class="op-stage" data-op-stage>
<div class="op-sheet" role="img" aria-label="{escape(t["label"])}"><div class="op-plate op-a"></div><div class="op-plate op-b"></div><i class="op-spot"></i></div>
</div>
<div class="op-controls js-only"><div class="op-views" role="group" aria-label="{t["views"]}">{views}</div>
<button type="button" class="op-grip" data-op-grip aria-label="{escape(t["grip"])}">{GRIP}<span class="op-read" data-op-read data-hint="{escape(t["hint"])}">{escape(t["hint"])}</span></button></div>
<figure class="op-loupe"><div class="op-lens" aria-hidden="true"><div class="op-mark op-a"></div><div class="op-mark op-b"></div></div>
<figcaption><b>0.33 pt</b><span>{escape(t["gap"])}</span><a href="{t["href"]}">{escape(t["gap_link"])}</a></figcaption></figure>
</div>'''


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
