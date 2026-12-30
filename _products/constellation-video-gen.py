import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--preview", action="store_true")
parser.add_argument("--output", type=Path)
parser.add_argument("--preview-data", type=Path)
parser.add_argument("--intro-root", type=Path)
args = parser.parse_args()
source_root = args.intro_root or ROOT

if args.preview_data and not args.preview:
    parser.error("preview-only data")
if args.preview and (
    not args.output or any(args.output.resolve().is_relative_to(r.resolve()) for r in [ROOT, source_root])
):
    parser.error("preview output must be outside site trees")

data = json.loads((args.preview_data or ROOT / "_products/constellation-video.json").read_text(encoding="utf-8"))
basis = data.get("publication_basis")
if not isinstance(basis, str) or not basis.strip():
    raise SystemExit("publication_basis is required")
for field in ("title", "summary", "ai_label", "provenance"):
    text = data.get(field)
    if not isinstance(text, dict):
        raise SystemExit("localized text is required: " + field)
    for lang in ("en", "ko"):
        if not isinstance(text.get(lang), str) or not text[lang].strip():
            raise SystemExit(f"localized text is required: {field}_{lang}")

keys = {}
for lang in ("en", "ko"):
    for kind, ext, limit in (
        ("mp4", ".mp4", 12 * 1024**2),
        ("webm", ".webm", 10 * 1024**2),
        ("poster", ".webp", 180 * 1024),
        ("captions", ".vtt", 30 * 1024),
        ("transcript", ".txt", 30 * 1024),
    ):
        keys[f"{kind}_{lang}"] = (ext, limit, kind != "webm")

missing = []
for key, (ext, limit, required) in keys.items():
    src = data.get(key)
    if not src:
        if required:
            missing.append(key)
        continue
    if not src.startswith("/assets/constellation/") or ".." in Path(src).parts:
        raise SystemExit("invalid local asset: " + key)
    f = (args.output if args.preview else source_root) / src.lstrip("/")
    if not f.is_file() or f.suffix != ext or f.stat().st_size > limit:
        raise SystemExit("missing, wrong format or oversized: " + key)
    if key.startswith("captions") and not f.read_text(encoding="utf-8").startswith("WEBVTT"):
        raise SystemExit("invalid VTT: " + key)

if not args.preview:
    if missing:
        raise SystemExit("video assets missing: " + ", ".join(missing))
    if not all(data.get("clearance", {}).get(k) is True for k in ("publication_authorized", "ai_label", "watermark")):
        raise SystemExit("publication clearance incomplete")

targets = [("en", "constellation-app/index.html"), ("ko", "ko/constellation/index.html")]
outputs = []
for lang, route in targets:
    ko = lang == "ko"
    if data.get("mp4_" + lang):
        sources = "".join(
            f'<source src="{escape(data[k + "_" + lang])}" type="video/{k}">'
            for k in ("webm", "mp4")
            if data.get(k + "_" + lang)
        )
        tracks = "".join(
            f'<track kind="captions" src="{escape(data["captions_" + code])}" srclang="{code}" label="{label}"'
            + (" default" if code == lang else "")
            + ">"
            for code, label in (("ko", "한국어"), ("en", "English"))
            if data.get("captions_" + code)
        )
        poster = f' poster="{escape(data["poster_" + lang])}"' if data.get("poster_" + lang) else ""
        media = f'<video controls playsinline preload="none" width="1280" height="720"{poster}>{sources}{tracks}</video>'
    else:
        media = '<div class="constellation-video-placeholder">' + ("영상 준비 중" if ko else "Video pending") + "</div>"
    transcript = (
        f'<a href="{escape(data["transcript_" + lang])}">{"대본 읽기" if ko else "Read the transcript"}</a>'
        if data.get("transcript_" + lang)
        else "<span>" + ("대본 준비 중" if ko else "Transcript pending") + "</span>"
    )
    warning = (
        '<p class="constellation-video-preview">'
        + ("미리보기 전용 · 공개 권한 확인 대기" if ko else "Preview only · publication clearance pending")
        + "</p>"
        if args.preview
        else ""
    )
    block = (
        f'<!-- constellation-video:start -->'
        f'<section class="constellation-video wrap" id="workshop" aria-labelledby="constellation-video-title">'
        f'<h2 id="constellation-video-title">{escape(data["title"][lang])}</h2>'
        f'<p>{escape(data["summary"][lang])}</p>{warning}{media}'
        f'<p class="constellation-video-label">{escape(data["ai_label"][lang])}</p>'
        f'<p class="constellation-video-label">{escape(data["provenance"][lang])}</p>'
        f'<p class="constellation-video-links">{transcript}</p>'
        f'</section><!-- constellation-video:end -->'
    )
    source = (source_root / route).read_text(encoding="utf-8")
    markers = r"<!-- constellation-video:start -->.*?<!-- constellation-video:end -->"
    dest = (args.output / route) if args.preview else source_root / route
    updated, count = re.subn(markers, lambda _: block, source, flags=re.S)
    if count != 1:
        raise SystemExit(f"{route}: expected one constellation-video block")
    outputs.append((dest, updated))

for dest, html in outputs:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    print(dest.relative_to(ROOT) if dest.is_relative_to(ROOT) else dest)
