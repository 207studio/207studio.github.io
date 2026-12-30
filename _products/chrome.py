import json
from html import escape

from parts import BRAND, ROOT

ASSET_V = "20261230-5"
CATALOG = json.loads((ROOT / "_products/apps.json").read_text(encoding="utf-8"))
APPS = CATALOG["apps"]
CLASSROOM = CATALOG["classroom"]
OSS = CATALOG["oss"]
POSTS = json.loads((ROOT / "_blog/posts.json").read_text(encoding="utf-8"))

PAGES = {
    "/": {"kind": "home", "scripts": ["overprint.js", "finder.js"]},
    "/ko/": {"kind": "home", "scripts": ["overprint.js", "finder.js"]},
    "/404.html": {"kind": "read", "scripts": []},
    "/legal/privacy/": {"kind": "read", "scripts": []},
    "/legal/terms/": {"kind": "read", "scripts": []},
    "/legal/refunds/": {"kind": "read", "scripts": []},
    "/pairy/support.html": {"kind": "read", "scripts": []},
    "/pairy/privacy.html": {"kind": "read", "scripts": []},
    "/stonewars/": {"kind": "project", "scripts": []},
    "/stonewars/support.html": {"kind": "read", "scripts": []},
    "/stonewars/privacy.html": {"kind": "read", "scripts": []},
    "/ttoryeot/engine/": {"kind": "project", "scripts": ["finder.js"]},
    "/ko/ttoryeot/engine/": {"kind": "project", "scripts": ["finder.js"]},
    "/ttoryeot/quote/": {"kind": "project", "scripts": ["tt-quote.js"]},
    "/ko/ttoryeot/quote/": {"kind": "project", "scripts": ["tt-quote.js"]},
}
PAGES.update({
    f"{prefix}/{section}/": {"kind": "read", "scripts": []}
    for prefix in ("", "/ko")
    for section in ("blog",)
})
PAGES.update({f"{prefix}/about/": {"kind": "project", "scripts": []} for prefix in ("", "/ko")})
PAGES.update({
    f"/blog/{post['slug']}/": {"kind": "read", "scripts": []}
    for post in POSTS
})

MENU = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h16M4 15h16"/></svg>'
LOOK = '<svg viewBox="0 0 30 20" aria-hidden="true"><circle class="fa" cx="11" cy="10" r="8"/><circle class="fb" cx="19" cy="10" r="8"/></svg>'

S = {
    "en": dict(
        home="/",
        apps="Apps",
        classroom="Classroom",
        oss="Open source",
        writing="Writing",
        about="About",
        menu="Menu",
        main="Main navigation",
        skip="Skip to content",
        other_label="한국어",
        other_lang="ko",
        other_href="/ko/",
        look="Theme",
        look_toggle="Switch between light and dark",
        system="System",
        light="Light",
        night="Dark",
        studio="Studio",
        legal="Legal",
        privacy="Privacy Policy",
        terms="Terms of Use",
        refunds="Refund Policy",
        tagline="An independent software lab in South Korea.",
        copy="© 2026 207 Studio · South Korea",
    ),
    "ko": dict(
        home="/ko/",
        apps="앱",
        classroom="교실",
        oss="오픈소스",
        writing="글",
        about="소개",
        menu="메뉴",
        main="주 메뉴",
        skip="본문으로 건너뛰기",
        other_label="English",
        other_lang="en",
        other_href="/",
        look="화면",
        look_toggle="밝은 화면과 어두운 화면 바꾸기",
        system="시스템",
        light="밝게",
        night="어둡게",
        studio="스튜디오",
        legal="법적 고지",
        privacy="개인정보 처리방침",
        terms="이용약관",
        refunds="환불 정책",
        tagline="대한민국의 독립 소프트웨어 랩.",
        copy="© 2026 207 Studio · 대한민국",
    ),
}


def href_for(target, lang):
    return target.get("href_" + lang, target["href"])


def link_attrs(href):
    external = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f' href="{escape(href)}"{external}'


for app in APPS:
    if app["id"] == "chalkieboard":
        continue
    for lang in S:
        if app["id"] == "stonewars" and lang == "en":
            continue
        route = href_for(app["page"], lang)
        if "#" in route:
            continue
        scripts = {"ttoryeot": ["compare.js", "tt-download.js"], "byeolchae": ["tt-download.js"]}.get(app["id"], [])
        PAGES[route] = {"kind": "project", "scripts": scripts}


def head(kind, route):
    if PAGES[route]["kind"] != kind:
        raise ValueError(f"{route}: unexpected page kind {kind}")
    return f'''<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#eef2f2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a1416" media="(prefers-color-scheme: dark)">
<link rel="preload" href="/assets/fonts/instrument-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
<script src="/assets/look.js"></script>
<link rel="stylesheet" href="/assets/fonts/pretendard.css">
<link rel="stylesheet" href="/assets/site-tokens.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
<link rel="stylesheet" href="/assets/site-{kind}.css?v={ASSET_V}">'''


def language_link(strings, alternate=None, css_class=""):
    href = escape(alternate or strings["other_href"])
    other = strings["other_lang"]
    return f'<a{css_class} href="{href}" lang="{other}" hreflang="{other}">{strings["other_label"]}</a>'


def studio_links(strings):
    return (
        f'<a href="https://github.com/207studio" target="_blank" rel="noopener">GitHub</a>'
        f'<a href="/llms.txt">llms.txt</a>'
    )


def legal_links(strings):
    return "".join(
        f'<a href="/legal/{key}/">{strings[key]}</a>'
        for key in ("privacy", "terms", "refunds")
    )


def look_control(strings):
    options = (("system", "system"), ("paper", "light"), ("night", "night"))
    buttons = "".join(
        f'<button type="button" data-look-set="{value}" aria-pressed="false">{strings[label]}</button>'
        for value, label in options
    )
    return f'<div class="seg js-only" role="group" aria-label="{strings["look"]}">{buttons}</div>'


def top(lang, route, alternate):
    s = S[lang]
    home = s["home"]
    links = (
        (home + "#work", s["apps"]),
        (home + "#classroom", s["classroom"]),
        (home + "#open-source", s["oss"]),
        (home + "blog/", s["writing"]),
        (home + "about/", s["about"]),
    )
    nav = "".join(
        f'<a href="{href}"{current(route, href)}>{label}</a>'
        for href, label in links
    )
    language = language_link(s, alternate, ' class="pill head-lang"')
    return f'''<a class="skip" href="#main">{s['skip']}</a>
<header class="head" data-head><div class="head-in">
<a class="pill brand" href="{home}" aria-label="207 Studio"><span class="brand-star">{BRAND}</span><span class="brand-word">207 Studio</span></a>
<span class="head-gap"></span>
<nav class="pill head-nav" aria-label="{s['main']}">{nav}</nav>
{language}
<button type="button" class="round head-look js-only" data-look-toggle aria-label="{s['look_toggle']}">{LOOK}</button>
<details class="menu menu-narrow" data-menu><summary class="round" aria-label="{s['menu']}">{MENU}</summary>
<div class="menu-pop">{nav}{look_control(s)}</div></details></div></header>'''


def current(route, href):
    here = route == href or (href.endswith("/blog/") and route.startswith("/blog/"))
    return ' aria-current="page"' if here else ""


def foot(lang, route, kind):
    s = S[lang]
    home = s["home"]
    work = "".join(
        f'<a{link_attrs(href_for(app["page"], lang))}>{escape(app["name"][lang])}</a>'
        for app in APPS
    )
    scripts = "\n".join(
        f'<script src="/assets/{name}?v={ASSET_V}" defer></script>'
        for name in ("site.js", *PAGES[route]["scripts"])
    )
    return f'''<footer class="foot"><div class="wrap"><div class="foot-grid">
<div class="foot-brand"><p>{s['tagline']}</p><a href="mailto:support@207studio.dev">support@207studio.dev</a></div>
<nav class="foot-work" aria-label="{s['apps']}"><h2>{s['apps']}</h2>{work}</nav>
<nav aria-label="{s['studio']}"><h2>{s['studio']}</h2><a href="{home}#classroom">{s['classroom']}</a><a href="{home}#open-source">{s['oss']}</a><a href="{home}about/">{s['about']}</a><a href="{home}blog/">{s['writing']}</a>{studio_links(s)}</nav>
<nav aria-label="{s['legal']}"><h2>{s['legal']}</h2>{legal_links(s)}</nav>
</div><div class="foot-bottom"><span>{s['copy']}</span>{look_control(s)}{language_link(s)}</div></div>
<div class="foot-mark" aria-hidden="true"><span class="press" data-t="207">207</span></div></footer>
{scripts}'''
