import sys
from html import escape

sys.dont_write_bytecode = True
from chrome import APPS
from parts import ROOT, app_icon, copy_block, replace_block, split

ICON = next(app["icon"] for app in APPS if app["id"] == "ttoryeot")
HOST = "http://127.0.0.1:8080"
START = """docker run --rm -p 127.0.0.1:8080:8080 \\
  -e TTORYEOT_EVAL_UNLICENSED=true \\
  ttoryeot/engine:1.0 serve

curl -s http://127.0.0.1:8080/healthz"""
LICENSE = "https://github.com/207studio-oss/ttoryeot/blob/main/COMMERCIAL-LICENSE.md"


def post(path, tail=""):
    return f'curl -s --data-binary @notice.hwp \\\n  "{HOST}{path}"{tail}'


CALLS = (
    ("markdown", {"ko": "표를 살려 Markdown으로", "en": "Markdown, tables intact"}, "POST /v1/extract",
     {"ko": "병합한 셀까지 보존한 Markdown을 돌려줍니다. 검색과 RAG에 바로 넣을 수 있습니다.", "en": "Returns Markdown that keeps merged cells, ready for search and RAG."},
     post("/v1/extract?format=markdown&mode=layout")),
    ("json", {"ko": "구조를 담은 JSON으로", "en": "Structured JSON"}, "POST /v1/extract",
     {"ko": "문서 구조를 ttoryeot.doc/v1 스키마의 JSON으로 돌려줍니다.", "en": "Returns the document structure as JSON in the ttoryeot.doc/v1 schema."},
     post("/v1/extract?format=json&mode=layout")),
    ("pdf", {"ko": "PDF로", "en": "PDF"}, "POST /v1/render/pdf",
     {"ko": "문서를 PDF로 그립니다. pages로 필요한 쪽만 고를 수 있습니다.", "en": "Renders the document to PDF. Use pages to pick only the ones you need."},
     post("/v1/render/pdf", " -o out.pdf")),
    ("png", {"ko": "쪽 이미지로", "en": "Page images"}, "POST /v1/render/png",
     {"ko": "한 쪽을 PNG로 그립니다. 해상도는 1200dpi까지 정할 수 있습니다.", "en": "Renders one page to PNG, at up to 1200 dpi."},
     post("/v1/render/png?page=1&dpi=144", " -o page1.png")),
    ("fill", {"ko": "양식의 빈칸 채우기", "en": "Fill in a form"}, "POST /v1/fill",
     {"ko": "지정한 문구를 글자·문단·표 서식 그대로 바꿔 같은 형식의 파일로 돌려줍니다. Business 플랜부터 제공합니다.", "en": "Replaces the text you name, keeps character, paragraph and table formatting, and returns the same file format. Included from the Business plan."},
     '{\n  "document_base64": "…",\n  "replacements": [\n    { "search": "{{이름}}", "replacement": "홍길동" }\n  ]\n}'),
)

T = {
    "ko": {
        "title": "또렷 문서 엔진",
        "line": "HWP를 Markdown, JSON, PDF, PNG로 바꾸는 서버. 한글 없이, 인터넷 없이 돌아갑니다.",
        "tag": "Linux Docker, v1.0. HWP 5·HWP 3.0·HWPX·HML·HWT·DOCX·DOC·RTF",
        "quote": "1분 견적서",
        "quote_href": "/ko/ttoryeot/quote/",
        "try": "무료로 평가하기",
        "calls": "호출 한 번으로 변환합니다.",
        "spec": "OpenAPI 3.1 명세",
        "compare": ("한글 12.30과 출력 비교", "/ko/ttoryeot/#compare"),
        "eval": "30일 무료 평가",
        "eval_lead": "견적서 페이지나 이메일로 요청하시면 비운영 환경에서 30일 동안 쓸 수 있는 Docker 이미지를 보내 드립니다. 가지고 계신 문서로 바로 품질을 확인해 보세요.",
        "eval_label": "실행하고 상태 확인",
        "zero": "외부로 나가는 데이터",
        "zero_lead": "엔진도, 오프라인 서명 라이선스 파일도 외부 서버에 연결하지 않습니다. {code}에서 그대로 동작합니다.",
        "why": "운영 환경에 맞췄습니다",
        "reasons": (
            ("정액제", "문서 수와 쪽 수에 제한이 없습니다. 매출 연동 로열티도, 회계 감사권도 없습니다."),
            ("공개된 코어", "파서, 레이아웃, 렌더러가 GitHub에 AGPL-3.0으로 공개되어 있습니다. 공급사가 하나라서 생기는 위험을 줄입니다."),
            ("글꼴은 가져오는 대로", "한컴 글꼴은 들어 있지 않습니다. Noto CJK와 Liberation을 내장했고, 보유한 글꼴 폴더를 /fonts:ro로 연결하면 바로 씁니다."),
            ("어디서든 호출", "HTTP API라 Java(전자정부프레임워크), Python, Node, Go에서 바로 부릅니다. 외부 의존성 없는 Python·Node SDK가 있고, Python SDK에는 LangChain·LlamaIndex 로더가 들어 있습니다."),
            ("직접 내장", "C ABI v1(ttoryeot-capi)로 C, C++, C#, Python ctypes에 넣을 수 있습니다. 모든 진입점에서 패닉을 막습니다."),
            ("관측", "/healthz로 상태와 라이선스를, /metrics로 Prometheus 지표를 봅니다."),
        ),
        "pricing": "요금",
        "vat": "부가세 별도. 연간 요금은 2개월 할인가입니다.",
        "plans": (
            ("evaluation", "Evaluation", "무료", "30일", "비운영 환경에서 모든 기능을 평가합니다."),
            ("starter-year", "Starter", "190,000원", "1년. 월 19,000원", "운영 서버 1대, 8 vCPU까지. 추출, PDF·PNG, SDK, C ABI, AGPL 면제. 이메일은 3영업일 안에 답합니다."),
            ("business-year", "Business", "990,000원", "1년. 월 99,000원", "운영 서버 4대, 32 vCPU까지. Starter 전체에 양식 채우기 API. 다음 영업일에 답하고, 재현 문서를 먼저 봅니다."),
            ("enterprise", "Enterprise·SI·OEM", "문의", "계약", "단일 법인 무제한 배포, 폐쇄망 설치팩, 납품과 제품 내장, 소스 에스크로, LTS."),
        ),
        "choose": "견적서 만들기",
        "billing": "월간 요금은 준비 중인 국내 카드 자동결제 전용입니다. 전자세금계산서와 계좌이체는 연간 선납과 Enterprise부터 됩니다.",
        "license": "상용 라이선스 전문",
        "mail": ("이메일로 문의", "mailto:support@207studio.dev?subject=%5B%EB%98%90%EB%A0%B7%20%EC%83%81%EC%9A%A9%5D%20%EB%8F%84%EC%9E%85%20%EB%AC%B8%EC%9D%98"),
        "free": "개인 PC에서 파일을 열거나 고치는 일이라면",
        "free_link": ("무료 데스크톱 앱", "/ko/ttoryeot/"),
        "free_tail": "이면 됩니다.",
    },
    "en": {
        "title": "Ttoryeot Document Engine",
        "line": "A server that turns HWP into Markdown, JSON, PDF and PNG. No 한글, no internet connection.",
        "tag": "Linux Docker, v1.0. Reads HWP 5, HWP 3.0, HWPX, HML, HWT, DOCX, DOC and RTF",
        "quote": "Get a quote in a minute",
        "quote_href": "/ttoryeot/quote/",
        "try": "Evaluate for free",
        "calls": "One call, any format.",
        "spec": "OpenAPI 3.1 spec",
        "compare": ("Output compared with 한글 12.30", "/ttoryeot/#compare"),
        "eval": "Free for 30 days",
        "eval_lead": "Ask on the quote page or by email and we send a Docker image you can use for 30 days outside production. Try it on your own documents.",
        "eval_label": "Start it and check its health",
        "zero": "leaves your network.",
        "zero_lead": "Neither the engine nor its offline signed licence file connects to an outside server. It runs as is under {code}.",
        "why": "Built for operations",
        "reasons": (
            ("Flat price", "No limit on documents or pages. No revenue royalty and no audit clause."),
            ("An open core", "The parser, layout and renderer are public on GitHub under AGPL-3.0, which lowers the risk of depending on a single vendor."),
            ("Bring your own fonts", "No Hancom fonts are included. Noto CJK and Liberation are built in, and a font folder mounted at /fonts:ro is picked up right away."),
            ("Call it from anything", "It is an HTTP API, so Java, Python, Node and Go all work. The Python and Node SDKs have no dependencies, and the Python one includes LangChain and LlamaIndex loaders."),
            ("Embed it", "C ABI v1 (ttoryeot-capi) goes straight into C, C++, C# or Python ctypes. Every entry point contains panics."),
            ("Watch it", "/healthz reports status and licence. /metrics serves Prometheus metrics."),
        ),
        "pricing": "Pricing",
        "vat": "Excluding VAT. Annual prices already take two months off.",
        "plans": (
            ("evaluation", "Evaluation", "Free", "30 days", "Every feature, outside production."),
            ("starter-year", "Starter", "KRW 190,000", "a year, or 19,000 a month", "One production server, up to 8 vCPU. Extraction, PDF and PNG, SDKs, C ABI, AGPL exemption. Email answered within 3 business days."),
            ("business-year", "Business", "KRW 990,000", "a year, or 99,000 a month", "Four production servers, up to 32 vCPU. All of Starter plus the form-fill API. Answered the next business day, with your sample documents looked at first."),
            ("enterprise", "Enterprise, SI, OEM", "Let’s talk", "by contract", "Unlimited deployment, offline install bundle, SI delivery and product embedding, source escrow, LTS."),
        ),
        "choose": "Make a quote",
        "billing": "Monthly plans will be paid by Korean card only, and card checkout is still being prepared. Tax invoices and bank transfer are available for annual plans and Enterprise.",
        "license": "Full commercial licence",
        "mail": ("Email us", "mailto:support@207studio.dev?subject=%5BTtoryeot%20Commercial%5D%20Licensing%20Inquiry"),
        "free": "Just opening or editing files on your own computer? The",
        "free_link": ("free desktop app", "/ttoryeot/"),
        "free_tail": "does that.",
    },
}


def link(label, href, css_class="text-link"):
    external = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'<a class="{css_class}" href="{escape(href)}"{external}>{escape(label)}</a>'


def calls(lang):
    return "\n".join(
        f'<h3 class="ask"><button type="button" data-ask aria-expanded="true" aria-controls="call-{key}">{escape(ask[lang])}</button></h3>\n'
        f'<div class="ask-panel" id="call-{key}"><p class="ask-name">{escape(name)}</p><div class="ask-body"><p class="ask-line">{escape(line[lang])}</p>{copy_block(code, lang)}</div></div>'
        for key, ask, name, line, code in CALLS
    )


def plan(entry, t):
    key, name, price, period, what = entry
    href = f'{t["quote_href"]}?plan={key}'
    return (
        f'<li><h3>{escape(name)}</h3><p class="plan-price">{escape(price)}</p><p class="plan-period">{escape(period)}</p>'
        f'<p>{escape(what)}</p>{link(t["choose"], href)}</li>'
    )


def render(lang):
    t = T[lang]
    reasons = "".join(f"<div><dt>{escape(name)}</dt><dd>{escape(line)}</dd></div>" for name, line in t["reasons"])
    return f'''<main id="main">
<header class="project-hero wrap">{app_icon(ICON, "hero")}<h1>{escape(t["title"])}</h1><p class="project-line">{escape(t["line"])}</p>
<div class="actions">{link(t["quote"], t["quote_href"], "btn btn-primary")}{link(t["try"], "#eval", "btn")}</div><p class="project-tag">{escape(t["tag"])}</p></header>
<section class="calls wrap" id="api" aria-labelledby="calls-title"><header class="sec-head sec-head-center"><h2 id="calls-title">{escape(t["calls"])}</h2></header>
<div class="asks" data-finder>
{calls(lang)}
</div>
<p class="links">{link(t["spec"], "/ttoryeot/openapi.json")}{link(*t["compare"])}</p></section>
<section class="zero wrap" id="offline"><div class="panel panel-dark"><h2><b>0 B</b> <span>{escape(t["zero"])}</span></h2><p>{escape(t["zero_lead"]).format(code="<code>docker run --network none</code>")}</p></div></section>
{split(t["eval"], f'<p class="split-lead">{escape(t["eval_lead"])}</p>{copy_block(START, lang, t["eval_label"])}', "eval")}
{split(t["why"], f'<dl class="reasons">{reasons}</dl>', "features")}
<section class="pricing wrap" id="pricing"><header class="sec-head sec-head-center"><h2>{escape(t["pricing"])}</h2><p>{escape(t["vat"])}</p></header>
<ul class="plans">{"".join(plan(entry, t) for entry in t["plans"])}</ul>
<p class="pricing-note">{escape(t["billing"])}</p>
<p class="links">{link(t["license"], LICENSE)}{link(*t["mail"])}</p>
<p class="pricing-note">{escape(t["free"])} {link(*t["free_link"])}{"" if lang == "ko" else " "}{escape(t["free_tail"])}</p></section>
</main>'''


for path, lang in (("ttoryeot/engine/index.html", "en"), ("ko/ttoryeot/engine/index.html", "ko")):
    page = ROOT / path
    text = page.read_text(encoding="utf-8")
    updated = replace_block(text, "engine", render(lang))
    if updated != text:
        page.write_text(updated, encoding="utf-8")
        print("wrote", path)
