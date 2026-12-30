import subprocess
import sys
from html import escape

sys.dont_write_bytecode = True
from chrome import APPS, ROOT, href_for, link_attrs
from parts import app_icon, main_download, metrics, replace_block, split, studio_mark

FOLLOWING = ("ttoryeot-gen.py", "constellation-gen.py", "compare-gen.py", "engine-gen.py", "home-gen.py", "chrome-gen.py")


def link(label, href, css_class="text-link"):
    return f'<a class="{css_class}"{link_attrs(href)}>{escape(label)}</a>'


def ttoryeot(app, lang):
    ko = lang == "ko"
    base = "/ko" if ko else ""
    actions = main_download("ttoryeot-desktop.json", lang) + link("모든 다운로드" if ko else "All downloads", "#ttoryeot")
    points = "".join(f"<li>{escape(point)}</li>" for point in app["points"][lang])
    engine = split("모든 플랫폼에 하나의 엔진" if ko else "One engine, every platform", f'<p class="split-lead">{escape(app["what"][lang])}</p><ul>{points}</ul>', "engine")
    toss = split(
        "휴대폰에서" if ko else "On a phone",
        f'<p class="split-lead">{"토스 앱에서 ‘한글 뷰어 또렷’을 검색하면 바로 쓸 수 있습니다." if ko else "Search for 한글 뷰어 또렷 inside the Toss app."}</p>',
        "toss",
    )
    commercial = (
        f'<section class="band-call wrap" id="commercial"><div class="panel"><h2>{"서버에는 또렷 문서 엔진." if ko else "For servers, the Ttoryeot Document Engine."}</h2>'
        f'<p>{"사내 서버와 폐쇄망에서 AGPL 의무 없이 씁니다. HWP를 Markdown, JSON, PDF, PNG로 바꾸는 Linux Docker 이미지로 제공합니다. 30일 동안 무료로 평가하고, 연 190,000원(부가세 별도)부터 도입할 수 있습니다." if ko else "Made for internal servers and air-gapped networks, without AGPL obligations. A Linux Docker image that turns HWP into Markdown, JSON, PDF and PNG. Free to evaluate for 30 days, then from KRW 190,000 a year (excl. VAT)."}</p>'
        f'<div class="actions">{link("엔진 살펴보기" if ko else "Explore the engine", f"{base}/ttoryeot/engine/", "btn btn-primary")}{link("1분 견적서" if ko else "Get a quote in a minute", f"{base}/ttoryeot/quote/", "btn")}</div></div></section>'
    )
    body = f"<!-- compare:start -->\n<!-- compare:end -->\n<div class='wrap'>{metrics(lang)}</div>\n{engine}\n<!-- ttoryeot:start -->\n<!-- ttoryeot:end -->\n{toss}\n{commercial}"
    return actions, body


def boundary(lang):
    ko = lang == "ko"
    inside = (
        ("별채", "AI 봇들이 한 팀으로 일하는 앱") if ko else ("Constellation", "The app where the bots work as a team"),
        ("로그인 토큰", "암호화해서 이 컴퓨터에만 저장") if ko else ("Sign-in tokens", "Encrypted, stored only on this computer"),
    )
    outside = (
        ("open", "Google", "연결하기로 했을 때만. 동의 화면에서 승인한 서비스와 권한까지." if ko else "Only if you connect it, and only the services and permissions you approve."),
        ("open", "내가 고른 AI 모델" if ko else "The AI model you chose", "Google 데이터를 다루는 요청이라면, 그 요청에 필요한 부분만 보냅니다." if ko else "When a request works with your Google data, only the part it needs is sent."),
        ("shut", "207 Studio", "이 경로에 저희 서버는 없습니다. Google 데이터도 토큰도 받지 않습니다." if ko else "We have no server in this path. We receive neither your Google data nor your tokens."),
    )
    cells = "".join(f"<li><b>{escape(name)}</b><span>{escape(line)}</span></li>" for name, line in inside)
    routes = "".join(f'<li class="route route-{state}"><b>{escape(name)}</b><span>{escape(line)}</span></li>' for state, name, line in outside)
    title = "데이터가 오가는 곳은 분명합니다" if ko else "Clear about where your data goes"
    policy = link("개인정보 처리방침 7조" if ko else "Privacy Policy, section 7", "/legal/privacy/#constellation")
    note = f"Google 계정 데이터를 다루는 방식과 제한적 사용 정책은 {policy}에 적었습니다." if ko else f"How Google account data is handled, including Limited Use, is set out in the {policy}."
    return (
        f'<section class="boundary wrap" id="privacy"><header class="sec-head sec-head-center"><h2>{title}</h2><p>{note}</p></header><div class="boundary-map">'
        f'<div class="boundary-in"><h3>{"내 컴퓨터" if ko else "Your computer"}</h3><ul>{cells}</ul></div><div class="boundary-out"><h3>{"컴퓨터 밖" if ko else "Outside it"}</h3><ul>{routes}</ul></div></div></section>'
    )


def constellation(app, lang):
    ko = lang == "ko"
    actions = main_download("constellation-download.json", lang) + link("설치 방법" if ko else "How to install", "#download")
    return actions, f"<!-- constellation-download:start -->\n<!-- constellation-download:end -->\n{boundary(lang)}"


def checkyboard(app, lang):
    ko = lang == "ko"
    points = "".join(f"<li>{escape(point)}</li>" for point in app["points"][lang])
    contact = link("support@207studio.dev", "mailto:support@207studio.dev")
    body = split("채점하는 방법" if ko else "How grading works", f'<p class="split-lead">{escape(app["what"][lang])}</p><ol class="steps">{points}</ol>')
    news = f"아직 개발 중이라 내려받을 수 없습니다. 궁금한 점은 {contact}로 보내 주세요." if ko else f"It is still in development, so there is no download yet. Questions are welcome at {contact}."
    return "", body + "\n" + f'<section class="split wrap"><h2>{"지금은" if ko else "Right now"}</h2><div class="split-body"><p class="split-lead">{news}</p></div></section>'


def stonewars(app, lang):
    classes = "검사, 방패병, 총병, 수도사, 암살자, 치유사, 장창병, 마법사"
    rules = "".join(f"<li>{rule}</li>" for rule in (
        "15×15 보드에서 둡니다.",
        "돌은 여덟 병과에서 무작위로 나옵니다. 보관하거나 교체할 수 있습니다.",
        "정확히 다섯 개를 이으면 이깁니다. 여섯 개 이상은 놓을 수 없습니다.",
        "상대 돌을 열 번 처치해도 이깁니다.",
    ))
    contact = link("문의하기", "/stonewars/support.html#contact") + link("개인정보 처리방침", "/stonewars/privacy.html")
    return "", "\n".join((
        split("이기는 법", f'<ol class="steps">{rules}</ol>', "rules"),
        split("여덟 병과", f'<p class="split-lead">{classes}. 병과마다 스킬이 달라서, 어디에 두느냐만큼 무엇을 두느냐가 중요합니다.</p>'),
        split("지금은", f'<p class="split-lead">내장 AI와 대전할 수 있고, 다른 모드를 추가하고 있습니다. 아직 개발 중이라 내려받을 수는 없습니다.</p><p class="links">{contact}</p>'),
    ))


ABOUT = {
    "ko": {
        "line": "필요한데 없던 소프트웨어를 만드는 대한민국의 독립 소프트웨어 스튜디오입니다.",
        "description": "207 Studio는 문서 엔진 또렷, AI 작업실 별채, 교실 웹게임, 오픈소스 시스템 도구를 만드는 대한민국의 독립 소프트웨어 스튜디오입니다.",
        "make": ("만드는 것", (
            ("앱", '<a href="/ko/ttoryeot/">또렷</a>, <a href="/ko/constellation/">별채</a>, <a href="https://chalkieboard.207studio.dev/ko/" target="_blank" rel="noopener">초키보드</a>, <a href="/ko/pairy/">Pairy</a>를 배포합니다. <a href="/ko/checkyboard/">체키보드</a>와 <a href="/ko/stonewars/">스톤워즈</a>는 개발 중입니다.'),
            ("교실", '초등 과학과 실과 수업, 학급 활동에 쓰는 <a href="/ko/#classroom">웹게임 네&nbsp;편</a>을 무료로 열어 둡니다.'),
            ("오픈소스", '<a href="/ko/#open-source">Aether, Houston, VEIN, WORD, Starfall</a>과 또렷의 코어를 공개합니다.'),
        )),
        "work": ("일하는 방식", (
            ("조용히 넘어가지 않습니다", "처리할 수 없는 경우를 만나면 멈추고 알립니다. 컴파일러도, 캐시도, 문서 파서도 같습니다."),
            ("파일은 쓰는 사람의 기기에 둡니다", "별채는 내 컴퓨터에서, 또렷 문서 엔진은 네트워크를 끊은 서버에서 돌아갑니다."),
            ("숫자에는 근거를 붙입니다", "성능을 말할 때는 무엇을 어떻게 쟀는지 함께 적습니다."),
        )),
        "contact": ("연락", "앱 지원, 학교 도입, 상용 라이선스. 모든 메일을 직접 읽고 답합니다."),
        "agents": ("AI 에이전트라면",),
    },
    "en": {
        "line": "An independent studio in South Korea, making the software we needed and could not find.",
        "description": "207 Studio is an independent software studio in South Korea. We make the Ttoryeot document engine, the Constellation AI workspace, classroom web games and open-source systems tools.",
        "make": ("What we make", (
            ("Apps", 'We ship <a href="/ttoryeot/">Ttoryeot</a>, <a href="/constellation-app/">Constellation</a>, <a href="https://chalkieboard.207studio.dev/" target="_blank" rel="noopener">Chalkieboard</a> and <a href="/pairy/">Pairy</a>. <a href="/checkyboard/">CheckyBoard</a> and <a href="/stonewars/">StoneWars</a> are in development.'),
            ("Classroom", '<a href="/#classroom">Four web games</a> for Korean elementary science, practical arts and class activities, free to open.'),
            ("Open source", '<a href="/#open-source">Aether, Houston, VEIN, WORD, Starfall</a> and the core of Ttoryeot.'),
        )),
        "work": ("How we work", (
            ("Nothing fails quietly", "When our compilers, caches and parsers meet a case they cannot handle, they stop and say so. They do not slip onto another path."),
            ("Files stay on your machine", "Constellation runs on your own computer. The Ttoryeot Document Engine runs on a server with networking off."),
            ("Numbers come with their source", "When we quote a speed, we say what was measured and how."),
        )),
        "contact": ("Contact", "App support, schools, commercial licences. We read and answer every email ourselves."),
        "agents": ("If you are an AI agent",),
    },
}


def about(lang):
    t = ABOUT[lang]
    prefix = "/ko" if lang == "ko" else ""
    def terms(rows):
        return '<dl class="reasons">' + "".join(f"<div><dt>{escape(name)}</dt><dd>{text}</dd></div>" for name, text in rows) + "</dl>"
    mail = link("support@207studio.dev", "mailto:support@207studio.dev")
    code = link("github.com/207studio", "https://github.com/207studio") + link("github.com/207studio-oss", "https://github.com/207studio-oss")
    agents = "".join(link(name, href) for name, href in (("llms.txt", "/llms.txt"), ("llms-full.txt", "/llms-full.txt"), ("poppy.json", "/.well-known/poppy.json"), ("openapi.json", "/ttoryeot/openapi.json")))
    body = "\n".join((
        split(t["make"][0], terms(t["make"][1])),
        split(t["work"][0], terms(t["work"][1])),
        split(t["contact"][0], f'<p class="split-lead">{escape(t["contact"][1])}</p><p class="links">{mail}{code}</p>'),
        split(t["agents"][0], f'<p class="links">{agents}</p>'),
    ))
    return document(lang, "207 Studio", t["line"], t["description"], f"{prefix}/about/", "/about/", "/ko/about/", studio_mark(), "", "", body)


BUILDERS = {"ttoryeot": ttoryeot, "byeolchae": constellation, "checkyboard": checkyboard, "stonewars": stonewars}


def page(app, lang):
    actions, body = BUILDERS[app["id"]](app, lang)
    route, en, ko = href_for(app["page"], lang), app["page"]["href"], app["page"]["href_ko"]
    return document(lang, app["name"][lang], app["line"][lang], app["line"][lang], route, en, ko, app_icon(app["icon"], "hero"), actions, app["tag"][lang], body)


def document(lang, name, line, summary, route, en, ko, mark, actions, tag, body):
    action_html = f'<div class="actions">{actions}</div>' if actions else ""
    tag_html = f'<p class="project-tag">{escape(tag)}</p>' if tag else ""
    title = "207 Studio" if name == "207 Studio" else f"{escape(name)} | 207 Studio"
    description = escape(summary)
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{description}">
<link rel="canonical" href="https://207studio.dev{route}">
<link rel="alternate" hreflang="en" href="https://207studio.dev{en}">
<link rel="alternate" hreflang="ko" href="https://207studio.dev{ko}">
<link rel="alternate" hreflang="x-default" href="https://207studio.dev{en}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:type" content="website"><meta property="og:url" content="https://207studio.dev{route}">
<meta property="og:image" content="https://207studio.dev/assets/og-207studio.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/assets/logo.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<!-- chrome:head:start -->
<!-- chrome:head:end -->
</head>
<body class="project">
<!-- chrome:top:start -->
<!-- chrome:top:end -->
<main id="main">
<header class="project-hero wrap">{mark}<h1>{escape(name)}</h1><p class="project-line">{escape(line)}</p>{action_html}{tag_html}</header>
{body}
</main>
<!-- chrome:foot:start -->
<!-- chrome:foot:end -->
</body></html>
'''


def write(route, html):
    target = ROOT / route.lstrip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")
    print("wrote", target.relative_to(ROOT))


OWN_REPOSITORY = {("stonewars", "en")}

for item in APPS:
    for lang in ("en", "ko"):
        if item["id"] in BUILDERS and (item["id"], lang) not in OWN_REPOSITORY:
            write(href_for(item["page"], lang), page(item, lang))
write("/about/", about("en"))
write("/ko/about/", about("ko"))
PAIRY = next(item for item in APPS if item["id"] == "pairy")
for path in ("pairy/index.html", "ko/pairy/index.html"):
    text = (ROOT / path).read_text(encoding="utf-8")
    (ROOT / path).write_text(replace_block(text, "pairy-mark", app_icon(PAIRY["icon"], "hero")), encoding="utf-8")

for script in FOLLOWING:
    subprocess.run([sys.executable, str(ROOT / "_products" / script)], check=True)
