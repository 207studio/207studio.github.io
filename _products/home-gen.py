import sys
from html import escape

sys.dont_write_bytecode = True
from chrome import APPS, CLASSROOM, OSS, ROOT, href_for, link_attrs
from parts import copy_block, figure, os_button, overprint, registered, replace_block

GAMES = {game["id"]: game for game in CLASSROOM}
TOOLS = {tool["id"]: tool for tool in OSS}
DOCKER = """docker run --rm -p 127.0.0.1:8080:8080 \\
  -e TTORYEOT_EVAL_UNLICENSED=true \\
  ttoryeot/engine:1.0 serve"""

T = {
    "ko": {
        "title": ("두 엔진이", "그린 한 장."),
        "lead": "207 Studio는 문서 엔진과 AI 작업실, 교실 도구, 컴파일러를 만드는 대한민국의 독립 소프트웨어 랩입니다.",
        "proof": "같은 파일을 한글 12.30과 우리가 만든 또렷으로 그려 다른 색 잉크로 겹쳐 찍었습니다. 둘이 일치하는 곳에서는 색이 사라집니다.",
        "prefix": "또렷 ",
        "all": "만드는 것 모두 보기",
        "finder": "무엇이 필요하세요?",
        "apps": "앱",
        "apps_lead": "문서, 협업, 수업, 놀이. 여섯 개를 직접 만들고 배포합니다.",
        "classroom": "교실",
        "classroom_lead": "초등 수업에 맞춰 만든 웹게임 여섯 편. 로그인도 설치도 없이 브라우저에서 바로 엽니다.",
        "oss": "오픈소스",
        "oss_lead": "에이전트가 코드를 쓰고 빌드하는 환경에 필요해서 만든 도구들입니다.",
        "lanes": {"rust": "Rust로 쓴 것", "blood": "Blood로 쓴 것"},
        "shared": "Houston과 VEIN은 빌드 결과를 Warp Remote CAS로 나눠 씁니다.",
        "org": "GitHub에서 모두 보기",
        "measured": "잰 것만 씁니다",
        "measured_lead": "이 사이트의 성능 숫자는 모두 직접 잰 값입니다. 무엇을 쟀는지 함께 적습니다.",
        "contact": "앱 지원, 학교 도입, 상용 라이선스. 모든 메일을 직접 읽고 답합니다.",
    },
    "en": {
        "title": ("Two engines", "drew this page."),
        "lead": "207 Studio is an independent software lab in South Korea. We build a document engine, an AI workspace, classroom tools and compilers.",
        "proof": "One file, drawn by 한글 12.30, Korea’s standard word processor, and by Ttoryeot, the engine we built. Each prints in its own ink. Where they agree, the colour disappears.",
        "prefix": "Ttoryeot: ",
        "all": "See everything we make",
        "finder": "What do you need to do?",
        "apps": "Apps",
        "apps_lead": "Documents, teamwork, teaching and play. Six apps, designed and shipped here.",
        "classroom": "Classroom",
        "classroom_lead": "Six web games made for Korean elementary lessons. They open in the browser, with no login and nothing to install.",
        "oss": "Open source",
        "oss_lead": "Tools we needed for a world where agents write and build the code.",
        "lanes": {"rust": "Written in Rust", "blood": "Written in Blood"},
        "shared": "Houston and VEIN share build results through Warp Remote CAS.",
        "org": "See it all on GitHub",
        "measured": "We print what we measured",
        "measured_lead": "Every performance figure on this site is one we measured ourselves, listed with what it measures.",
        "contact": "App support, schools, commercial licences. We read and answer every email ourselves.",
    },
}

ASKS = (
    ("open", "ttoryeot", {"ko": "HWP 파일을 열어야 한다", "en": "Open an HWP file"}),
    ("server", "ttoryeot", {"ko": "서버에서 문서를 처리해야 한다", "en": "Process documents on a server"}),
    ("agents", "byeolchae", {"ko": "AI 봇 팀과 일하고 싶다", "en": "Work with a team of AI bots"}),
    ("teach", "chalkieboard", {"ko": "내일 수업이 있다", "en": "Teach a class tomorrow"}),
    ("remote", "pairy", {"ko": "Mac을 iPad에서 쓰고 싶다", "en": "Use my Mac from an iPad"}),
    ("build", "houston", {"ko": "빌드를 빠르게 돌리고 싶다", "en": "Build and run code with agents"}),
)

MEASURED = (
    ("0.33 pt", {"ko": "한글 12.30 출력과 비교한 가장 큰 위치 차이. 예시 가정통신문 1쪽.", "en": "Largest position offset against 한글 12.30 output, on the sample school notice."}, {"ko": "또렷", "en": "Ttoryeot"}, {"ko": "/ko/ttoryeot/#compare", "en": "/ttoryeot/#compare"}),
    ("7 ms", {"ko": "이미지 80장이 든 문서에서 이미지를 불러오는 시간. 이전에는 196 ms.", "en": "Loading the images of an 80-image document. It used to take 196 ms."}, {"ko": "또렷", "en": "Ttoryeot"}, {"ko": "/ko/ttoryeot/", "en": "/ttoryeot/"}),
    ("125 MB", {"ko": "대형 문서를 20회 연속으로 열 때의 최대 메모리.", "en": "Peak memory over 20 consecutive opens of large documents."}, {"ko": "또렷", "en": "Ttoryeot"}, {"ko": "/ko/ttoryeot/", "en": "/ttoryeot/"}),
    ("0 B", {"ko": "네트워크를 끊은 컨테이너에서 서버 엔진이 바깥으로 보내는 데이터.", "en": "Outbound traffic from the server engine in a container with networking off."}, {"ko": "또렷 문서 엔진", "en": "Ttoryeot Engine"}, {"ko": "/ko/ttoryeot/engine/", "en": "/ttoryeot/engine/"}),
    ("0.79 ms", {"ko": "Linux 콜드 스타트. 첫 턴에 쓰는 토큰은 202개.", "en": "Cold start on Linux, with 202 tokens spent on turn zero."}, {"ko": "Aether", "en": "Aether"}, {"ko": "https://207studio-oss.github.io/aether/", "en": "https://207studio-oss.github.io/aether/"}),
    ("3.3–3.8 MB", {"ko": "대기 중 상주 메모리.", "en": "Resident memory while idle."}, {"ko": "Aether", "en": "Aether"}, {"ko": "https://207studio-oss.github.io/aether/", "en": "https://207studio-oss.github.io/aether/"}),
    ("27", {"ko": "외부 의존성 없이 컴파일러를 이루는 크레이트 수. QF_LIA 솔버까지 포함합니다.", "en": "Crates in the compiler, with no outside dependencies. That includes its QF_LIA solver."}, {"ko": "WORD v3.6.0", "en": "WORD v3.6.0"}, {"ko": "https://github.com/207studio-oss/word", "en": "https://github.com/207studio-oss/word"}),
)


def link(label, href, css_class="text-link"):
    return f'<a class="{css_class}"{link_attrs(href)}>{escape(label)}</a>'


def app(app_id):
    return next(item for item in APPS if item["id"] == app_id)


def answer(kind, lang):
    ko = lang == "ko"
    base = "/ko" if ko else ""
    if kind == "open":
        return (
            "또렷" if ko else "Ttoryeot",
            "한글이 없어도 HWP·HWPX 파일을 열고, HWPX는 보이는 그대로 고칩니다. 무료입니다." if ko else "Opens HWP and HWPX files without 한글, and edits HWPX right on the page. Free.",
            os_button("ttoryeot-desktop.json", lang) + link("다른 운영체제와 CLI" if ko else "Other systems and the CLI", f"{base}/ttoryeot/#ttoryeot"),
            "macOS 12 이상, Windows 10·11 (x64)" if ko else "macOS 12 or later, Windows 10 and 11 (x64)",
            "",
        )
    if kind == "server":
        return (
            "또렷 문서 엔진" if ko else "Ttoryeot Document Engine",
            "HWP를 Markdown, JSON, PDF, PNG로 바꾸는 Docker 서버입니다. 네트워크를 끊은 채로 동작합니다." if ko else "A Docker server that turns HWP into Markdown, JSON, PDF and PNG. It runs with networking off.",
            link("엔진 살펴보기" if ko else "Explore the engine", f"{base}/ttoryeot/engine/", "btn btn-primary") + link("1분 견적서" if ko else "Get a quote in a minute", f"{base}/ttoryeot/quote/"),
            "30일 무료 평가, 연 190,000원부터 (부가세 별도)" if ko else "Free for 30 days, then from KRW 190,000 a year (excl. VAT)",
            copy_block(DOCKER, lang),
        )
    if kind == "agents":
        return (
            "별채" if ko else "Constellation",
            "AI 봇들이 한 팀으로 일하는 데스크톱 작업실입니다. 내 컴퓨터에서 돌아가고, 스스로 업데이트합니다." if ko else "A desktop workspace where AI bots work as a team. It runs on your own computer and keeps itself up to date.",
            os_button("constellation-download.json", lang) + link("설치 방법" if ko else "How to install", ("/ko/constellation/" if ko else "/constellation-app/") + "#download"),
            "Apple 실리콘 macOS 14 이상, Windows 10·11 (x64)" if ko else "Apple silicon with macOS 14 or later, Windows 10 and 11 (x64)",
            "",
        )
    if kind == "teach":
        board = app("chalkieboard")
        games = "".join(f"<li>{link(game['name'][lang], game['href'], 'plain')}<span>{escape(game['subject'][lang])}</span></li>" for game in CLASSROOM)
        return (
            "초키보드와 웹게임 여섯 편" if ko else "Chalkieboard and six web games",
            "판서와 PPTX·HWP 열기, AirPlay는 iPad 앱 초키보드로. 게임은 주소만 알려 주면 바로 시작합니다." if ko else "Write on the board, open PPTX and HWP files and use AirPlay with Chalkieboard on iPad. For the games, just share the address.",
            link("App Store에서 초키보드 받기" if ko else "Chalkieboard on the App Store", board["link"]["href"], "btn btn-primary") + link("초키보드 웹사이트" if ko else "Chalkieboard website", href_for(board["page"], lang)),
            "",
            f'<ul class="ask-games">{games}</ul>',
        )
    if kind == "remote":
        pairy = app("pairy")
        return (
            "Pairy",
            "Mac 화면을 iPad에 최대 120Hz로 띄우고, 터치와 키보드로 조작합니다. iPhone은 리모컨이 됩니다." if ko else "Puts your Mac on an iPad at up to 120 Hz, with touch and keyboard. An iPhone becomes the remote.",
            link("App Store에서 받기" if ko else "Get it on the App Store", pairy["link"]["href"], "btn btn-primary") + link("Mac용 앱과 설정" if ko else "Mac app and setup", href_for(pairy["page"], lang)),
            "Apple 실리콘 Mac, macOS 15 이상" if ko else "Apple silicon Mac with macOS 15 or later",
            "",
        )
    return (
        "Houston, Aether",
        "Houston은 Rust 빌드를 나눠 쓰는 컴파일러 드라이버, Aether는 에이전트가 명령을 실행하는 하네스입니다." if ko else "Houston is a compiler driver that shares Rust builds. Aether is the harness agents run commands through.",
        link("Houston 저장소" if ko else "Houston on GitHub", TOOLS["houston"]["links"][0]["href"], "btn btn-primary") + link("Aether 살펴보기" if ko else "Explore Aether", TOOLS["aether"]["links"][1]["href"]) + link("오픈소스 전체" if ko else "All open source", "#open-source"),
        "MIT 라이선스" if ko else "MIT licence",
        copy_block("hstn cargo test --workspace", lang),
    )


def render_finder(lang):
    rows = []
    for kind, mark, ask in ASKS:
        name, line, actions, needs, extra = answer(kind, lang)
        needs_html = f'<p class="ask-needs">{escape(needs)}</p>' if needs else ""
        rows.append(
            f'<h3 class="ask"><button type="button" data-ask aria-expanded="true" aria-controls="ask-{kind}">{escape(ask[lang])}</button></h3>\n'
            f'<div class="ask-panel" id="ask-{kind}">{figure(mark)}<div class="ask-body"><p class="ask-name">{escape(name)}</p>'
            f'<p class="ask-line">{escape(line)}</p>{extra}<div class="actions">{actions}</div>{needs_html}</div></div>'
        )
    return "\n".join(rows)


def render_app(item, lang):
    page = href_for(item["page"], lang)
    extra = ""
    for key in ("secondary", "link"):
        if item.get(key):
            extra += link(item[key][lang], href_for(item[key], lang))
    size = "poster poster-wide" if item.get("featured") else "poster"
    return (
        f'<article class="{size}" data-mark="{item["id"]}"><div class="poster-field">{figure(item["id"])}</div>'
        f'<h3>{escape(item["name"][lang])}</h3><p class="poster-tag">{escape(item["tag"][lang])}</p>'
        f'<p>{escape(item["line"][lang])}</p>'
        f'<p class="poster-links">{link(item["page"][lang], page, "text-link poster-main")}{extra}</p></article>'
    )


def render_game(game, lang):
    return (
        f'<li><a class="game"{link_attrs(game["href"])}>{figure(game["id"])}'
        f'<b>{escape(game["name"][lang])}</b>'
        f'<span class="game-unit"><span>{escape(game["subject"][lang])}</span><span>{escape(game["unit"][lang])}</span></span>'
        f'<span class="game-desc">{escape(game["desc"][lang])}</span></a></li>'
    )


def render_tool(tool, lang):
    name = tool.get("name_ko", tool["name"]) if lang == "ko" else tool["name"]
    links = "".join(link(item[lang], item["href"]) for item in tool["links"])
    return (
        f'<li class="tool">{figure(tool["id"])}<div><h4>{escape(name)}</h4><p>{escape(tool["desc"][lang])}</p>'
        f'<p class="tool-links">{links}<span>{escape(tool["meta"])}</span></p></div></li>'
    )


def render_lane(lane, lang):
    order = {"rust": ("houston", "word", "ttoryeot"), "blood": ("vein", "aether", "starfall")}[lane]
    tools = "".join(render_tool(TOOLS[tool], lang) for tool in order)
    return f'<section class="lane lane-{lane}"><h3>{escape(T[lang]["lanes"][lane])}</h3><ul>{tools}</ul></section>'


def render_measured(lang):
    return "".join(
        f'<div><dt>{escape(value)}</dt><dd>{escape(what[lang])}</dd><dd class="measure-by">{link(by[lang], href[lang], "plain")}</dd></div>'
        for value, what, by, href in MEASURED
    )


def render(lang):
    t = T[lang]
    title = "<br>".join(registered(line) for line in t["title"])
    return f'''<main id="main">
<section class="hero" id="top"><div class="hero-text">
<h1>{title}</h1>
<p class="hero-lead">{escape(t["lead"])}</p>
<p class="hero-proof">{escape(t["proof"])}</p>
<div class="actions">{os_button("ttoryeot-desktop.json", lang, prefix=t["prefix"])}{link(t["all"], "#work")}</div>
</div>
{overprint(lang)}
</section>

<section class="finder wrap" id="onboarding" aria-labelledby="finder-title">
<h2 id="finder-title">{escape(t["finder"])}</h2>
<div class="asks" data-finder>
{render_finder(lang)}
</div>
</section>

<section class="apps wrap" id="work" aria-labelledby="apps-title">
<header class="sec-head"><h2 id="apps-title">{escape(t["apps"])}</h2><p>{escape(t["apps_lead"])}</p></header>
<div class="posters">{"".join(render_app(item, lang) for item in APPS)}</div>
</section>

<section class="classroom" id="classroom" aria-labelledby="classroom-title"><div class="wrap">
<header class="sec-head"><h2 id="classroom-title">{escape(t["classroom"])}</h2><p>{escape(t["classroom_lead"])}</p></header>
<ul class="games">{"".join(render_game(game, lang) for game in CLASSROOM)}</ul>
</div></section>

<section class="oss wrap" id="open-source" aria-labelledby="oss-title">
<header class="sec-head"><h2 id="oss-title">{escape(t["oss"])}</h2><p>{escape(t["oss_lead"])} {link(t["org"], "https://github.com/207studio-oss")}</p></header>
<div class="lanes">{render_lane("rust", lang)}{render_lane("blood", lang)}</div>
<p class="lanes-shared">{escape(t["shared"])}</p>
</section>

<section class="measured wrap" id="measured" aria-labelledby="measured-title">
<header class="sec-head"><h2 id="measured-title">{escape(t["measured"])}</h2><p>{escape(t["measured_lead"])}</p></header>
<dl class="measures">{render_measured(lang)}</dl>
</section>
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
