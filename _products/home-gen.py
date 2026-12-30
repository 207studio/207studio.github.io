import json
import sys
from html import escape

sys.dont_write_bytecode = True
from chrome import APPS, CLASSROOM, OSS, POSTS, ROOT, href_for, link_attrs
from parts import app_icon, comparator, copy_block, desktop_downloads, metrics, os_button, replace_block
from home_copy import BOTS, ROOM, SKILLS, T, TERMINAL

TOOLS = {tool["id"]: tool for tool in OSS}
BY_ID = {app["id"]: app for app in APPS}
SAMPLES = {sample["id"]: sample for sample in json.loads((ROOT / "_products/compare.json").read_text(encoding="utf-8"))["samples"]}
DOCK = ("ttoryeot", "byeolchae", "chalkieboard", "pairy", "checkyboard", "stonewars")
PAIRY_MAC = next(item for item in json.loads((ROOT / "_products/site-data.json").read_text(encoding="utf-8"))["downloads"] if item["id"] == "pairy-mac")


def bind(text):
    return escape(text).replace("~", "&nbsp;")


def link(label, href, css_class="text-link"):
    return f'<a class="{css_class}"{link_attrs(href)}>{escape(label)}</a>'


def lines(parts):
    return " ".join(f"<span>{escape(part)}</span>" for part in parts)


def icon(app_id, size=""):
    return app_icon(BY_ID[app_id]["icon"], size)


def svg(body, box="0 0 24 24", css_class=""):
    name = f' class="{css_class}"' if css_class else ""
    return f'<svg{name} viewBox="{box}" aria-hidden="true">{body}</svg>'


FLY = svg('<circle class="fly-track" cx="12" cy="12" r="10"/><circle class="fly-charge" cx="12" cy="12" r="10" pathLength="1"/><path d="M12 7.2c.2 3 1.6 4.4 4.8 4.8-3.2.4-4.6 1.8-4.8 4.8-.2-3-1.6-4.4-4.8-4.8 3.2-.4 4.6-1.8 4.8-4.8z"/>')
PAUSE = svg('<path class="when-live" d="M9.5 8v8M14.5 8v8"/><path class="when-paused" d="M10 8l6 4-6 4z"/>')
LOUPE = svg('<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5"/>')
PLAY = svg('<path class="when-idle" d="M8.5 6.5v11l9-5.5z"/><path class="when-running" d="M9 7v10M15 7v10"/>')
RESET = svg('<path d="M5 12a7 7 0 1 0 2.4-5.3M5 4.5v4h4"/>')
CLOSE = svg('<path d="m7 7 10 10M17 7 7 17"/>')
MENU = svg('<path d="M6 9h12M6 12.5h12M6 16h12"/>')
SEND = svg('<path d="M12 18V6M7 11l5-5 5 5"/>')
CURSOR = svg('<path d="M3 2v17.2l4.5-4.2 2.9 6.7 2.9-1.3-2.9-6.5H16.6z"/>', "0 0 20 24")
LIGHTS = '<span class="lights" aria-hidden="true"><i></i><i></i><i></i></span>'


def rail(t):
    label, stops = t["rail"]
    links = "".join(f'<a href="#{target}"><span>{escape(name)}</span></a>' for target, name in stops)
    return f'''<nav class="rail" aria-label="{escape(label)}" data-rail>{links}<p class="rail-altitude" aria-hidden="true">{escape(t["altitude"])}<b><span data-altitude>0</span> km</b></p></nav>'''


def hero(t):
    return f'''<section class="hero" id="top" data-scene="horizon">
<div class="hero-title"><h1>{lines(t["title"])}</h1><p>{bind(t["lead"])}</p></div>
<div class="hero-foot"><div class="hero-links">{link(*t["primary"], "btn btn-primary")}{link(*t["secondary"])}</div>
<div class="flight"><button type="button" class="fly" data-warp>{FLY}<span>{escape(t["fly"])}</span></button><button type="button" class="flight-pause" data-pause data-stop="{escape(t["stop"])}" data-play="{escape(t["play"])}" aria-label="{escape(t["stop"])}">{PAUSE}</button></div></div>
</section>'''


def heading(t, key, anchor):
    title, lead = t[key]
    return f'<h2 class="mega" id="{anchor}">{lines(title)}</h2><p class="mega-lead">{bind(lead)}</p>'


def facts(sample, t, lang):
    rows = "".join(f"<div><dt>{escape(name)}</dt><dd>{escape(value)}</dd></div>" for name, value in (
        ("한글" if lang == "ko" else "Hancom 한글", sample["hancom_meta"]["version"][lang]),
        ("또렷" if lang == "ko" else "Ttoryeot", sample["ttoryeot_meta"]["version"][lang]),
    ))
    files = "".join(
        f'<a href="{escape(sample[key])}" download>{escape(label)}</a>'
        for key, label in (("file", "HWPX"), ("hancom_pdf", t["pdf_a"]), ("ttoryeot_pdf", t["pdf_b"]))
    )
    note = f'<p>{escape(sample["note"][lang])}</p>' if sample.get("note") else ""
    return f'<dl>{rows}</dl>{note}<div class="bench-files"><b>{escape(t["originals"])}</b>{files}</div>'


def workbench(t, lang):
    tabs, pages = [], []
    for at, (key, label, alts) in enumerate(t["documents"]):
        sample, off = SAMPLES[key], "" if at == 0 else " hidden"
        tabs.append(f'<button type="button" role="tab" id="doc-tab-{key}" aria-controls="doc-{key}" aria-selected="{str(at == 0).lower()}" tabindex="{0 if at == 0 else -1}">{escape(label)}</button>')
        page = comparator(sample["hancom"], sample["ttoryeot"], alts, lang, sample=key, eager=at == 0)
        if at == 0:
            page = page.replace("data-cmp ", "data-cmp data-greet ", 1)
        fine = " ".join(f'data-fine-{side}="{escape(sample[name].replace(".png", "-400dpi.webp"))}"' for side, name in (("a", "hancom"), ("b", "ttoryeot")))
        pages.append(f'<div class="bench-doc" role="tabpanel" id="doc-{key}" aria-labelledby="doc-tab-{key}" {fine}{off}><div class="bench-page">{page}</div><aside class="bench-side">{facts(sample, t, lang)}</aside></div>')
    shell = "".join(f'<div>{copy_block(code, lang, label)}</div>' for label, code in t["shell"])
    visual, console = t["modes"]
    return f'''<div class="window bench" data-live="bench">
<div class="window-bar">{LIGHTS}<span class="window-name">{icon("ttoryeot")}<b>{escape(t["flag_name"])}</b></span>
<div class="tabs" role="tablist" aria-label="{escape(t["documents_label"])}" data-doc-tabs>{"".join(tabs)}</div>
<div class="bench-tools js-only"><button type="button" class="tool-toggle" aria-pressed="false" data-loupe-toggle>{LOUPE}<span>{escape(t["loupe"])}</span></button><div class="seg" role="group" aria-label="{escape(t["mode_label"])}"><button type="button" aria-pressed="true" data-mode="visual">{escape(visual)}</button><button type="button" aria-pressed="false" data-mode="console">{escape(console)}</button></div></div></div>
<div class="bench-visual">{"".join(pages)}</div>
<div class="bench-console">{shell}</div>
</div>'''


def flagship(t, lang):
    return f'''<section class="flagship" id="flagship" aria-labelledby="flagship-title" data-scene="chamber">
<header class="wide opener">{icon("ttoryeot", "l")}<div>{heading(t, "flagship", "flagship-title")}</div></header>
<div class="stage-light" data-monitor>{workbench(t, lang)}</div>
<div class="wide telemetry">{metrics(lang)}<div class="actions">{os_button("ttoryeot-desktop.json", lang)}{"".join(link(*item) for item in t["flag_links"])}</div></div>
</section>'''


def bot(shape, css_class="bot"):
    path, x, y, gap, w, h = BOTS[shape]
    eyes = "".join(f'<rect x="{cx - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="{w / 2}"/>' for cx in (x - gap / 2, x + gap / 2))
    return svg(f'<path d="{path}"/>{eyes}', "0 0 100 100", f"{css_class} bot-{shape}")


def room(t, lang):
    data = ROOM[lang]
    crew = "".join(
        f'<li{" class=is-here" if at == 0 else ""}>{bot(shape)}<span><b>{escape(name)}</b><small>{escape(role)}</small></span></li>'
        for at, (shape, name, role) in enumerate(data["crew"])
    )
    projects = "".join(f"<li>{escape(name)}</li>" for name in data["projects"])
    chips = "".join(f'<button type="button" class="chip" data-ask="{at}">{escape(script["ask"])}</button>' for at, script in enumerate(data["scripts"]))
    script = json.dumps(data["scripts"], ensure_ascii=False).replace("<", "\\u003c")
    faces = "".join(f'<template data-face="{shape}">{bot(shape)}</template>' for shape in dict.fromkeys(item[0] for item in data["crew"]))
    name, role = data["crew"][0][1:]
    return f'''<div class="window room" data-live="room">
<div class="window-bar">{LIGHTS}<span class="window-name">{icon("byeolchae")}<b>{escape(BY_ID["byeolchae"]["name"][lang])}</b></span><span class="window-gap"></span>{os_button("constellation-download.json", lang, "btn btn-primary btn-small")}</div>
<div class="room-body"><aside class="room-side"><h4>{escape(data["crew_label"])}</h4><ul class="room-crew">{crew}</ul><h4>{escape(data["projects_label"])}</h4><ul class="room-projects">{projects}</ul><p class="room-status"><i></i>Starfall<span>{escape(data["idle"])}</span></p></aside>
<div class="room-chat"><p class="room-who">{bot(data["crew"][0][0])}<b>{escape(name)}</b><span>{escape(role)}</span></p><div class="room-log" data-log role="log" aria-live="polite" tabindex="0"><p class="say">{escape(data["greeting"])}</p></div><div class="room-ask"><p>{escape(data["pick"])}</p><div class="chips js-only">{chips}</div></div></div>
<aside class="room-jobs"><h4>{escape(data["jobs_label"])}</h4><div data-jobs><p class="room-empty">{escape(data["no_jobs"])}</p></div></aside></div>
{faces}<script type="application/json" data-room-script>{script}</script></div>'''


def caption(app_id, t, lang, links):
    title, lead = t["experiences"][app_id]
    app = BY_ID[app_id]
    status = f' <span class="soon">{escape(t["soon"])}</span>' if app["status"] == "development" else ""
    return f'<header class="caption"><p class="caption-app">{icon(app_id, "m")}<b>{escape(app["name"][lang])}</b>{status or f"<span>{escape(app["tag"][lang])}</span>"}</p><h3>{lines(title)}</h3><p class="caption-lead">{bind(lead)}</p><p class="app-links">{links}</p></header>'


def constellation(t, lang):
    page = BY_ID["byeolchae"]["page"]
    links = link(t["more"], href_for(page, lang))
    return f'<article class="exp exp-room" id="app-byeolchae" aria-label="{escape(BY_ID["byeolchae"]["name"][lang])}">{caption("byeolchae", t, lang, links)}{room(t, lang)}<p class="fine wide">{escape(t["preview"])}</p></article>'


def app_store(app_id, lang):
    app = BY_ID[app_id]
    return link(app["link"][lang], app["link"]["href"], "btn btn-primary btn-small") + link(app["page"][lang], href_for(app["page"], lang))


def chalkboard(t, lang):
    b = t["board"]
    pens = "".join(f'<button type="button" class="pen pen-{name}" data-pen="{name}" aria-pressed="{str(at == 0).lower()}" aria-label="{escape(label)}"><i></i></button>' for at, (name, label) in enumerate(b["pens"]))
    return f'''<article class="exp exp-board" id="app-chalkieboard" aria-label="{escape(BY_ID["chalkieboard"]["name"][lang])}">
<div class="slate slate-board"><div class="slate-screen" data-live="board">
<div class="board-bar"><div class="board-pens js-only" role="group" aria-label="{escape(b["pens_label"])}">{pens}</div><button type="button" class="board-key js-only" data-wipe>{escape(b["wipe"])}</button><div class="board-timer"><span role="timer" aria-label="{escape(b["timer"])}" data-clock>05:00</span><button type="button" class="board-key js-only" data-timer aria-label="{escape(b["start"])}" data-start="{escape(b["start"])}" data-stop="{escape(b["stop"])}">{PLAY}</button><button type="button" class="board-key js-only" data-timer-reset aria-label="{escape(b["reset"])}">{RESET}</button></div></div>
<div class="board-view"><img src="/assets/apps/chalkieboard/home-1200.webp" srcset="/assets/apps/chalkieboard/home-720.webp 720w, /assets/apps/chalkieboard/home-1200.webp 1200w" sizes="(max-width: 900px) 100vw, 900px" width="1200" height="690" alt="{escape(b["alt"])}" loading="lazy" decoding="async"><canvas data-chalk role="img" aria-label="{escape(b["canvas"])}"></canvas><p class="board-hint" data-hint>{escape(b["hint"])}</p></div>
</div></div>{caption("chalkieboard", t, lang, app_store("chalkieboard", lang))}</article>'''


def remote(t, lang):
    r = t["remote"]
    keys = "".join(f'<button type="button" class="key" data-key="{key}"><kbd>{escape(cap)}</kbd>{escape(label)}</button>' for key, cap, label in r["keys"])
    spots = "".join(f'<i class="spot spot-{key}" data-spot="{key}"></i>' for key, _, _ in r["keys"])
    screen = "".join(
        f'<img class="remote-{view}" src="/assets/apps/pairy/screen-{view}-{lang}.webp" width="746" height="558" alt="{escape(r["alt_" + view])}" loading="lazy" decoding="async" draggable="false">'
        for view in ("desktop", "shortcuts")
    )
    mac = link(t["mac_companion"], PAIRY_MAC["url"])
    return f'''<article class="exp exp-remote" id="app-pairy" aria-label="Pairy">{caption("pairy", t, lang, app_store("pairy", lang) + mac)}
<div class="remote" data-live="remote"><div class="slate slate-remote"><div class="slate-screen"><div class="remote-view" data-surface>{screen}{spots}<button type="button" class="remote-menu js-only" data-menu-toggle aria-pressed="false" aria-label="{escape(r["menu"])}"></button><span class="remote-cursor" data-cursor aria-hidden="true">{CURSOR}</span><p class="remote-toast" data-toast aria-live="polite"></p></div></div></div>
<div class="keys js-only"><button type="button" class="key key-menu" data-menu-toggle aria-pressed="false">{MENU}{escape(r["menu_short"])}</button>{keys}</div></div></article>'''


def grading(t, lang):
    g = t["grading"]
    rows = "".join(
        f'<li data-student><span class="grade-who">{escape(who)}</span><span class="grade-ink"><svg viewBox="0 0 {width} 112" role="img" aria-label="{escape(answer)}"><use href="/assets/apps/checkyboard/answers.svg#{lang}-{ink}"/></svg><svg class="grade-mark" viewBox="0 0 100 100" aria-hidden="true"><path class="mark-o" pathLength="1" d="M56 9C27 7 9 27 11 52c2 25 22 40 43 37 23-3 38-21 35-44C86 23 70 10 49 13"/><path class="mark-x" pathLength="1" d="M18 16c19 21 42 47 65 69M82 14C62 36 38 61 15 87"/></svg></span>'
        f'<span class="grade-keys js-only"><button type="button" data-grade="o" aria-pressed="false" aria-label="{escape(g["right"].format(who=who))}">O</button><button type="button" data-grade="x" aria-pressed="false" aria-label="{escape(g["wrong"].format(who=who))}">X</button></span></li>'
        for who, ink, width, answer in g["answers"]
    )
    return f'''<div class="grade" data-live="grade" tabindex="0" role="group" aria-label="{escape(g["label"])}"><p class="grade-q"><b>3</b>{escape(g["question"])}</p><ol>{rows}</ol>
<p class="grade-sum" aria-live="polite"><span><b data-right>0</b>{escape(g["of"])}</span><span><b data-rate>–</b>{escape(g["rate"])}</span><span><b data-mean>–</b>{escape(g["mean"])}</span></p><p class="fine">{escape(g["hint"])}</p></div>'''


def arena(t, lang):
    a = t["arena"]
    classes = "".join(f'<button type="button" class="stone-pick stone-{key}" data-class="{key}" data-reach="{escape(json.dumps(reach, separators=(",", ":")))}" aria-pressed="{str(at == 0).lower()}"><i></i>{escape(name[lang])}</button>' for at, (key, name, reach) in enumerate(SKILLS))
    cells = "".join(f'<button type="button" data-cell="{n}" aria-label="{escape(a["cell"].format(row=n // 5 + 1, col=n % 5 + 1))}"></button>' for n in range(25))
    words = " ".join(f'data-{key}="{escape(a[key])}"' for key in ("placed", "foe", "full"))
    return f'''<div class="arena" data-live="arena" {words}><div class="stone-picks js-only" role="group" aria-label="{escape(a["pick"])}">{classes}</div><p class="arena-say" aria-live="polite" data-say>{escape(a["start"])}</p><div class="arena-tilt"><div class="arena-board">{cells}</div></div>
<p class="fine">{escape(a["hint"])} <button type="button" class="text-button js-only" data-again>{escape(a["again"])}</button></p></div>'''


def workshop(t, lang):
    panes = []
    for app_id, demo in (("checkyboard", grading), ("stonewars", arena)):
        links = link(BY_ID[app_id]["page"][lang], href_for(BY_ID[app_id]["page"], lang))
        panes.append(f'<article class="pane" id="app-{app_id}" aria-label="{escape(BY_ID[app_id]["name"][lang])}">{caption(app_id, t, lang, links)}{demo(t, lang)}</article>')
    return f'<div class="panes wide">{"".join(panes)}</div>'


def dock(t, lang):
    items = "".join(
        f'<a href="#{"flagship" if app_id == "ttoryeot" else "app-" + app_id}" data-dock="{app_id}">{icon(app_id)}<span>{escape(BY_ID[app_id]["name"][lang])}</span></a>'
        for app_id in DOCK
    )
    return f'<nav class="dock" aria-label="{escape(t["dock"])}" data-live="dock">{items}</nav>'


def apps(t, lang):
    return f'''<section class="apps" id="work" aria-labelledby="apps-title" data-scene="fleet">
<header class="wide opener opener-center">{heading(t, "apps", "apps-title")}</header>
{constellation(t, lang)}
{chalkboard(t, lang)}
{remote(t, lang)}
{workshop(t, lang)}
{dock(t, lang)}
</section>'''


def theater(t, lang):
    first = CLASSROOM[0]
    strip = "".join(
        f'<li><a{link_attrs(game["href"])} data-world="{at}" data-name="{escape(game["name"][lang])}" data-meta="{escape(game["subject"][lang])} · {escape(game["unit"][lang])}" data-desc="{escape(game["desc"][lang])}"{" aria-current=true" if at == 0 else ""}><img src="{game["image"]}" width="1280" height="720" alt="" loading="lazy" decoding="async"><span>{escape(game["name"][lang])}</span></a></li>'
        for at, game in enumerate(CLASSROOM)
    )
    return f'''<section class="worlds" id="classroom" aria-labelledby="classroom-title" data-scene="worlds">
<header class="wide opener opener-split">{heading(t, "classroom", "classroom-title")}</header>
<div class="theater" data-live="theater"><div class="theater-screen" data-screen><img data-still src="{first["image"]}" width="1280" height="720" alt="{escape(t["game_alt"].format(name=first["name"][lang]))}" data-alt="{escape(t["game_alt"])}" loading="lazy" decoding="async"><div class="theater-slot" data-slot></div><button type="button" class="theater-close" data-leave hidden>{CLOSE}<span>{escape(t["leave"])}</span></button></div>
<div class="theater-info wide" aria-live="polite"><div><p data-world-meta>{escape(first["subject"][lang])} · {escape(first["unit"][lang])}</p><h3 data-world-name>{escape(first["name"][lang])}</h3><p data-world-desc>{escape(first["desc"][lang])}</p></div><div class="theater-go"><button type="button" class="btn btn-primary js-only" data-enter>{escape(t["enter"])}{PLAY}</button><a class="btn btn-glass" href="{first["href"]}" target="_blank" rel="noopener" data-world-link>{escape(t["full"])} ↗</a></div></div>
<ul class="filmstrip wide">{strip}</ul></div>
</section>'''


def portal(key, t, lang, extra=""):
    tool = TOOLS[key]
    alt = t["oss_alt"].format(name=tool["name"])
    site = next(item["href"] for item in tool["links"] if "github.com" not in item["href"])
    links = "".join(link(item[lang], item["href"]) for item in tool["links"])
    return f'''<article class="portal portal-{key}"><div class="window portal-window"><div class="window-bar">{LIGHTS}<span class="window-address">{escape(site.removeprefix("https://").rstrip("/"))}</span></div><a{link_attrs(site)} tabindex="-1" aria-hidden="true"><img src="{tool["image"]}" width="1280" height="720" alt="{escape(alt)}" loading="lazy" decoding="async"></a></div>
<div class="portal-text">{extra}<h3>{escape(tool["name"])}</h3><p>{escape(tool["desc"][lang])}</p><p class="portal-meta">{escape(tool["meta"])}</p><p class="app-links">{links}</p></div></article>'''


def ledger(t, lang):
    rows, screens = [], []
    for at, key in enumerate(("houston", "vein", "word", "ttoryeot")):
        tool, shot = TOOLS[key], TERMINAL[key]
        name = tool.get("name_ko", tool["name"]) if lang == "ko" else tool["name"]
        cli = f' <code>{escape(tool["cli"])}</code>' if tool.get("cli") else ""
        rows.append(f'<li data-tool-row="{at}"{" class=is-lit" if at == 0 else ""}><h3><button type="button" aria-controls="shell-{key}" aria-expanded="{str(at == 0).lower()}">{escape(name)}{cli}</button></h3><p>{escape(tool["desc"][lang])}</p><span>{escape(tool["meta"])}</span>{link("GitHub", tool["links"][0]["href"])}</li>')
        output = "\n".join(escape(line) for line in shot["output"])
        screens.append(f'<div class="shell-page" id="shell-{key}"{"" if at == 0 else " hidden"}><pre tabindex="0"><code><b>$ {escape(shot["command"])}</b>\n{output}</code></pre><p><b>{escape(shot["figure"])}</b>{escape(shot["note"][lang])}</p></div>')
    return f'''<div class="ledger wide" data-live="ledger"><ul>{"".join(rows)}</ul><div class="window shell"><div class="window-bar">{LIGHTS}<span class="window-address">{escape(t["shell_title"])}</span></div>{"".join(screens)}</div></div>'''


def systems(t, lang):
    star = f'<button type="button" class="starbot js-only" data-live="starbot" aria-label="{escape(t["starbot"])}"><svg viewBox="-6 -10 112 116" aria-hidden="true"></svg></button>'
    return f'''<section class="systems-deck" id="open-source" aria-labelledby="oss-title" data-scene="core">
<header class="wide opener">{heading(t, "oss", "oss-title")}</header>
<div class="portals wide">{portal("aether", t, lang)}{portal("starfall", t, lang, star)}</div>
{ledger(t, lang)}
</section>'''


def render_post(post, t, lang):
    title = post.get(f"title_{lang}", post["title"])
    year, month, day = (int(part) for part in post["date"].split("-"))
    months = "January February March April May June July August September October November December".split()
    date = f"{year}년 {month}월 {day}일" if lang == "ko" else f"{months[month - 1]} {day}, {year}"
    note = f' · {t["english"]}' if t["english"] else ""
    return f'<li><a href="/blog/{post["slug"]}/"><span class="post-date"><time datetime="{post["date"]}">{date}</time>{note}</span><b>{escape(title)}</b></a></li>'


def writing(t, lang):
    posts = sorted(POSTS, key=lambda post: post["date"], reverse=True)[:2]
    return f'''<section class="notes" id="writing" aria-labelledby="writing-title" data-scene="landing"><div class="wide">
<header class="notes-head"><h2 id="writing-title">{escape(t["writing"])}</h2>{link(t["writing_all"], t["writing_href"])}</header>
<ul>{"".join(render_post(post, t, lang) for post in posts)}</ul></div>
</section>'''


def render(lang):
    t = T[lang]
    return f'''<main id="main">
{hero(t)}

{flagship(t, lang)}

{apps(t, lang)}

{theater(t, lang)}

{systems(t, lang)}

{writing(t, lang)}
{rail(t)}
</main>'''


def render_page(path, lang):
    text = path.read_text(encoding="utf-8")
    updated = replace_block(text, "home", render(lang))
    if updated != text:
        path.write_text(updated, encoding="utf-8")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    render_page(ROOT / "index.html", "en")
    render_page(ROOT / "ko/index.html", "ko")
