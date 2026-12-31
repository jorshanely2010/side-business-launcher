#!/usr/bin/env python3
"""Build logo files and scaffold the starter website for the Side Business Launcher.

Only the Python standard library is required. PNG previews are exported when a
supported SVG renderer is available (cairosvg, rsvg-convert, inkscape,
ImageMagick or macOS sips). SVG files are always the master logo files.
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape
from xml.sax.saxutils import quoteattr

SKILL_DIR = Path(__file__).resolve().parent.parent
STARTER_DIR = SKILL_DIR / "assets" / "website-starter"

FONT_PRESETS = {
    "editorial": {
        "display": "'Iowan Old Style', 'Palatino Linotype', 'Book Antiqua', Georgia, serif",
        "body": "'Avenir Next', 'Segoe UI', system-ui, -apple-system, sans-serif",
        "name_tracking": 0.0,
        "factor": 1.02,
    },
    "modern": {
        "display": "'Avenir Next', 'Helvetica Neue', Arial, sans-serif",
        "body": "'Avenir Next', 'Segoe UI', system-ui, -apple-system, sans-serif",
        "name_tracking": -1.6,
        "factor": 1.05,
    },
    "friendly": {
        "display": "'Trebuchet MS', 'Avenir Next', 'Segoe UI', sans-serif",
        "body": "'Avenir Next', 'Segoe UI', system-ui, -apple-system, sans-serif",
        "name_tracking": 0.2,
        "factor": 1.0,
    },
    "classic": {
        "display": "Georgia, 'Times New Roman', serif",
        "body": "'Avenir Next', 'Segoe UI', system-ui, -apple-system, sans-serif",
        "name_tracking": 0.8,
        "factor": 0.98,
    },
    "tech": {
        "display": "'SFMono-Regular', Menlo, Consolas, 'Liberation Mono', monospace",
        "body": "'Avenir Next', 'Segoe UI', system-ui, -apple-system, sans-serif",
        "name_tracking": -1.8,
        "factor": 0.94,
    },
}

SHAPES = ["rounded", "circle", "arch", "hex", "square"]
MOTIFS = ["dot", "spark", "leaf", "sun", "bolt", "peak", "ring", "none"]
LOGO_FILES = [
    "logo-primary.svg",
    "logo-stacked.svg",
    "logo-wordmark.svg",
    "logo-mark.svg",
    "favicon.svg",
]


def hex_color(value: str) -> str:
    """Validate a hex color and return it in uppercase #RRGGBB form."""
    raw = value.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{3}", raw):
        raw = "#" + "".join(ch * 2 for ch in raw[1:])
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", raw):
        raise argparse.ArgumentTypeError(
            "Use a 3- or 6-digit hex color, for example #1F4D3F."
        )
    return raw.upper()


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "side-business"


def default_initials(name: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", name)
    if not words:
        return "SB"
    if len(words) == 1:
        return words[0][:2].upper()
    return (words[0][0] + words[1][0]).upper()


def clean_initials(value: str, name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]", "", value or "")[:2].upper()
    return cleaned or default_initials(name)


def _channel(value: float) -> float:
    value = value / 255.0
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def luminance(hex_value: str) -> float:
    r = _channel(int(hex_value[1:3], 16))
    g = _channel(int(hex_value[3:5], 16))
    b = _channel(int(hex_value[5:7], 16))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: str, b: str) -> float:
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def best_on(background: str, light: str, dark: str) -> str:
    return light if contrast_ratio(background, light) >= contrast_ratio(background, dark) else dark


# ---------------------------------------------------------------------------
# Logo drawing
# ---------------------------------------------------------------------------


def estimate_width(text: str, size: float, font_key: str, tracking: float, body: bool = False) -> float:
    """Estimate text width in SVG user units. Deliberately slightly generous."""
    if not text:
        return 0.0
    if not body and font_key == "tech":
        return len(text) * 0.62 * size + max(0, len(text) - 1) * tracking

    total = 0.0
    for ch in text:
        if ch == " ":
            total += 0.30 * size
        elif ch in "ilI1.,'’|!:;":
            total += 0.31 * size
        elif ch in "mwMW@&":
            total += 0.84 * size
        elif ch.isupper():
            total += 0.66 * size
        else:
            total += 0.52 * size

    factor = 0.98 if body else FONT_PRESETS[font_key]["factor"]
    return total * factor + max(0, len(text) - 1) * tracking


def fit_text(
    text: str,
    max_width: float,
    start: float,
    minimum: float,
    font_key: str,
    tracking: float,
    body: bool = False,
) -> tuple[int, bool]:
    size = float(start)
    while size > minimum and estimate_width(text, size, font_key, tracking, body) > max_width:
        size -= 2
    squeeze = estimate_width(text, size, font_key, tracking, body) > max_width
    return int(size), squeeze


def shape_element(shape: str, attrs: str = "") -> str:
    extra = (" " + attrs.strip()) if attrs.strip() else ""
    if shape == "rounded":
        return f'<rect x="20" y="20" width="472" height="472" rx="126"{extra}/>'
    if shape == "circle":
        return f'<circle cx="256" cy="256" r="234"{extra}/>'
    if shape == "square":
        return f'<rect x="20" y="20" width="472" height="472" rx="30"{extra}/>'
    if shape == "hex":
        return f'<polygon points="256,18 464,138 464,374 256,494 48,374 48,138"{extra}/>'
    if shape == "arch":
        return (
            '<path d="M48 472 V232 C48 112 146 24 256 24 '
            f'C366 24 464 112 464 232 V472 Z"{extra}/>'
        )
    raise ValueError(f"Unknown shape: {shape}")


def motif_element(motif: str, accent: str) -> str:
    if motif == "none":
        return ""
    if motif == "dot":
        return f'<circle r="44" fill="{accent}"/>'
    if motif == "ring":
        return f'<circle r="40" fill="none" stroke="{accent}" stroke-width="16"/>'
    if motif == "spark":
        return (
            '<path d="M0 -62 C8 -20 20 -8 62 0 C20 8 8 20 0 62 '
            f'C-8 20 -20 8 -62 0 C-20 -8 -8 -20 0 -62 Z" fill="{accent}"/>'
        )
    if motif == "leaf":
        return (
            '<path d="M-6 48 C-50 22 -52 -34 -4 -56 C42 -34 44 22 6 48 '
            f'C10 28 8 16 0 8 C-2 22 -4 34 -6 48 Z" fill="{accent}"/>'
        )
    if motif == "sun":
        rays = (
            '<g stroke="{0}" stroke-width="9" stroke-linecap="round">'
            '<path d="M0 -50 V-62"/><path d="M0 50 V62"/>'
            '<path d="M-50 0 H-62"/><path d="M50 0 H62"/>'
            '<path d="M-35 -35 L-44 -44"/><path d="M35 -35 L44 -44"/>'
            '<path d="M-35 35 L-44 44"/><path d="M35 35 L44 44"/>'
            "</g>"
        ).format(accent)
        return f'<circle r="25" fill="{accent}"/>' + rays
    if motif == "bolt":
        return f'<polygon points="8,-62 -38,6 -4,6 -14,62 38,-10 6,-10" fill="{accent}"/>'
    if motif == "peak":
        return f'<path d="M-58 42 L-12 -46 L14 -4 L30 -28 L62 42 Z" fill="{accent}"/>'
    raise ValueError(f"Unknown motif: {motif}")


def motif_position(shape: str) -> tuple[int, int]:
    if shape == "arch":
        return 404, 392
    if shape == "circle":
        return 388, 124
    return 398, 114


def mark_content(brand: dict) -> str:
    primary = brand["primary"]
    accent = brand["accent"]
    on_primary = brand["on_primary"]
    display = FONT_PRESETS[brand["font"]]["display"]
    shape = brand["shape"]
    initials = brand["initials"]
    motif = motif_element(brand["motif"], accent)
    mx, my = motif_position(shape)

    base = shape_element(shape, f'fill="{primary}"')
    clip = shape_element(shape)
    outline = shape_element(shape)
    initials_size = 226 if len(initials) == 1 else 202
    motif_group = (
        f'<g transform="translate({mx} {my})">{motif}</g>' if motif else ""
    )

    return (
        f"<defs><clipPath id=\"markClip\">{clip}</clipPath></defs>\n"
        f"  {base}\n"
        f"  <g clip-path=\"url(#markClip)\">{motif_group}</g>\n"
        f"  <g fill=\"none\" stroke=\"{on_primary}\" stroke-opacity=\"0.17\" stroke-width=\"5\">{outline}</g>\n"
        f"  <text x=\"256\" y=\"326\" text-anchor=\"middle\" font-family={quoteattr(display)} "
        f"font-size=\"{initials_size}\" font-weight=\"700\" letter-spacing=\"-6\" "
        f"fill=\"{on_primary}\">{xml_escape(initials)}</text>"
    )


def svg_document(width: int, height: int, body: str, title: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label={quoteattr(title)}>\n'
        f"  <title>{xml_escape(title)}</title>\n"
        f"  {body}\n"
        "</svg>\n"
    )


def mark_svg(brand: dict) -> str:
    body = f"<g>{mark_content(brand)}</g>"
    return svg_document(512, 512, body, f"{brand['name']} logo mark")


def primary_svg(brand: dict) -> str:
    name = brand["name"]
    tagline = brand["tagline"]
    font_key = brand["font"]
    preset = FONT_PRESETS[font_key]
    tracking = preset["name_tracking"]
    ink = brand["ink"]
    x_text = 430
    max_width = 928

    name_size, name_squeeze = fit_text(name, max_width, 100, 56, font_key, tracking)
    name_attr = (
        f' textLength="{max_width}" lengthAdjust="spacingAndGlyphs"' if name_squeeze else ""
    )
    name_y = 218 if tagline else 246
    parts = [
        f'<g transform="translate(70 58) scale({304 / 512:.6f})">{mark_content(brand)}</g>',
        f'<text x="{x_text}" y="{name_y}" font-family={quoteattr(preset["display"])} '
        f'font-size="{name_size}" font-weight="700" letter-spacing="{tracking}" '
        f'fill="{ink}"{name_attr}>{xml_escape(name)}</text>',
    ]
    if tagline:
        tag_size, tag_squeeze = fit_text(tagline, max_width, 32, 22, font_key, 1.4, body=True)
        tag_attr = (
            f' textLength="{max_width}" lengthAdjust="spacingAndGlyphs"' if tag_squeeze else ""
        )
        parts.append(
            f'<text x="{x_text + 2}" y="282" font-family={quoteattr(preset["body"])} '
            f'font-size="{tag_size}" font-weight="500" letter-spacing="1.4" '
            f'fill="{ink}" fill-opacity="0.66"{tag_attr}>{xml_escape(tagline)}</text>'
        )
    body = f"<g>{''.join(parts)}</g>"
    return svg_document(1440, 420, body, f"{name} logo")


def stacked_svg(brand: dict) -> str:
    name = brand["name"]
    tagline = brand["tagline"]
    font_key = brand["font"]
    preset = FONT_PRESETS[font_key]
    tracking = preset["name_tracking"]
    ink = brand["ink"]
    max_width = 700

    name_size, name_squeeze = fit_text(name, max_width, 96, 52, font_key, tracking)
    name_attr = (
        f' textLength="{max_width}" lengthAdjust="spacingAndGlyphs"' if name_squeeze else ""
    )
    name_y = 516 if tagline else 548
    parts = [
        f'<g transform="translate(264 62) scale({272 / 512:.6f})">{mark_content(brand)}</g>',
        f'<text x="400" y="{name_y}" text-anchor="middle" font-family={quoteattr(preset["display"])} '
        f'font-size="{name_size}" font-weight="700" letter-spacing="{tracking}" '
        f'fill="{ink}"{name_attr}>{xml_escape(name)}</text>',
    ]
    if tagline:
        tag_size, tag_squeeze = fit_text(tagline, max_width, 32, 22, font_key, 1.4, body=True)
        tag_attr = (
            f' textLength="{max_width}" lengthAdjust="spacingAndGlyphs"' if tag_squeeze else ""
        )
        parts.append(
            f'<text x="400" y="580" text-anchor="middle" font-family={quoteattr(preset["body"])} '
            f'font-size="{tag_size}" font-weight="500" letter-spacing="1.4" '
            f'fill="{ink}" fill-opacity="0.66"{tag_attr}>{xml_escape(tagline)}</text>'
        )
    body = f"<g>{''.join(parts)}</g>"
    return svg_document(800, 660, body, f"{name} stacked logo")


def wordmark_svg(brand: dict) -> str:
    name = brand["name"]
    font_key = brand["font"]
    preset = FONT_PRESETS[font_key]
    tracking = preset["name_tracking"]
    ink = brand["ink"]
    max_width = 1060

    name_size, name_squeeze = fit_text(name, max_width, 112, 56, font_key, tracking)
    name_attr = (
        f' textLength="{max_width}" lengthAdjust="spacingAndGlyphs"' if name_squeeze else ""
    )
    body = (
        f'<text x="600" y="184" text-anchor="middle" font-family={quoteattr(preset["display"])} '
        f'font-size="{name_size}" font-weight="700" letter-spacing="{tracking}" '
        f'fill="{ink}"{name_attr}>{xml_escape(name)}</text>'
    )
    return svg_document(1200, 280, body, f"{name} wordmark")


def preview_html(brand: dict) -> str:
    name = html.escape(brand["name"])
    tagline = html.escape(brand["tagline"])
    swatches = [
        ("Primary", brand["primary"], brand["on_primary"]),
        ("Accent", brand["accent"], brand["on_accent"]),
        ("Paper", brand["paper"], brand["ink"]),
        ("Ink", brand["ink"], brand["paper"]),
    ]
    swatch_html = "\n".join(
        f'<div class="swatch" style="background:{color};color:{text}">'
        f'<strong>{label}</strong><span>{color}</span></div>'
        for label, color, text in swatches
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name} — Logo preview</title>
  <style>
    :root {{ --paper: {brand['paper']}; --ink: {brand['ink']}; --primary: {brand['primary']}; --line: rgba(20, 24, 22, .14); }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #e9e4da; color: var(--ink); font-family: {FONT_PRESETS[brand['font']]['body']}; line-height: 1.5; }}
    .wrap {{ width: min(100% - 2rem, 1080px); margin: 0 auto; padding: 2rem 0 3rem; }}
    header {{ padding: 1rem 0 1.5rem; }}
    .eyebrow {{ margin: 0 0 .5rem; color: var(--primary); font-size: .74rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }}
    h1 {{ margin: 0 0 .35rem; font-family: {FONT_PRESETS[brand['font']]['display']}; font-size: clamp(2rem, 5vw, 3.4rem); line-height: 1; letter-spacing: -.03em; }}
    header p {{ margin: 0; color: rgba(20, 24, 22, .68); }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }}
    .card {{ border: 1px solid var(--line); border-radius: 18px; background: var(--paper); padding: 1rem; }}
    .card.wide {{ grid-column: 1 / -1; }}
    .card h2 {{ margin: 0 0 .75rem; font-family: {FONT_PRESETS[brand['font']]['display']}; font-size: 1rem; }}
    .stage {{ display: grid; place-items: center; min-height: 150px; padding: 1.25rem; border-radius: 12px; background: var(--paper); border: 1px solid var(--line); }}
    .stage img {{ max-width: 100%; height: auto; display: block; }}
    .primary img {{ width: min(100%, 520px); }}
    .stacked img {{ width: min(100%, 270px); }}
    .mark img {{ width: 112px; }}
    .wordmark img {{ width: min(100%, 440px); }}
    .palette {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: .75rem; margin-top: 1rem; }}
    .swatch {{ display: flex; flex-direction: column; justify-content: space-between; min-height: 108px; padding: 1rem; border-radius: 14px; border: 1px solid rgba(0, 0, 0, .08); }}
    .swatch span {{ font-family: ui-monospace, Menlo, monospace; font-size: .78rem; opacity: .85; }}
    .swatch strong {{ font-size: .82rem; letter-spacing: .08em; text-transform: uppercase; }}
    .note {{ margin: 1.25rem 0 0; color: rgba(20, 24, 22, .65); font-size: .86rem; }}
    @media (max-width: 640px) {{ .grid {{ grid-template-columns: 1fr; }} .palette {{ grid-template-columns: 1fr 1fr; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <p class="eyebrow">Logo preview</p>
      <h1>{name}</h1>
      <p>{tagline}</p>
    </header>
    <div class="grid">
      <article class="card wide primary"><h2>Primary lockup</h2><div class="stage"><img src="logo-primary.svg" alt="{name} primary logo"></div></article>
      <article class="card stacked"><h2>Stacked lockup</h2><div class="stage"><img src="logo-stacked.svg" alt="{name} stacked logo"></div></article>
      <article class="card wordmark"><h2>Wordmark</h2><div class="stage"><img src="logo-wordmark.svg" alt="{name} wordmark"></div></article>
      <article class="card mark"><h2>Mark and favicon</h2><div class="stage"><img src="logo-mark.svg" alt="{name} mark"></div></article>
    </div>
    <div class="palette">
      {swatch_html}
    </div>
    <p class="note">SVG files are the master logos. PNG previews are exported when a renderer is available. Regenerate with <code>build_kit.py --force-logo</code>.</p>
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# PNG export
# ---------------------------------------------------------------------------


def _run_quiet(command: list) -> bool:
    try:
        result = subprocess.run(
            command,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=90,
            check=False,
        )
        return result.returncode == 0
    except Exception:
        return False


def render_png(svg_path: Path, png_path: Path):
    """Try several SVG renderers. Return the renderer name, or None."""
    try:
        import cairosvg  # type: ignore

        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path))
        if png_path.exists() and png_path.stat().st_size > 100:
            return "cairosvg"
    except Exception:
        if png_path.exists():
            try:
                png_path.unlink()
            except OSError:
                pass

    candidates = [
        ("rsvg-convert", ["rsvg-convert", "-o", str(png_path), str(svg_path)]),
        ("inkscape", ["inkscape", str(svg_path), "--export-type=png", f"--export-filename={png_path}"]),
        ("magick", ["magick", str(svg_path), str(png_path)]),
        ("convert", ["convert", "-background", "none", str(svg_path), str(png_path)]),
    ]
    for name, command in candidates:
        if not shutil.which(name):
            continue
        if _run_quiet(command) and png_path.exists() and png_path.stat().st_size > 100:
            return name
        if png_path.exists():
            try:
                png_path.unlink()
            except OSError:
                pass

    if sys.platform == "darwin" and shutil.which("sips"):
        if _run_quiet(["sips", "-s", "format", "png", str(svg_path), "--out", str(png_path)]):
            if png_path.exists() and png_path.stat().st_size > 100:
                return "sips"
    return None


def export_png_previews(logo_dir: Path):
    exported = []
    renderer = None
    for name in LOGO_FILES:
        svg_path = logo_dir / name
        if not svg_path.exists():
            continue
        png_path = svg_path.with_suffix(".png")
        used = render_png(svg_path, png_path)
        if used:
            exported.append(png_path.name)
            renderer = used
    return exported, renderer


# ---------------------------------------------------------------------------
# Kit scaffolding
# ---------------------------------------------------------------------------


def write_logos(brand: dict, logo_dir: Path):
    logo_dir.mkdir(parents=True, exist_ok=True)
    mark = mark_svg(brand)
    outputs = {
        "logo-primary.svg": primary_svg(brand),
        "logo-stacked.svg": stacked_svg(brand),
        "logo-wordmark.svg": wordmark_svg(brand),
        "logo-mark.svg": mark,
        "favicon.svg": mark,
    }
    for filename, content in outputs.items():
        (logo_dir / filename).write_text(content, encoding="utf-8")
    (logo_dir / "logo-preview.html").write_text(preview_html(brand), encoding="utf-8")
    exported, renderer = export_png_previews(logo_dir)
    return exported, renderer


def html_replacements(brand: dict, email: str) -> dict:
    return {
        "{{BUSINESS_NAME}}": html.escape(brand["name"], quote=True),
        "{{TAGLINE}}": html.escape(brand["tagline"], quote=True),
        "{{EMAIL}}": html.escape(email, quote=True),
        "{{PRIMARY}}": brand["primary"],
    }


def css_replacements(brand: dict) -> dict:
    preset = FONT_PRESETS[brand["font"]]
    return {
        "{{PRIMARY}}": brand["primary"],
        "{{ON_PRIMARY}}": brand["on_primary"],
        "{{ACCENT}}": brand["accent"],
        "{{ON_ACCENT}}": brand["on_accent"],
        "{{PAPER}}": brand["paper"],
        "{{INK}}": brand["ink"],
        "{{FONT_DISPLAY}}": preset["display"],
        "{{FONT_BODY}}": preset["body"],
    }


def scaffold_website(brand: dict, email: str, website_dir: Path, force: bool) -> str:
    website_dir.mkdir(parents=True, exist_ok=True)
    index_path = website_dir / "index.html"
    if index_path.exists() and not force:
        return "kept"

    for filename in ("index.html", "styles.css", "script.js"):
        source = STARTER_DIR / filename
        if not source.exists():
            raise FileNotFoundError(f"Starter file is missing: {source}")
        text = source.read_text(encoding="utf-8")
        if filename.endswith(".html"):
            for key, value in html_replacements(brand, email).items():
                text = text.replace(key, value)
        elif filename.endswith(".css"):
            for key, value in css_replacements(brand).items():
                text = text.replace(key, value)
        (website_dir / filename).write_text(text, encoding="utf-8")
    return "scaffolded"


def copy_website_assets(logo_dir: Path, website_dir: Path):
    assets_dir = website_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    for filename in ("logo-mark.svg", "logo-primary.svg", "favicon.svg"):
        source = logo_dir / filename
        if not source.exists():
            raise FileNotFoundError(f"Logo asset is missing: {source}")
        shutil.copy2(source, assets_dir / filename)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Build logo files and scaffold the starter website for a side business kit."
        )
    )
    parser.add_argument("--out", required=True, help="Kit output folder, for example side-business-kit/harbor-hound")
    parser.add_argument("--name", required=True, help="Business name exactly as it should appear in the logo")
    parser.add_argument("--tagline", default="", help="Short tagline for the logo lockups and site")
    parser.add_argument("--slug", default="", help="Short lowercase slug for the business (derived from name if omitted)")
    parser.add_argument("--email", default="hello@example.com", help="Contact email used on the website")
    parser.add_argument("--initials", default="", help="1-2 letters for the logo mark (derived from name if omitted)")
    parser.add_argument("--motif", choices=MOTIFS, default="spark", help="Small accent motif in the mark")
    parser.add_argument("--shape", choices=SHAPES, default="rounded", help="Mark shape")
    parser.add_argument("--font", choices=list(FONT_PRESETS), default="editorial", help="Font preset for logo and site")
    parser.add_argument("--primary", type=hex_color, default="#1F4D3F", help="Primary brand color")
    parser.add_argument("--accent", type=hex_color, default="#D9773F", help="Accent brand color")
    parser.add_argument("--paper", type=hex_color, default="#FAF6EE", help="Light background color")
    parser.add_argument("--ink", type=hex_color, default="#17211D", help="Dark text color")
    parser.add_argument("--force-logo", action="store_true", help="Overwrite existing logo files")
    parser.add_argument(
        "--force-website",
        action="store_true",
        help="Overwrite an existing website with the starter (this replaces edited copy)",
    )
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    name = args.name.strip()
    if not name:
        parser.error("--name cannot be empty.")
    tagline = args.tagline.strip()
    email = args.email.strip() or "hello@example.com"
    slug = slugify(args.slug or name)
    initials = clean_initials(args.initials, name)

    on_primary = best_on(args.primary, args.paper, args.ink)
    on_accent = best_on(args.accent, args.paper, args.ink)
    brand = {
        "name": name,
        "tagline": tagline,
        "initials": initials,
        "motif": args.motif,
        "shape": args.shape,
        "font": args.font,
        "primary": args.primary,
        "accent": args.accent,
        "paper": args.paper,
        "ink": args.ink,
        "on_primary": on_primary,
        "on_accent": on_accent,
    }

    out_dir = Path(args.out).expanduser()
    if not out_dir.is_absolute():
        out_dir = Path.cwd() / out_dir
    out_dir = out_dir.resolve()
    logo_dir = out_dir / "logo"
    website_dir = out_dir / "website"

    out_dir.mkdir(parents=True, exist_ok=True)
    logo_dir.mkdir(parents=True, exist_ok=True)

    warnings = []
    ink_paper = contrast_ratio(args.ink, args.paper)
    if ink_paper < 4.5:
        warnings.append(
            f"Low contrast between ink and paper ({ink_paper:.1f}:1). Darken ink or lighten paper."
        )
    primary_text = contrast_ratio(args.primary, on_primary)
    if primary_text < 4.5:
        warnings.append(
            f"Low contrast for text on the primary color ({primary_text:.1f}:1). Pick a darker or lighter primary."
        )
    accent_text = contrast_ratio(args.accent, on_accent)
    if accent_text < 3.0:
        warnings.append(
            f"Low contrast for text on the accent color ({accent_text:.1f}:1). Accent is used for small labels."
        )
    if email == "hello@example.com":
        warnings.append(
            "Contact email is the placeholder hello@example.com. Replace it on the website before launch."
        )

    existing_logos = all((logo_dir / filename).exists() for filename in LOGO_FILES)
    if existing_logos and not args.force_logo:
        logo_status = "kept (use --force-logo to regenerate)"
        exported, renderer = [], None
    else:
        exported, renderer = write_logos(brand, logo_dir)
        logo_status = "built"

    website_status = scaffold_website(brand, email, website_dir, args.force_website)
    copy_website_assets(logo_dir, website_dir)

    print(f"Kit folder: {out_dir}")
    print(f"Business:   {name}  (slug: {slug})")
    print(f"Logo:       {logo_status}")
    if exported:
        print(f"PNG files:  {len(exported)} exported with {renderer}")
    elif logo_status == "built":
        print("PNG files:  no SVG-to-PNG renderer found; SVG files are the master exports")
    print(f"Website:    {website_status}")
    if website_status == "kept":
        print("            edited website files were left untouched; logo assets were synced")
    for warning in warnings:
        print(f"Warning:    {warning}")
    print("Next:       fill the kit markdown files, write the site copy, then run check_kit.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
