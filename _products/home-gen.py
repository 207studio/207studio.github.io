import sys
from html import escape

sys.dont_write_bytecode = True
from chrome import APPS, CLASSROOM, OSS, ROOT, href_for, link_attrs

PAIRY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="2.5" y="4.5" width="13.5" height="10" rx="2"/><path d="M6.5 18h5.5"/><rect x="15.5" y="9" width="6" height="10.5" rx="1.5"/></svg>'


def replace_block(text, name, html):
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"expected one {name} marker pair")
    before, _, rest = text.partition(start)
    _, found, after = rest.partition(end)
    if not found:
        raise ValueError(f"{name} end marker precedes start")
    return f"{before}{start}\n{html}\n{end}{after}"


def tile_html(app, lang):
    if app["id"] == "pairy":
        return f'<span class="tile" aria-hidden="true">{PAIRY_SVG}</span>'
    icon = app.get("icon")
    if icon:
        size = 62 if app.get("featured") else 54
        return f'<span class="tile"><img src="{escape(icon)}" alt="" width="{size}" height="{size}" loading="lazy" decoding="async"></span>'
    mono = app.get("monogram", {}).get(lang) or app["name"][lang][0]
    return f'<span class="tile" aria-hidden="true">{escape(mono)}</span>'


def app_card(app, lang):
    featured = bool(app.get("featured"))
    cls = "app-card app-card-featured" if featured else "app-card"
    name = escape(app["name"][lang])
    sub = escape(app["sub"][lang])
    status = escape(app["status"])
    tag = escape(app["tag"][lang])
    line = escape(app["line"][lang])
    page_href = href_for(app["page"], lang)
    page_label = escape(app["page"][lang])
    page_arrow = "↗" if page_href.startswith("http") else "→"

    specs_html = ""
    if app.get("specs"):
        items = "".join(f"<li>{escape(s)}</li>" for s in app["specs"][lang])
        specs_html = f'<ul class="app-specs">{items}</ul>'

    actions = []
    if app.get("home_install") and app.get("link"):
        link_href = href_for(app["link"], lang)
        actions.append(
            f'<a class="btn btn-primary btn-small"{link_attrs(link_href)}>{escape(app["link"][lang])} ↗</a>'
        )
        actions.append(
            f'<a class="app-link"{link_attrs(page_href)}>{page_label} {page_arrow}</a>'
        )
    elif app.get("secondary"):
        sec = app["secondary"]
        sec_href = href_for(sec, lang)
        actions.append(
            f'<a class="btn btn-primary btn-small"{link_attrs(page_href)}>{page_label} {page_arrow}</a>'
        )
        actions.append(
            f'<a class="btn btn-small"{link_attrs(sec_href)}>{escape(sec[lang])} →</a>'
        )
    else:
        actions.append(
            f'<a class="app-link"{link_attrs(page_href)}>{page_label} {page_arrow}</a>'
        )
        if app.get("link"):
            link_href = href_for(app["link"], lang)
            actions.append(
                f'<a class="app-link app-link-muted"{link_attrs(link_href)}>{escape(app["link"][lang])} ↗</a>'
            )

    return (
        f'<article class="{cls}">'
        f'<div class="app-card-top">'
        f'<div class="app-card-head">{tile_html(app, lang)}<div><h3>{name}</h3><p class="app-sub">{sub}</p></div></div>'
        f'<span class="chip" data-status="{status}"><i class="dot"></i>{tag}</span>'
        f'</div>'
        f'<p class="app-line">{line}</p>'
        f'{specs_html}'
        f'<div class="app-foot">{"".join(actions)}</div>'
        f'</article>'
    )


def render_apps(lang):
    featured = [app_card(a, lang) for a in APPS if a.get("featured")]
    rest = [app_card(a, lang) for a in APPS if not a.get("featured")]
    return (
        f'<div class="app-featured">{"".join(featured)}</div>\n'
        f'<div class="app-grid">{"".join(rest)}</div>'
    )


def render_classroom(lang):
    cards = []
    for item in CLASSROOM:
        cards.append(
            f'<a class="game-card"{link_attrs(item["href"])}>'
            f'<div class="game-top"><span class="game-tag">{escape(item["tag"][lang])}</span><span class="game-go" aria-hidden="true">↗</span></div>'
            f'<h3>{escape(item["name"][lang])}</h3>'
            f'<p class="game-desc">{escape(item["desc"][lang])}</p>'
            f'<span class="game-path">{escape(item["path"])}</span>'
            f'</a>'
        )
    return f'<div class="game-grid">{"".join(cards)}</div>'


def render_oss(lang):
    rows = []
    for item in OSS:
        links = "".join(
            f'<a class="btn btn-small"{link_attrs(l["href"])}>{escape(l[lang])} ↗</a>'
            for l in item["links"]
        )
        rows.append(
            f'<article class="oss-row">'
            f'<div class="oss-id"><h3 class="oss-name">{escape(item["name"])}</h3><span class="oss-stack">{escape(item["stack"])}</span></div>'
            f'<div><p class="oss-desc">{escape(item["desc"][lang])}</p><p class="oss-metric">{escape(item["metric"])}</p></div>'
            f'<div class="oss-links">{links}</div>'
            f'</article>'
        )
    note_text = (
        '또렷의 핵심 HWP/HWPX 파서·렌더러·CLI·MCP 서버도 AGPL-3.0 오픈소스로 공개되어 있습니다.'
        if lang == "ko"
        else 'Ttoryeot’s core HWP/HWPX parser, renderer, CLI, and MCP server are also open source under AGPL-3.0.'
    )
    note = (
        f'<div class="oss-note"><p>{note_text}</p>'
        f'<a class="text-link" href="https://github.com/207studio-oss/ttoryeot" target="_blank" rel="noopener">207studio-oss/ttoryeot ↗</a></div>'
    )
    return f'<div class="oss-list">{"".join(rows)}</div>\n{note}'


def render_page(path, lang):
    text = path.read_text(encoding="utf-8")
    updated = replace_block(text, "apps", render_apps(lang))
    updated = replace_block(updated, "classroom", render_classroom(lang))
    updated = replace_block(updated, "oss", render_oss(lang))
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    render_page(ROOT / "index.html", "en")
    render_page(ROOT / "ko/index.html", "ko")
