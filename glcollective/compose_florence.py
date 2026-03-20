"""Compose a Florence-style map into a poster with color swatch bar and typography.

Layout (top to bottom):
- Small top margin
- Coordinates (top-left, small)
- City name (top-right, large lowercase serif)
- Color swatch bar (horizontal strip showing palette)
- Country/state (right-aligned, below swatch)
- Map (fills remaining space)
- Small bottom margin
"""

from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

from glcollective.florence_style import PALETTES


def compose_florence_poster(
    map_image_path: str,
    city_name: str,
    state_or_region: str,
    lat: float,
    lon: float,
    palette_name: str = "florence",
    size_name: str = "16x20",
    dpi: int = 200,
    bg_color: str = "#F0EBE1",
    text_color: str = "#2C3E50",
    font_path: Optional[str] = None,
    output_path: Optional[str] = None,
) -> Path:
    """Compose a Florence-style poster.

    Args:
        map_image_path: Path to the rendered map PNG.
        city_name: City name in lowercase (e.g. "florence").
        state_or_region: Country or state (e.g. "italy").
        lat: Latitude for coordinates display.
        lon: Longitude for coordinates display.
        palette_name: Key from PALETTES for the swatch bar.
        size_name: Print size key.
        dpi: Output DPI.
        bg_color: Poster background color.
        text_color: Color for all text.
        font_path: Path to .ttf font. Falls back to Georgia.
        output_path: Where to save. Auto-generated if None.

    Returns:
        Path to the composed poster PNG.
    """
    from glcollective.print_sizes import PRINT_SIZES

    ps = PRINT_SIZES[size_name]
    total_w = int(ps["width_in"] * dpi)
    total_h = int(ps["height_in"] * dpi)

    palette = PALETTES.get(palette_name, PALETTES["florence"])

    # ─── Layout proportions ──────────────────────────────────────────────
    # Map on top, text/swatch in bottom margin. Top and side margins match.
    margin_x = int(total_w * 0.05)
    top_margin = margin_x  # match side margins
    bottom_block_height = int(total_h * 0.17)

    # Text sizing
    city_font_size = int(total_h * 0.075)
    region_font_size = int(total_h * 0.018)
    coord_font_size = int(total_h * 0.012)

    # Swatch bar
    swatch_height = int(total_h * 0.012)

    # Map fills top area
    map_x = margin_x
    map_y = top_margin
    map_w = total_w - (2 * margin_x)
    map_h = total_h - top_margin - bottom_block_height

    # ─── Load fonts ──────────────────────────────────────────────────────
    city_font = _load_font(font_path, city_font_size, prefer_serif=True)
    region_font = _load_font(font_path, region_font_size, prefer_serif=False)
    coord_font = _load_font(font_path, coord_font_size, prefer_serif=False)

    # ─── Create canvas ───────────────────────────────────────────────────
    canvas = Image.new("RGB", (total_w, total_h), bg_color)
    draw = ImageDraw.Draw(canvas)

    # ─── Bottom text block ──────────────────────────────────────────────
    right_edge = total_w - margin_x
    text_block_top = map_y + map_h + int(total_h * 0.015)

    # Color swatch bar (full width, above title)
    swatch_y = text_block_top
    swatch_total_w = total_w - (2 * margin_x)
    swatch_gap = int(total_w * 0.003)

    # Vary widths — some blocks wider than others for organic feel
    import random as _rng
    _rng.seed(len(city_name))  # deterministic per city
    raw_widths = [_rng.uniform(0.6, 1.8) for _ in palette]
    total_raw = sum(raw_widths)
    usable_w = swatch_total_w - (swatch_gap * (len(palette) - 1))
    widths = [int((w / total_raw) * usable_w) for w in raw_widths]

    x_cursor = margin_x
    for i, color in enumerate(palette):
        x0 = x_cursor
        x1 = x_cursor + widths[i]
        draw.rectangle([x0, swatch_y, x1, swatch_y + swatch_height], fill=color)
        x_cursor = x1 + swatch_gap

    # City name (large lowercase, right-aligned, below swatch)
    city_text = city_name.lower()
    city_y = swatch_y + swatch_height + int(total_h * 0.012)
    bbox = draw.textbbox((0, 0), city_text, font=city_font)
    city_text_w = bbox[2] - bbox[0]
    draw.text((right_edge - city_text_w, city_y), city_text, fill=text_color, font=city_font)

    # State/country (smaller, right-aligned, below city name)
    if state_or_region:
        state_text = state_or_region.lower()
        state_y = city_y + city_font_size + int(total_h * 0.012)
        bbox = draw.textbbox((0, 0), state_text, font=region_font)
        state_text_w = bbox[2] - bbox[0]
        draw.text((right_edge - state_text_w, state_y), state_text, fill=text_color, font=region_font)

    # ─── Map image ───────────────────────────────────────────────────────
    map_img = Image.open(map_image_path).convert("RGB")
    map_img = map_img.resize((map_w, map_h), Image.LANCZOS)
    canvas.paste(map_img, (map_x, map_y))

    # ─── Save ────────────────────────────────────────────────────────────
    if output_path is None:
        slug = city_name.lower().replace(" ", "_")
        output_path = f"glcollective/output/florence/{slug}_{palette_name}_poster.png"

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(out), dpi=(dpi, dpi))
    print(f"  Poster saved: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    return out


def _load_font(
    font_path: Optional[str], size: int, prefer_serif: bool = True
) -> ImageFont.FreeTypeFont:
    """Try to load a font, falling back through options."""
    if font_path:
        try:
            return ImageFont.truetype(font_path, size)
        except OSError:
            pass

    # Try serif fonts first for city name
    if prefer_serif:
        candidates = [
            "georgia.ttf", "georgiab.ttf", "CENTURY.TTF",
            "times.ttf", "timesbd.ttf", "cambriab.ttf",
        ]
    else:
        candidates = [
            "calibri.ttf", "arial.ttf", "CenturyGothic.ttf",
            "segoeui.ttf", "verdana.ttf",
        ]

    for fname in candidates:
        try:
            return ImageFont.truetype(fname, size)
        except OSError:
            continue

    return ImageFont.load_default()
