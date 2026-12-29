"""Generate the project homes from apps.json, keeping homepage cards concise.
Run this after source edits; it also regenerates the details, comparison and index.
"""
import json
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
APPS = json.loads((ROOT / '_products/apps.json').read_text())['apps']

def ttoryeot_commercial(lang):
    engine = '<code>Ttoryeot Document Engine v1.0</code>'
    fill = '<code>/v1/fill</code>'
    if lang == 'ko':
        title = '서버 · AI/RAG 상용 엔진'
        intro = ('한/글 없이 Linux Docker 컨테이너와 폐쇄망에서 HWP 5·HWPX·HML 문서를 병합셀 보존 RAG JSON/Markdown·PDF·PNG로 변환하고, '
                 f'서식을 유지해 텍스트를 치환하는 상용 엔진({engine})을 제공합니다. 외부 통신 0, 처리량 무제한, 매출 연동 로열티·감사권 없는 정액제입니다.')
        pricing, vat = '요금', '부가세 별도'
        plans = [
            ('Community (AGPL-3.0)', '무료', '공개 코어·CLI·MCP·채점기'),
            ('Evaluation', '무료 (30일)', 'Docker 서버·SDK·구조화 추출 전 기능 평가'),
            ('Starter', '월 19,000원 (연 19만 원)',
             '프로덕션 서버 1대 (8 vCPU 이하), RAG 구조화 JSON/Markdown, PDF/PNG, Python/Node SDK, C ABI v1, AGPL 면제'),
            ('Business', '월 99,000원 (연 99만 원)',
             f'프로덕션 서버 4대 (32 vCPU 이하), Starter 전 기능 + HWP 5·HWPX·HML 치환 API({fill}), 우선 지원'),
            ('Enterprise / SI / OEM', '별도 문의',
             '단일 법인 무제한 배포, 폐쇄망 설치팩, SI 납품·제품 내장 재배포(OEM), 소스 에스크로·LTS'),
        ]
        subject = '[또렷 상용] 평가판 및 도입 문의'
        contact = '평가판 · 도입 문의'
        license_label = '상용 라이선스 및 요금표 전문'
    else:
        title = 'Server & AI/RAG Commercial Engine'
        intro = ('Run HWP 5, HWPX, and HML conversion in air-gapped Linux Docker containers without Hancom Office installed — '
                 f'merged-cell RAG JSON/Markdown extraction, PDF/PNG rendering, and format-preserving text replacement ({engine}). '
                 'Zero phone-home, unlimited pages, no revenue royalties or audits.')
        pricing, vat = 'Pricing', 'excl. VAT'
        plans = [
            ('Community (AGPL-3.0)', 'Free', 'open-source core, CLI, MCP, scorer'),
            ('Evaluation', 'Free (30 days)', 'full Docker server, SDKs, and structured extraction'),
            ('Starter', 'KRW 19,000 / mo (KRW 190,000 / yr)',
             '1 production server (up to 8 vCPU), RAG JSON/Markdown, PDF/PNG, Python/Node SDK, C ABI v1, AGPL exemption'),
            ('Business', 'KRW 99,000 / mo (KRW 990,000 / yr)',
             f'4 production servers (up to 32 vCPU), everything in Starter + HWP 5/HWPX/HML fill API ({fill}), priority support'),
            ('Enterprise / SI / OEM', 'Custom',
             'unlimited deployment, air-gapped offline bundle, OEM embedding/redistribution, source escrow &amp; LTS'),
        ]
        subject = '[Ttoryeot Commercial] Evaluation & Licensing'
        contact = 'Request evaluation or license'
        license_label = 'Full commercial license & pricing'
    rows = '\n'.join(
        f'    <div><dt>{escape(name)}</dt><dd>{escape(price)}</dd><dd class="muted">{details}</dd></div>'
        for name, price, details in plans)
    return f'''<section class="project-content wrap" id="commercial"><div class="card">
  <h2>{escape(title)}</h2>
  <p>{intro}</p>
  <h3>{pricing} <span class="small">({vat})</span></h3>
  <dl class="tt-pricing">
{rows}
  </dl>
  <div class="actions small">
    <a class="btn btn-small" href="mailto:support@207studio.dev?subject={quote(subject)}">{contact}</a>
    <a class="text-link" href="https://github.com/207studio-oss/ttoryeot/blob/main/COMMERCIAL-LICENSE.md">{escape(license_label)} <span aria-hidden="true">↗</span></a>
  </div>
</div></section>
'''

def page(app, lang, body):
    ko = lang == 'ko'
    route = app['page']['href_ko' if ko else 'href']
    en = app['page']['href']; kr = app['page']['href_ko']
    name = escape(app['name'][lang]); desc = escape(app['line'][lang], quote=True)
    icon = app.get('icon')
    tile = f'<img src="{escape(icon)}" alt="">' if icon else escape(app['name'][lang][0])
    actions = ''
    if app['id'] == 'ttoryeot':
        download = '내려받기 ↓' if ko else 'Download ↓'
        actions = f'<div class="actions"><a class="btn btn-primary" href="#ttoryeot">{download}</a></div>'
    if app['id'] == 'byeolchae':
        download = '내려받기 ↓' if ko else 'Download ↓'
        actions = f'<div class="actions"><a class="btn btn-primary" href="#download">{download}</a></div>'
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | 207 Studio</title><meta name="description" content="{desc}">
<link rel="canonical" href="https://207studio.dev{route}">
<link rel="alternate" hreflang="en" href="https://207studio.dev{en}">
<link rel="alternate" hreflang="ko" href="https://207studio.dev{kr}">
<link rel="alternate" hreflang="x-default" href="https://207studio.dev{en}">
<meta property="og:title" content="{name} | 207 Studio"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="https://207studio.dev{route}">
<link rel="icon" href="/favicon.ico">
<!-- chrome:head:start -->
<!-- chrome:head:end -->
</head>
<body class="project">
<!-- chrome:top:start -->
<!-- chrome:top:end -->
<main id="main"><header class="project-hero wrap has-tile"><span class="tile" aria-hidden="true">{tile}</span><div><p class="eyebrow">{escape(app['tag'][lang])}</p><h1>{name}</h1><p>{desc}</p>{actions}</div></header>
{body}
</main>
<!-- chrome:foot:start -->
<!-- chrome:foot:end -->
</body></html>
'''

for app in APPS:
    if app['id'] not in ('ttoryeot','checkyboard','kiwi','dekiduck','byeolchae'):
        continue
    for lang in ('en','ko'):
        if app['id']=='ttoryeot':
            ko=lang=='ko'
            sections = (
                ('ttoryeot', '데스크톱' if ko else 'Desktop'),
                ('cli-mcp', 'CLI · MCP'),
                ('toss', '토스' if ko else 'Toss'),
                ('commercial', '서버 · 상용' if ko else 'Server & Commercial'),
                ('compare', '한글과 비교' if ko else 'Document comparison'),
            )
            links = ''.join(f'<a href="#{anchor}">{escape(label)}</a>' for anchor, label in sections)
            nav_label = '또렷 메뉴' if ko else 'Ttoryeot sections'
            nav = f'<nav class="project-sections wrap" aria-label="{nav_label}">{links}</nav>\n'
            body=('  <!-- ttoryeot:start -->\n  <!-- ttoryeot:end -->\n'
                  + '<section class="project-content wrap" id="toss"><div class="card"><h2>'+('토스에서 쓰기' if ko else 'Use it in Toss')+'</h2><p>'
                  + ('휴대폰에서는 토스 앱에서 ‘한글 뷰어 또렷’을 검색해 이용할 수 있어요.' if ko else 'On a phone, search for 한글 뷰어 또렷 in the Toss app.')+'</p></div></section>\n'
                  + ttoryeot_commercial(lang)
                  + '  <!-- compare:start -->\n  <!-- compare:end -->')
            overview='<section class="project-content wrap" id="engine"><div class="card"><h2>'+('엔진' if ko else 'Engine')+'</h2><p>'+escape(app['what'][lang])+'</p><p>'+('대상: ' if ko else 'For: ')+escape(app['for'][lang])+'</p><ul>'+''.join('<li>'+escape(x)+'</li>' for x in app['points'][lang])+'</ul></div></section>\n'
            body=nav+overview+body
        elif app['id']=='byeolchae':
            body='  <!-- constellation-download:start -->\n  <!-- constellation-download:end -->'
        else:
            text=escape(app.get('what',app['line'])[lang])
            body=f'<section class="project-content wrap"><div class="card"><h2>{"소개" if lang=="ko" else "About"}</h2><p>{text}</p>'
            if app.get('for'):
                body+=f'<p>{"대상" if lang=="ko" else "For"}: {escape(app["for"][lang])}</p>'
            if app.get('points'):
                body+='<ul>'+''.join('<li>'+escape(x)+'</li>' for x in app['points'][lang])+'</ul>'
            body+='</div></section>'
        route=app['page'].get('href_'+lang,app['page']['href'])
        dest=ROOT / route.lstrip('/') / 'index.html'
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(page(app,lang,body))
        print('wrote',dest.relative_to(ROOT))

# Generate all dependent sections after writing their page scaffolds.
import subprocess
import sys
for script in ("ttoryeot-gen.py", "constellation-gen.py", "compare-gen.py", "walk-gen.py"):
    subprocess.run([sys.executable, str(ROOT / "_products" / script)], check=True)
subprocess.run([sys.executable, str(ROOT / "_products" / "chrome-gen.py")], check=True)
