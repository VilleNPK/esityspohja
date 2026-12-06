#!/usr/bin/env python3
"""Build self-contained HTML presentations from decks/<name>/deck.json.

Usage:
  python3 tools/build.py            # build every deck in decks/
  python3 tools/build.py decks/foo  # build one deck

Standard library only. Output goes to dist/<name>.html plus dist/index.html.
Exits with code 1 if any deck fails validation.
"""
import base64, html, json, mimetypes, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "template" / "engine.html"
STRINGS = ROOT / "template" / "strings"
DIST = ROOT / "dist"

DEFAULT_COLORS = {
    "bg": "#101418", "surface": "#1a2027", "line": "#3a4552", "text": "#f1f4f7",
    "muted": "#aab6c2", "accent": "#f2b441", "accentInk": "#1a1300", "accent2": "#7cc4ff",
}
DEFAULT_FONT = 'system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif'
# (foreground, background, minimum ratio): WCAG AA for normal text is 4.5:1.
CONTRAST_PAIRS = [
    ("text", "bg", 4.5), ("text", "surface", 4.5), ("muted", "bg", 4.5), ("muted", "surface", 4.5),
    ("accent", "bg", 4.5), ("accent", "surface", 4.5), ("accent2", "bg", 4.5), ("accent2", "surface", 4.5),
    ("accentInk", "accent", 4.5),
]
# Required fields per layout. Optional fields are documented in docs/layouts.md.
LAYOUTS = {
    "cover": ["kicker"], "statement": [], "cards": ["cards"], "compare": [], "flow": ["steps"],
    "logos": ["items"], "gallery": ["tabs"], "steps": ["steps"], "image": ["image"],
}
MAX_ASSET_BYTES = 600_000


def luminance(hex_color):
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def walk_strings(node, path=""):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_strings(v, f"{path}[{i}]")
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from walk_strings(v, f"{path}.{k}" if path else k)


def asset_names(deck):
    names = set()
    if deck.get("brand", {}).get("logo"):
        names.add(deck["brand"]["logo"])
    for s in deck.get("slides", []):
        if s.get("image"):
            names.add(s["image"])
        for item in s.get("items", []):
            names.add(item.get("asset"))
        for tab in s.get("tabs", []):
            for item in tab.get("items", []):
                names.add(item.get("asset"))
    return {n for n in names if n}


def validate(deck, deck_dir):
    errors, warnings = [], []
    for key in ("title", "lang", "brand", "chapters", "slides"):
        if key not in deck:
            errors.append(f"deck.json: missing top-level key '{key}'")
    if errors:
        return errors, warnings
    if not (STRINGS / f"{deck['lang']}.json").exists():
        errors.append(f"lang '{deck['lang']}': no template/strings/{deck['lang']}.json")
    colors = {**DEFAULT_COLORS, **deck["brand"].get("colors", {})}
    for fg, bg, minimum in CONTRAST_PAIRS:
        try:
            ratio = contrast(colors[fg], colors[bg])
        except ValueError:
            errors.append(f"brand.colors: '{fg}' or '{bg}' is not a hex colour")
            continue
        if ratio < minimum:
            errors.append(f"contrast {fg} on {bg} is {ratio:.2f}:1, needs {minimum}:1 (WCAG AA)")
    if not deck["slides"]:
        errors.append("slides: deck has no slides")
    for i, s in enumerate(deck["slides"], 1):
        where = f"slide {i}"
        layout = s.get("layout")
        if layout not in LAYOUTS:
            errors.append(f"{where}: unknown layout '{layout}', use one of {sorted(LAYOUTS)}")
            continue
        for key in ["title", "chapter"] + LAYOUTS[layout]:
            if key not in s:
                errors.append(f"{where} ({layout}): missing '{key}'")
        ch = s.get("chapter")
        if not isinstance(ch, int) or not 0 <= ch < len(deck["chapters"]):
            errors.append(f"{where}: chapter must be an index into 'chapters'")
        if not s.get("notes"):
            warnings.append(f"{where}: no presenter notes")
        if i == 1 and layout != "cover":
            warnings.append("slide 1: the first slide is normally a 'cover'")
        for card in s.get("cards", []):
            for row in card.get("details", []):
                if not (isinstance(row, list) and len(row) == 2):
                    errors.append(f"{where}: card details must be [label, description] pairs")
    for path, text in walk_strings(deck):
        if chr(0x2014) in text:
            errors.append(f"{path}: contains an em dash, use a comma or a full stop instead")
    for name in sorted(asset_names(deck)):
        f = deck_dir / "assets" / name
        if not f.is_file():
            errors.append(f"asset '{name}' not found in {deck_dir.name}/assets/")
        elif f.stat().st_size > MAX_ASSET_BYTES:
            warnings.append(f"asset '{name}' is {f.stat().st_size // 1000} kB, consider shrinking it")
    return errors, warnings


def data_uri(path):
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build(deck_dir):
    deck = json.loads((deck_dir / "deck.json").read_text(encoding="utf-8"))
    errors, warnings = validate(deck, deck_dir)
    for w in warnings:
        print(f"  warning: {w}")
    if errors:
        for e in errors:
            print(f"  ERROR: {e}")
        return None
    colors = {**DEFAULT_COLORS, **deck["brand"].get("colors", {})}
    css_names = {"bg": "--bg", "surface": "--surface", "line": "--line", "text": "--text", "muted": "--muted",
                 "accent": "--accent", "accentInk": "--accent-ink", "accent2": "--accent2"}
    theme = "".join(f"{css_names[k]}:{v};" for k, v in colors.items() if k in css_names)
    theme += f"--font:{deck['brand'].get('font', DEFAULT_FONT)};"
    deck["assets"] = {n: data_uri(deck_dir / "assets" / n) for n in asset_names(deck)}
    strings = json.loads((STRINGS / f"{deck['lang']}.json").read_text(encoding="utf-8"))
    embed = lambda obj: json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    out = TEMPLATE.read_text(encoding="utf-8")
    for token, value in (("__LANG__", html.escape(deck["lang"])), ("__TITLE__", html.escape(deck["title"])),
                         ("__THEME_COLOR__", colors["bg"]), ("__THEME_VARS__", theme),
                         ("__STRINGS__", embed(strings)), ("__DECK__", embed(deck))):
        out = out.replace(token, value, 1)
    DIST.mkdir(exist_ok=True)
    target = DIST / f"{deck_dir.name}.html"
    target.write_text(out, encoding="utf-8")
    print(f"  built {target.relative_to(ROOT)} ({len(out) // 1000} kB, {len(deck['slides'])} slides)")
    return deck["title"]


def main():
    dirs = [pathlib.Path(a).resolve() for a in sys.argv[1:]] or sorted(p.parent for p in (ROOT / "decks").glob("*/deck.json"))
    built, failed = [], []
    for d in dirs:
        print(f"{d.name}:")
        title = build(d)
        (built if title else failed).append((d.name, title))
    if not sys.argv[1:] and built:
        links = "".join(f'<li><a href="{html.escape(n)}.html">{html.escape(t)}</a></li>' for n, t in built)
        (DIST / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            "<title>Presentations</title><style>body{font-family:system-ui,sans-serif;background:#101418;color:#f1f4f7;"
            "max-width:40rem;margin:3rem auto;padding:0 1rem;font-size:1.15rem}a{color:#7cc4ff}li{margin:.6rem 0}</style>"
            f"<h1>Presentations</h1><ul>{links}</ul>", encoding="utf-8")
    if failed:
        print(f"FAILED: {', '.join(n for n, _ in failed)}")
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
