import sys
from html import escape

sys.dont_write_bytecode = True
from chrome import APPS, CLASSROOM, OSS, POSTS, ROOT, href_for, link_attrs
from parts import app_icon, comparator, metrics, os_button, replace_block

TOOLS = {tool["id"]: tool for tool in OSS}
ORDER = ("ttoryeot", "chalkieboard", "pairy", "byeolchae", "checkyboard", "stonewars")
COMPARE = "/assets/apps/ttoryeot/compare/"

T = {
    "ko": {
        "title": ("오래 쓸", "소프트웨어."),
        "lead": "문서 엔진과 AI~작업실, 교실에서 여는 게임, 그~아래를 받치는 시스템까지. 207~Studio가 직접 만들고 배포합니다.",
        "fly": "길게 눌러 비행하기",
        "stop": "배경 움직임 멈추기",
        "play": "배경 움직임 다시 켜기",
        "rail": ("구간", (("top", "지평선"), ("flagship", "또렷"), ("work", "앱"), ("classroom", "교실"), ("open-source", "시스템"), ("writing", "착륙"))),
        "altitude": "고도",
        "primary": ("또렷 살펴보기", "/ko/ttoryeot/"),
        "secondary": ("서버용 엔진과 견적서", "/ko/ttoryeot/engine/"),
        "flag_name": "또렷",
        "flag_title": "한글 없이, 한글 그대로.",
        "flag_lead": "같은 HWPX 파일을 한글 12.30과 또렷으로 그린 실제 출력입니다. 손잡이를 밀어 비교해 보세요.",
        "alts": ("한글 12.30이 그린 가정통신문 1쪽. 일정표와 번호 목록, 회신서가 있다", "또렷이 그린 같은 가정통신문 1쪽. 줄바꿈과 표 선, 글자 위치가 같다"),
        "flag_links": (("서버용 엔진", "/ko/ttoryeot/engine/"), ("1분 견적서", "/ko/ttoryeot/quote/"), ("비교 방법", "/ko/ttoryeot/#compare")),
        "apps": "여섯 개의 앱.",
        "apps_lead": "문서, 수업, 협업, 놀이. 매일 쓰는 자리마다 하나씩 직접 만듭니다.",
        "shots": {
            "chalkieboard": ("/assets/apps/chalkieboard/home-1200.webp", 1200, 690, "초키보드의 iPad 수업 화면. 타이머, 학생 뽑기, 수업 자료, 남은 수업 시간이 한 화면에 있다"),
            "pairy": ("/assets/apps/pairy/screen-desktop-ko.webp", 746, 558, "iPad에 띄운 Mac 화면. 대화 창과 사진, Dock이 보인다"),
        },
        "soon": "개발 중",
        "more": "자세히 보기",
        "classroom": "주소 하나로 열리는 세계.",
        "classroom_lead": "교실에서 쓰는 네~편의 3D 웹 게임. 설치 없이 브라우저에서 바로 시작합니다.",
        "enter": "바로 열기",
        "game_alt": "{name} 게임 화면",
        "oss": "깊은 곳에서 받치는 시스템.",
        "oss_lead": "에이전트가 코드를 쓰고 빌드하는 환경에 필요한 도구를 만들어 공개합니다.",
        "oss_alt": "{name} 웹사이트 화면",
        "writing": "글",
        "writing_all": "모두 보기",
        "writing_href": "/ko/blog/",
        "english": "영어",
    },
    "en": {
        "title": ("Software", "made to last."),
        "lead": "A document engine, an AI~workspace, games for the classroom, and the systems beneath them. Designed and shipped by 207~Studio.",
        "fly": "Hold to fly",
        "stop": "Pause background motion",
        "play": "Resume background motion",
        "rail": ("Sections", (("top", "Horizon"), ("flagship", "Ttoryeot"), ("work", "Apps"), ("classroom", "Classroom"), ("open-source", "Systems"), ("writing", "Landing"))),
        "altitude": "Altitude",
        "primary": ("Explore Ttoryeot", "/ttoryeot/"),
        "secondary": ("Server engine and quote", "/ttoryeot/engine/"),
        "flag_name": "Ttoryeot",
        "flag_title": "Korean documents, line for line.",
        "flag_lead": "One HWPX file, as rendered by Hancom 한글 12.30, Korea’s standard word processor, and by Ttoryeot. Drag the handle to compare.",
        "alts": ("Page 1 of a Korean school notice rendered by Hancom 한글 12.30, with a schedule table, a numbered list and a reply form", "The same page rendered by Ttoryeot, with matching line breaks, table rules and letter positions"),
        "flag_links": (("Server engine", "/ttoryeot/engine/"), ("Get a quote", "/ttoryeot/quote/"), ("How we compared", "/ttoryeot/#compare")),
        "apps": "Six apps.",
        "apps_lead": "Documents, teaching, teamwork and play. One for each place you use every day, all made here.",
        "shots": {
            "chalkieboard": ("/assets/apps/chalkieboard/home-1200.webp", 1200, 690, "Chalkieboard’s iPad lesson screen with a timer, a student picker, class materials and the lesson time left"),
            "pairy": ("/assets/apps/pairy/screen-desktop-en.webp", 746, 558, "A Mac desktop shown on an iPad, with a chat window, a photo and the Dock"),
        },
        "soon": "In development",
        "more": "Learn more",
        "classroom": "Worlds that open from a link.",
        "classroom_lead": "Four 3D web games for the classroom. Nothing to install, so any browser can start.",
        "enter": "Play now",
        "game_alt": "{name} on screen",
        "oss": "The systems underneath.",
        "oss_lead": "Tools for a world where agents write and build the code, published for anyone to use.",
        "oss_alt": "The {name} website",
        "writing": "Writing",
        "writing_all": "See all",
        "writing_href": "/blog/",
        "english": "",
    },
}


def bind(text):
    return escape(text).replace("~", "&nbsp;")


def link(label, href, css_class="text-link"):
    return f'<a class="{css_class}"{link_attrs(href)}>{escape(label)}</a>'


def section_head(key, t):
    return f'<header class="sec-head"><h2 class="shine" id="{key}-title">{escape(t[key])}</h2><p>{bind(t[key + "_lead"])}</p></header>'


FLY = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle class="fly-track" cx="12" cy="12" r="10"/><circle class="fly-charge" cx="12" cy="12" r="10" pathLength="1"/><path d="M12 7.2c.2 3 1.6 4.4 4.8 4.8-3.2.4-4.6 1.8-4.8 4.8-.2-3-1.6-4.4-4.8-4.8 3.2-.4 4.6-1.8 4.8-4.8z"/></svg>'
PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="when-live" d="M9.5 8v8M14.5 8v8"/><path class="when-paused" d="M10 8l6 4-6 4z"/></svg>'


def hero(t):
    title = " ".join(f"<span>{escape(line)}</span>" for line in t["title"])
    return f'''<section class="hero wrap" id="top" data-scene="horizon">
<h1 class="shine">{title}</h1>
<p class="hero-lead">{bind(t["lead"])}</p>
<div class="actions">{link(*t["primary"], "btn btn-primary")}{link(*t["secondary"], "btn btn-glass")}</div>
<div class="flight"><button type="button" class="fly" data-warp>{FLY}<span>{escape(t["fly"])}</span></button><button type="button" class="flight-pause" data-pause data-stop="{escape(t["stop"])}" data-play="{escape(t["play"])}" aria-label="{escape(t["stop"])}">{PAUSE}</button></div>
</section>'''


def rail(t):
    label, stops = t["rail"]
    links = "".join(f'<a href="#{target}"><span>{escape(name)}</span></a>' for target, name in stops)
    return f'''<nav class="rail" aria-label="{escape(label)}" data-rail>{links}<p class="rail-altitude" aria-hidden="true">{escape(t["altitude"])}<b><span data-altitude>0</span> km</b></p></nav>'''


def flagship(t, lang):
    icon = next(app["icon"] for app in APPS if app["id"] == "ttoryeot")
    page = comparator(f"{COMPARE}notice-p1-hancom-12.30.0.png", f"{COMPARE}notice-p1-ttoryeot-c534f93.png", t["alts"], lang, eager=True).replace("data-cmp ", "data-cmp data-greet ", 1)
    return f'''<section class="flagship" id="flagship" aria-labelledby="flagship-title" data-scene="chamber"><div class="wrap">
<header class="stage-head">{app_icon(icon, "l")}<p class="stage-name">{escape(t["flag_name"])}</p><h2 class="shine" id="flagship-title">{escape(t["flag_title"])}</h2><p>{escape(t["flag_lead"])}</p></header>
<div class="xdr-stage"><div class="xdr" data-monitor>{page}</div></div>
{metrics(lang)}
<div class="actions">{os_button("ttoryeot-desktop.json", lang)}{"".join(link(*item) for item in t["flag_links"])}</div>
</div></section>'''


def device(app_id, t):
    src, width, height, alt = t["shots"][app_id]
    small = f' srcset="{src.replace("1200", "720")} 720w, {src} 1200w" sizes="(max-width: 820px) 92vw, 620px"' if "1200" in src else ""
    return f'<div class="device device-{app_id}"><img src="{src}"{small} width="{width}" height="{height}" alt="{escape(alt)}" loading="lazy" decoding="async"></div>'


def app_links(app, t, lang):
    page = href_for(app["page"], lang)
    if app["id"] == "ttoryeot":
        return link(app["page"][lang], page) + link(app["secondary"][lang], href_for(app["secondary"], lang))
    if app["id"] == "byeolchae":
        return os_button("constellation-download.json", lang, "btn btn-primary btn-small") + link(t["more"], page)
    if app.get("link"):
        return link(app["link"][lang], app["link"]["href"]) + link(app["page"][lang], page)
    return link(app["page"][lang], page)


def render_app(app, t, lang):
    name, icon = escape(app["name"][lang]), app["icon"]
    text = f'<p class="app-line">{escape(app["line"][lang])}</p><p class="app-links">{app_links(app, t, lang)}</p>'
    if app["status"] == "development":
        return (
            f'<article class="app app-row" data-app="{app["id"]}">{app_icon(icon, "l")}<div class="app-text">'
            f'<h3>{name}</h3><p class="badge">{escape(t["soon"])}</p>{text}</div></article>'
        )
    tag = f'<p class="app-tag">{escape(app["tag"][lang])}</p>'
    if app["id"] in t["shots"]:
        return (
            f'<article class="app app-wide" data-app="{app["id"]}"><div class="app-visual">{device(app["id"], t)}</div>'
            f'<div class="app-text"><div class="app-name">{app_icon(icon, "m")}<div><h3>{name}</h3>{tag}</div></div>{text}</div></article>'
        )
    return (
        f'<article class="app" data-app="{app["id"]}"><div class="app-visual">{app_icon(icon, "xl")}</div>'
        f'<div class="app-text"><h3>{name}</h3>{tag}{text}</div></article>'
    )


def render_game(game, t, lang):
    name = game["name"][lang]
    alt = t["game_alt"].format(name=name)
    return (
        f'<li class="game"><a{link_attrs(game["href"])}><span class="media"><img src="{game["image"]}" width="1280" height="720" alt="{escape(alt)}" loading="lazy" decoding="async"></span>'
        f'<span class="game-meta">{escape(game["subject"][lang])} · {escape(game["unit"][lang])}</span><h3>{escape(name)}</h3>'
        f'<span class="game-desc">{escape(game["desc"][lang])}</span><span class="text-link game-go">{escape(t["enter"])}</span></a></li>'
    )


def tool_links(tool, lang):
    return "".join(link(item[lang], item["href"]) for item in tool["links"])


def render_show(tool, t, lang):
    alt = t["oss_alt"].format(name=tool["name"])
    site = next(item["href"] for item in tool["links"] if "github.com" not in item["href"])
    return (
        f'<article class="show" data-tool="{tool["id"]}"><a class="media"{link_attrs(site)} tabindex="-1" aria-hidden="true"><img src="{tool["image"]}" width="1280" height="720" alt="{escape(alt)}" loading="lazy" decoding="async"></a>'
        f'<div class="show-text"><h3>{escape(tool["name"])}</h3><p class="app-tag">{escape(tool["meta"])}</p><p>{escape(tool["desc"][lang])}</p><p class="app-links">{tool_links(tool, lang)}</p></div></article>'
    )


def render_tool(tool, lang):
    name = tool.get("name_ko", tool["name"]) if lang == "ko" else tool["name"]
    cli = f' <code>{escape(tool["cli"])}</code>' if tool.get("cli") else ""
    return (
        f'<li class="tool"><h3>{escape(name)}{cli}</h3><p class="app-tag">{escape(tool["lane"].capitalize())} · {escape(tool["meta"])}</p>'
        f'<p>{escape(tool["desc"][lang])}</p><p class="app-links">{tool_links(tool, lang)}</p></li>'
    )


def render_post(post, t, lang):
    title = post.get(f"title_{lang}", post["title"])
    year, month, day = (int(part) for part in post["date"].split("-"))
    months = "January February March April May June July August September October November December".split()
    date = f"{year}년 {month}월 {day}일" if lang == "ko" else f"{months[month - 1]} {day}, {year}"
    note = f' · {t["english"]}' if t["english"] else ""
    return f'<li><a href="/blog/{post["slug"]}/"><span class="post-date"><time datetime="{post["date"]}">{date}</time>{note}</span><b>{escape(title)}</b></a></li>'


def render(lang):
    t = T[lang]
    posts = sorted(POSTS, key=lambda post: post["date"], reverse=True)[:3]
    return f'''<main id="main">
{hero(t)}

{flagship(t, lang)}

<section class="apps wrap" id="work" aria-labelledby="apps-title" data-scene="fleet">
{section_head("apps", t)}
<div class="bento">{"".join(render_app(app, t, lang) for app in sorted(APPS, key=lambda app: ORDER.index(app["id"])))}</div>
</section>

<section class="classroom" id="classroom" aria-labelledby="classroom-title" data-scene="worlds"><div class="wrap">
{section_head("classroom", t)}
<ul class="games">{"".join(render_game(game, t, lang) for game in CLASSROOM)}</ul>
</div></section>

<section class="oss wrap" id="open-source" aria-labelledby="oss-title" data-scene="core">
{section_head("oss", t)}
<div class="shows">{"".join(render_show(TOOLS[key], t, lang) for key in ("aether", "starfall"))}</div>
<ul class="tools">{"".join(render_tool(TOOLS[key], lang) for key in ("houston", "vein", "word", "ttoryeot"))}</ul>
</section>

<section class="notes wrap" id="writing" aria-labelledby="writing-title" data-scene="landing">
<header class="notes-head"><h2 id="writing-title">{escape(t["writing"])}</h2>{link(t["writing_all"], t["writing_href"])}</header>
<ul>{"".join(render_post(post, t, lang) for post in posts)}</ul>
</section>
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
