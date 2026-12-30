import json
import sys
from html import escape

sys.dont_write_bytecode = True
from parts import ROOT, replace_block

DATA = json.loads((ROOT / "_products/constellation-download.json").read_text(encoding="utf-8"))
T = {
    "ko": {
        "title": "설치",
        "lead": "내려받아 열면 끝입니다. 새 버전은 앱이 알아서 받습니다.",
        "steps": {
            "mac": ("압축을 풀고 별채를 응용 프로그램 폴더로 옮깁니다.", "별채를 엽니다."),
            "windows": ("설치 파일을 실행합니다.", "별채를 엽니다."),
        },
    },
    "en": {
        "title": "Install",
        "lead": "Download it, open it, and you are done. The app fetches new versions itself.",
        "steps": {
            "mac": ("Unzip it and move Constellation to your Applications folder.", "Open Constellation."),
            "windows": ("Run the installer.", "Open Constellation."),
        },
    },
}


def system(item, lang):
    note = f'<p class="tt-dl-note">{escape(item["note"][lang])}</p>' if item.get("note") else ""
    first, *rest = T[lang]["steps"][item["os"]]
    return (
        f'<li><h3>{escape(item["name"][lang])}</h3><p>{escape(item["detail"][lang])}</p>'
        f'<ol class="steps"><li><a class="text-link" href="{escape(item["href"])}" data-tt-os="{item["os"]}" data-tt-button="{escape(item["button"][lang])}">{escape(item["button"][lang])}</a></li>'
        f'<li>{escape(first)}{note}</li>'
        + "".join(f"<li>{escape(step)}</li>" for step in rest)
        + "</ol></li>"
    )


def render(lang):
    t, sums, releases = T[lang], DATA["checksums"], DATA["releases"]
    systems = "".join(system(item, lang) for item in DATA["downloads"])
    return f'''<section class="split wrap" id="download"><h2>{t["title"]}</h2><div class="split-body" data-tt-dl><p class="split-lead">{t["lead"]}</p>
<ul class="systems">{systems}</ul>
<p class="links"><a class="text-link" href="{escape(sums["href"])}">{escape(sums[lang])}</a><a class="text-link" href="{escape(releases["href"])}" target="_blank" rel="noopener">{escape(releases[lang])}</a></p></div></section>'''


for path, lang in (("constellation-app/index.html", "en"), ("ko/constellation/index.html", "ko")):
    page = ROOT / path
    page.write_text(replace_block(page.read_text(encoding="utf-8"), "constellation-download", render(lang)), encoding="utf-8")
    print("wrote", path)
