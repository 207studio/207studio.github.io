import json
import subprocess
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS = json.loads((ROOT / "_products/apps.json").read_text(encoding="utf-8"))["apps"]


def ttoryeot_commercial_cta(lang):
    if lang == "ko":
        return (
            '<section class="project-content wrap" id="commercial"><div class="card">\n'
            '  <h2>기업 · 서버용 문서 엔진이 필요하신가요?</h2>\n'
            '  <p>개인용 데스크톱 앱과 오픈소스 코어는 무료입니다. 사내 Linux Docker 서버·폐쇄망 AI/RAG 파이프라인에서 AGPL 의무 없이 쓰려면 상용 문서 엔진(<code>Ttoryeot Document Engine v1.0</code>, 30일 무료 평가 · 연 19만 원부터)을 전용 페이지에서 확인해 보세요.</p>\n'
            '  <div class="actions small">\n'
            '    <a class="btn btn-primary btn-small" href="/ko/ttoryeot/engine/">기업용 문서 엔진 보기 →</a>\n'
            '    <a class="btn btn-small" href="/ko/ttoryeot/quote/">1분 견적서 · 세금계산서</a>\n'
            '  </div>\n'
            '</div></section>\n'
        )
    return (
        '<section class="project-content wrap" id="commercial"><div class="card">\n'
        '  <h2>Need a Linux server or AI/RAG document engine?</h2>\n'
        '  <p>The desktop app and AGPL core are free. For air-gapped Linux Docker deployment, RAG JSON/Markdown extraction, and AGPL exemption (30-day free trial · from KRW 190,000/yr), see the dedicated commercial engine page.</p>\n'
        '  <div class="actions small">\n'
        '    <a class="btn btn-primary btn-small" href="/ttoryeot/engine/">Ttoryeot Commercial Engine →</a>\n'
        '    <a class="btn btn-small" href="/ttoryeot/quote/">Instant Quote &amp; Tax Invoice</a>\n'
        '  </div>\n'
        '</div></section>\n'
    )


def constellation_onboarding(lang):
    if lang == "ko":
        return (
            '<section class="project-content wrap" id="onboarding"><div class="card">\n'
            '  <h2>3단계 온보딩</h2>\n'
            '  <ol class="p-steps">\n'
            '    <li><h3>OS에 맞는 설치 파일 받기</h3><p>위 버튼은 현재 기기(Apple 실리콘 macOS 14+ 또는 Windows 10/11 x64)에 맞는 최신 버전을 자동 선택합니다.</p></li>\n'
            '    <li><h3>로컬 우선 실행 · 자동 업데이트</h3><p>별채는 사용자 컴퓨터에서 직접 실행되며, 설치 후 새 버전이 나오면 앱이 스스로 업데이트합니다.</p></li>\n'
            '    <li><h3>도구와 계정 안전 연결</h3><p>Google 등 외부 계정을 연결해도 토큰은 로컬 기기에 암호화 저장되며, 207 Studio 서버를 거치지 않습니다.</p></li>\n'
            '  </ol>\n'
            '</div></section>\n'
            '<section class="project-content wrap" id="privacy"><div class="card">\n'
            '  <h2>개인정보 · 로컬 우선 원칙</h2>\n'
            '  <p>별채는 클라우드 중계 서버 없이 사용자의 컴퓨터에서 동작합니다. Google API 연결 시 토큰 처리 및 제한적 사용 정책은 <a href="/legal/privacy/#constellation">개인정보 처리방침 7조</a>에서 확인할 수 있습니다.</p>\n'
            '</div></section>\n'
        )
    return (
        '<section class="project-content wrap" id="onboarding"><div class="card">\n'
        '  <h2>Three-step onboarding</h2>\n'
        '  <ol class="p-steps">\n'
        '    <li><h3>Download for your OS</h3><p>The button above picks the signed package for Apple Silicon macOS 14+ or Windows 10/11 x64 automatically.</p></li>\n'
        '    <li><h3>Run local-first with auto-updates</h3><p>Constellation executes on your own machine and updates itself in place as new desktop builds ship.</p></li>\n'
        '    <li><h3>Connect accounts safely</h3><p>Optional Google OAuth tokens are encrypted locally on your device and never pass through a 207 Studio relay server.</p></li>\n'
        '  </ol>\n'
        '</div></section>\n'
        '<section class="project-content wrap" id="privacy"><div class="card">\n'
        '  <h2>Local-first architecture &amp; privacy</h2>\n'
        '  <p>Constellation runs directly on your machine with no 207 Studio relay in the data path. Full Google API Limited Use details live in <a href="/legal/privacy/#constellation">Privacy Policy Section 7</a>.</p>\n'
        '</div></section>\n'
    )


def page(app, lang, body):
    ko = lang == "ko"
    route = app["page"]["href_ko" if ko else "href"]
    en = app["page"]["href"]
    kr = app["page"]["href_ko"]
    name = escape(app["name"][lang])
    desc = escape(app["line"][lang], quote=True)
    icon = app.get("icon")
    mono = app.get("monogram", {}).get(lang) or app["name"][lang][0]
    tile = f'<img src="{escape(icon)}" alt="">' if icon else escape(mono)
    actions = ""
    if app["id"] == "ttoryeot":
        dl = "내려받기 ↓" if ko else "Download ↓"
        eng_href = "/ko/ttoryeot/engine/" if ko else "/ttoryeot/engine/"
        eng_label = "기업용 문서 엔진 →" if ko else "Commercial Engine →"
        actions = (
            f'<div class="actions">'
            f'<a class="btn btn-primary" href="#ttoryeot">{dl}</a>'
            f'<a class="btn" href="{eng_href}">{eng_label}</a>'
            f'</div>'
        )
    elif app["id"] == "byeolchae":
        dl = "내려받기 ↓" if ko else "Download ↓"
        actions = f'<div class="actions"><a class="btn btn-primary" href="#download">{dl}</a></div>'
    return (
        f'<!doctype html>\n'
        f'<html lang="{lang}"><head>\n'
        f'<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>{name} | 207 Studio</title><meta name="description" content="{desc}">\n'
        f'<link rel="canonical" href="https://207studio.dev{route}">\n'
        f'<link rel="alternate" hreflang="en" href="https://207studio.dev{en}">\n'
        f'<link rel="alternate" hreflang="ko" href="https://207studio.dev{kr}">\n'
        f'<link rel="alternate" hreflang="x-default" href="https://207studio.dev{en}">\n'
        f'<meta property="og:title" content="{name} | 207 Studio"><meta property="og:description" content="{desc}">'
        f'<meta property="og:type" content="website"><meta property="og:url" content="https://207studio.dev{route}">\n'
        f'<link rel="icon" href="/favicon.ico">\n'
        f'<!-- chrome:head:start -->\n<!-- chrome:head:end -->\n'
        f'</head>\n'
        f'<body class="project">\n'
        f'<!-- chrome:top:start -->\n<!-- chrome:top:end -->\n'
        f'<main id="main"><header class="project-hero wrap has-tile"><span class="tile" aria-hidden="true">{tile}</span>'
        f'<div><p class="eyebrow">{escape(app["tag"][lang])}</p><h1>{name}</h1><p>{desc}</p>{actions}</div></header>\n'
        f'{body}\n'
        f'</main>\n'
        f'<!-- chrome:foot:start -->\n<!-- chrome:foot:end -->\n'
        f'</body></html>\n'
    )


for app in APPS:
    if app["id"] not in ("ttoryeot", "checkyboard", "byeolchae"):
        continue
    for lang in ("en", "ko"):
        ko = lang == "ko"
        if app["id"] == "ttoryeot":
            eng_href = "/ko/ttoryeot/engine/" if ko else "/ttoryeot/engine/"
            sections = (
                ("#ttoryeot", "데스크톱" if ko else "Desktop"),
                ("#cli-mcp", "CLI · MCP"),
                ("#toss", "토스" if ko else "Toss"),
                ("#compare", "한글과 비교" if ko else "Document comparison"),
                (eng_href, "기업용 엔진 →" if ko else "Commercial Engine →"),
            )
            links = "".join(f'<a href="{href}">{escape(label)}</a>' for href, label in sections)
            nav_label = "또렷 메뉴" if ko else "Ttoryeot sections"
            nav = f'<nav class="project-sections wrap" aria-label="{nav_label}">{links}</nav>\n'
            overview = (
                '<section class="project-content wrap" id="engine"><div class="card"><h2>'
                + ("엔진" if ko else "Engine")
                + "</h2><p>"
                + escape(app["what"][lang])
                + "</p><p>"
                + ("대상: " if ko else "For: ")
                + escape(app["for"][lang])
                + "</p><ul>"
                + "".join("<li>" + escape(x) + "</li>" for x in app["points"][lang])
                + "</ul></div></section>\n"
            )
            toss = (
                '<section class="project-content wrap" id="toss"><div class="card"><h2>'
                + ("토스에서 쓰기" if ko else "Use it in Toss")
                + "</h2><p>"
                + (
                    "휴대폰에서는 토스 앱에서 ‘한글 뷰어 또렷’을 검색해 이용할 수 있어요."
                    if ko
                    else "On a phone, search for 한글 뷰어 또렷 in the Toss app."
                )
                + "</p></div></section>\n"
            )
            body = (
                nav
                + overview
                + "  <!-- ttoryeot:start -->\n  <!-- ttoryeot:end -->\n"
                + toss
                + ttoryeot_commercial_cta(lang)
                + "  <!-- compare:start -->\n  <!-- compare:end -->"
            )
        elif app["id"] == "byeolchae":
            body = (
                "  <!-- constellation-download:start -->\n  <!-- constellation-download:end -->\n"
                + constellation_onboarding(lang)
            )
        else:
            text = escape(app.get("what", app["line"])[lang])
            body = f'<section class="project-content wrap"><div class="card"><h2>{"소개" if ko else "About"}</h2><p>{text}</p>'
            if app.get("for"):
                body += f'<p>{"대상" if ko else "For"}: {escape(app["for"][lang])}</p>'
            if app.get("points"):
                body += "<ul>" + "".join("<li>" + escape(x) + "</li>" for x in app["points"][lang]) + "</ul>"
            body += "</div></section>"
        route = app["page"].get("href_" + lang, app["page"]["href"])
        dest = ROOT / route.lstrip("/") / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page(app, lang, body), encoding="utf-8")
        print("wrote", dest.relative_to(ROOT))

for script in ("ttoryeot-gen.py", "constellation-gen.py", "compare-gen.py", "home-gen.py"):
    subprocess.run([sys.executable, str(ROOT / "_products" / script)], check=True)
subprocess.run([sys.executable, str(ROOT / "_products" / "chrome-gen.py")], check=True)
