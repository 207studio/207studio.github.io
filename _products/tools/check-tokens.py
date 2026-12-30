#!/usr/bin/env python3
"""Check assets/site-tokens.css (the website's design values).

  python3 _products/tools/check-tokens.py            # run from the repo root

1. Night is the default look, so its roles live in :root. The daylight block overrides every one of them exactly once.
2. Every pair of colours a page puts words on is measured in both looks (WCAG relative luminance contrast) and must pass.
3. Words on the translucent header and on glass cards are measured over the brightest and darkest scene behind them.
4. No page stylesheet writes its own colour: every #hex / rgb() / hsl() outside site-tokens.css is listed (see --colours).

Exit code 1 on any failure. No dependencies beyond the standard library.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOKENS = ROOT / "assets" / "site-tokens.css"


def strip_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def blocks(css: str):
    """Yield (selector, body) for each top-level rule and, for @media, the inner rules prefixed with the @media condition."""
    css = strip_comments(css)
    i = 0
    out = []
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            break
        sel = css[i:j].strip()
        depth, k = 1, j + 1
        in_str = None
        while k < len(css) and depth:
            c = css[k]
            if in_str:
                if c == in_str:
                    in_str = None
            elif c in "\"'":
                in_str = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            k += 1
        body = css[j + 1 : k - 1]
        if sel.startswith("@media"):
            for isel, ibody in blocks(body):
                out.append((sel + " :: " + isel, ibody))
        elif not sel.startswith("@font-face"):
            out.append((sel, body))
        i = k
    return out


def declarations(body: str) -> dict:
    decl = {}
    depth = 0
    cur = ""
    in_str = None
    parts = []
    for c in body:
        if in_str:
            cur += c
            if c == in_str:
                in_str = None
            continue
        if c in "\"'":
            in_str = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        if c == ";" and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += c
    if cur.strip():
        parts.append(cur)
    for p in parts:
        if ":" in p:
            k, v = p.split(":", 1)
            k = k.strip()
            if k.startswith("--"):
                decl[k] = " ".join(v.split())
    return decl


def split_args(s: str):
    args, depth, cur = [], 0, ""
    for c in s:
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        if c == "," and depth == 0:
            args.append(cur.strip())
            cur = ""
        else:
            cur += c
    args.append(cur.strip())
    return args


def parse_color(expr: str):
    """Return (r, g, b, a) with r,g,b in 0..255 and a in 0..1."""
    e = expr.strip()
    if e == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", e)
    if m:
        h = m.group(1)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
    m = re.fullmatch(r"rgba?\((.*)\)", e)
    if m:
        inner = m.group(1).replace("/", " ").replace(",", " ").split()
        r, g, b = (float(x) for x in inner[:3])
        a = float(inner[3]) if len(inner) > 3 else 1.0
        return (r, g, b, a)
    m = re.fullmatch(r"color-mix\(in srgb,(.*)\)", e)
    if m:
        a1, a2 = split_args(m.group(1))[0:2]

        def part(x):
            mm = re.fullmatch(r"(.*?)(?:\s+([\d.]+)%)?", x.strip())
            return mm.group(1).strip(), (float(mm.group(2)) if mm.group(2) else None)

        c1, p1 = part(a1)
        c2, p2 = part(a2)
        if p1 is None and p2 is None:
            p1 = p2 = 50.0
        elif p1 is None:
            p1 = 100.0 - p2
        elif p2 is None:
            p2 = 100.0 - p1
        total = p1 + p2
        w1, w2 = p1 / total, p2 / total
        r1 = parse_color(c1)
        r2 = parse_color(c2)
        alpha = r1[3] * w1 + r2[3] * w2
        if alpha == 0:
            return (0.0, 0.0, 0.0, 0.0)
        ch = [(r1[i] * r1[3] * w1 + r2[i] * r2[3] * w2) / alpha for i in range(3)]
        return (ch[0], ch[1], ch[2], alpha * (total / 100.0 if total < 100 else 1.0))
    raise ValueError("cannot parse colour: " + expr)


def expand(env: dict, value: str, depth=0) -> str:
    if depth > 30:
        raise ValueError("var cycle: " + value)

    def sub(m):
        name = m.group(1)
        if name not in env:
            raise KeyError(name)
        return expand(env, env[name], depth + 1)

    return re.sub(r"var\((--[\w-]+)\)", sub, value)


def over(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def lum(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def ratio(c1, c2):
    l1, l2 = lum(c1), lum(c2)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


PAIRS = [
    ("--ink", "--bg", 7.0), ("--ink", "--side", 7.0), ("--ink", "--card", 7.0), ("--ink", "--bot-bubble", 7.0), ("--ink", "--card-quiet", 7.0),
    ("--ink", "--raised", 7.0), ("--ink", "--sheet", 7.0), ("--ink", "--code", 7.0), ("--ink", "--selected", 4.5),
    ("--muted", "--bg", 4.5), ("--muted", "--side", 4.5), ("--muted", "--card", 4.5), ("--muted", "--bot-bubble", 4.5), ("--muted", "--card-quiet", 4.5),
    ("--muted", "--raised", 4.5), ("--muted", "--sheet", 4.5), ("--muted", "--code", 4.5),
    ("--hint", "--bg", 4.5), ("--hint", "--side", 4.5), ("--hint", "--bot-bubble", 4.5),
    ("--accent-ink", "--bg", 4.5), ("--accent-ink", "--side", 4.5), ("--accent-ink", "--card", 4.5), ("--accent-ink", "--bot-bubble", 4.5),
    ("--accent-ink", "--card-quiet", 4.5), ("--accent-ink", "--raised", 4.5), ("--accent-ink", "--sheet", 4.5),
    ("--on-accent", "--accent", 7.0),
    ("--danger", "--bg", 4.5), ("--danger", "--side", 4.5), ("--danger", "--bot-bubble", 4.5),
    ("--ok", "--bg", 4.5), ("--ok", "--side", 4.5), ("--ok", "--bot-bubble", 4.5), ("--ok", "--sheet", 4.5),
    ("--on-danger", "--danger", 4.5),
    ("--on-band", "--band", 7.0), ("--band-soft", "--band", 4.5),
]
SHAPES = [("--ink", "--bg", 3.0), ("--accent-ink", "--bg", 3.0), ("--accent-ink", "--side", 3.0), ("--star", "--bg", 3.0), ("--star", "--side", 3.0), ("--working", "--bg", 3.0)]
BACKDROPS = [(255, 255, 255, 1.0), (0, 0, 0, 1.0), "--ivory", "--abyss", "--paper", "--obsidian", "--scene-high", "--scene-low"]


def glass_pairs(env, look, failures):
    worst = 99.0
    glass = parse_color(expand(env, env["--head-glass"]))
    ink = parse_color(expand(env, env["--ink"]))
    selected = parse_color(expand(env, env["--selected"]))
    for bd in BACKDROPS:
        back = bd if isinstance(bd, tuple) else parse_color(expand(env, env[bd]))
        under = over(glass, back)
        for label, ground in (("glass", under), ("glass + selected", over(selected, under))):
            c = ratio(over(ink, ground), ground)
            worst = min(worst, c)
            if c < 4.5:
                failures.append(f"{look}: words on {label} over backdrop {bd if isinstance(bd, str) else bd[:3]} are {c:.2f} : 1, need 4.5")
    print(f"{look}: header glass, words over {len(BACKDROPS)} backdrops (x2 with the selected tint): tightest {worst:.2f} : 1 (needs 4.5)")


def float_pairs(env, look, failures):
    worst = 99.0
    glass = parse_color(expand(env, env["--float-glass"]))
    dim = re.search(r"brightness\(([\d.]+)\)", env["--float-blur"])
    dim = float(dim.group(1)) if dim else 1.0
    for bd in BACKDROPS:
        back = bd if isinstance(bd, tuple) else parse_color(expand(env, env[bd]))
        ground = over(glass, (*(min(255, part * dim) for part in back[:3]), 1.0))
        for words in ("--ink", "--muted"):
            c = ratio(over(parse_color(expand(env, env[words])), ground), ground)
            worst = min(worst, c)
            if c < 4.5:
                failures.append(f"{look}: {words} on floating glass over backdrop {bd if isinstance(bd, str) else bd[:3]} is {c:.2f} : 1, needs 4.5")
    print(f"{look}: floating glass over {len(BACKDROPS)} backdrops: tightest {worst:.2f} : 1 (needs 4.5)")


def card_pairs(env, look, failures):
    worst = 99.0
    card = parse_color(expand(env, env["--card"]))
    for scene in ("--scene-high", "--scene-low"):
        ground = over(card, parse_color(expand(env, env[scene])))
        for words in ("--ink", "--muted", "--accent-ink"):
            c = ratio(over(parse_color(expand(env, env[words])), ground), ground)
            worst = min(worst, c)
            if c < 4.5:
                failures.append(f"{look}: {words} on a glass card over {scene} is {c:.2f} : 1, needs 4.5")
    print(f"{look}: glass cards over the brightest and darkest scene: tightest {worst:.2f} : 1 (needs 4.5)")


def main() -> int:
    css = TOKENS.read_text(encoding="utf-8")
    rules = blocks(css)
    failures = []

    base = {}
    for selector, body in rules:
        if selector == ":root":
            base.update(declarations(body))
    night = [declarations(body) for selector, body in rules if selector == ":root" and "--bg:" in body]
    paper = [declarations(body) for selector, body in rules if selector == ':root[data-look="paper"]']
    if len(night) != 1 or len(paper) != 1:
        failures.append('the night roles must exist once in :root and the daylight roles once in :root[data-look="paper"]')
        paper = paper or [{}]
    elif set(night[0]) != set(paper[0]):
        failures.append("the two looks name different roles: " + ", ".join(sorted(set(night[0]) ^ set(paper[0]))))
    else:
        print(f"ok: both looks define the same {len(night[0])} roles")
    looks = {"night": dict(base), "paper": {**base, **paper[0]}}

    for look, env in looks.items():
        results = []
        for fg_name, bg_name, need in PAIRS:
            fg = parse_color(expand(env, env[fg_name]))
            bg_raw = parse_color(expand(env, env[bg_name]))
            page = parse_color(expand(env, env["--bg"]))
            bg = over(bg_raw, over(page, (255, 255, 255, 1)))
            c = ratio(over(fg, bg), bg)
            results.append((fg_name, bg_name, c, need))
            if c < need:
                failures.append(f"{look}: {fg_name} on {bg_name} is {c:.2f} : 1, needs {need}")
        for fg_name, bg_name, need in SHAPES:
            fg = parse_color(expand(env, env[fg_name]))
            bg = over(parse_color(expand(env, env[bg_name])), (255, 255, 255, 1))
            c = ratio(over(fg, bg), bg)
            if c < need:
                failures.append(f"{look}: {fg_name} against {bg_name} is {c:.2f} : 1, needs {need}")
        glass_pairs(env, look, failures)
        float_pairs(env, look, failures)
        card_pairs(env, look, failures)
        worst = min(results, key=lambda r: r[2] / r[3])
        print(f"{look}: {len(results)} text pairs measured; tightest {worst[0]} on {worst[1]} = {worst[2]:.2f} : 1 (needs {worst[3]})")

    if "--colours" in sys.argv:
        named = re.compile(r"(?<![\w-])(white|black|red|green|blue|yellow|orange|purple|gray|grey|silver|navy|gold|cream|tan|pink|brown|teal|cyan|magenta|lime|maroon|olive|aqua|fuchsia)(?![\w-])")
        count = 0
        for p in sorted((ROOT / "assets").glob("site*.css")):
            if p.name == "site-tokens.css":
                continue
            text = strip_comments(p.read_text(encoding="utf-8"))
            for n, line in enumerate(text.splitlines(), 1):
                hits = []
                for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(", line):
                    if "var(--" not in line[max(0, m.start() - 6): m.start()]:
                        hits.append(m.group(0))
                for m in re.finditer(r"color-mix\(", line):
                    depth, k = 1, m.end()
                    while k < len(line) and depth:
                        depth += {"(": 1, ")": -1}.get(line[k], 0)
                        k += 1
                    inner = re.sub(r"var\(--[\w-]+\)", "", line[m.end(): k - 1])
                    inner = re.sub(r"in srgb|transparent|[\d.]+%|,", "", inner).strip()
                    if inner:
                        hits.append("color-mix(" + inner + ")")
                decl = line.split("{", 1)[-1]
                for m in named.finditer(re.sub(r"var\(--[\w-]+\)|url\([^)]*\)|\"[^\"]*\"", "", decl)):
                    if re.search(r"(color|background|border|outline|box-shadow|fill|stroke)[\w-]*\s*:[^;]*" + m.group(1), decl):
                        hits.append(m.group(1))
                if hits:
                    count += 1
                    print(f"colour outside tokens: {p.name}:{n}: {sorted(set(hits))}: {line.strip()[:80]}")
        if count:
            failures.append(f"{count} colour(s) written outside site-tokens.css")

    for f in failures:
        print("FAIL:", f)
    print("PASS" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
