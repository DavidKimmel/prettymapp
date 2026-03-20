"""Compose a prettymapp render into a framed print layout with text.

Matches MapGen_GLcollective's default poster layout:
  - Map fills top ~75% with equal side margins
  - Text block at bottom: city name, state/region, coordinates
  - White background framing
"""

from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFont
from geopy.geocoders import Nominatim

# Layout constants — 25% smaller bottom margin than MapGen
MARGIN_LEFT_PCT = 0.049
MARGIN_RIGHT_PCT = 0.049
MAP_BOTTOM_PCT = 0.147  # was 0.196, reduced 25%
MAP_HEIGHT_PCT = 0.804   # taller map to fill reclaimed space
MAP_WIDTH_PCT = 0.902

# Text positions (fraction of total height, from bottom) — right-justified
LINE_1_Y_PCT = 0.115  # City name
LINE_2_Y_PCT = 0.060  # State/region

# Thin space for letter spacing
THIN_SPACE = "\u2009"


def letterspace(text: str) -> str:
    """Add thin spaces between characters for that poster look."""
    return THIN_SPACE.join(text.upper())


def get_coordinates(address: str) -> tuple[float, float]:
    """Geocode an address to lat/lon."""
    geolocator = Nominatim(user_agent="glcollective")
    location = geolocator.geocode(address)
    if location is None:
        raise ValueError(f"Could not geocode '{address}'")
    return location.latitude, location.longitude


def format_coordinates(lat: float, lon: float) -> str:
    """Format coordinates like: 29.9511°N / 90.0715°W"""
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    return f"{abs(lat):.4f}°{ns}  /  {abs(lon):.4f}°{ew}"


def compose_print(
    map_image_path: str,
    city_name: str,
    state_or_region: str,
    address: str,
    size_name: str = "16x20",
    dpi: int = 300,
    bg_color: str = "#FFFFFF",
    text_color: str = "#1A1A1A",
    font_path: Optional[str] = None,
    output_path: Optional[str] = None,
) -> Path:
    """Compose a map image into a framed poster layout.

    Args:
        map_image_path: Path to the rendered map PNG.
        city_name: Display name (e.g. "NEW ORLEANS").
        state_or_region: State or country (e.g. "LOUISIANA").
        address: For geocoding coordinates.
        size_name: Print size key.
        dpi: Output DPI.
        bg_color: Background color for the frame.
        text_color: Color for all text.
        font_path: Path to .ttf font. Falls back to system sans-serif.
        output_path: Where to save. Auto-generated if None.

    Returns:
        Path to the composed print PNG.
    """
    from glcollective.print_sizes import PRINT_SIZES

    ps = PRINT_SIZES[size_name]
    total_w = int(ps["width_in"] * dpi)
    total_h = int(ps["height_in"] * dpi)

    # Calculate map placement
    map_x = int(MARGIN_LEFT_PCT * total_w)
    map_y_top = int((1.0 - MAP_BOTTOM_PCT - MAP_HEIGHT_PCT) * total_h)
    map_w = int(MAP_WIDTH_PCT * total_w)
    map_h = int(MAP_HEIGHT_PCT * total_h)

    # Load and resize map image
    map_img = Image.open(map_image_path).convert("RGB")
    map_img = map_img.resize((map_w, map_h), Image.LANCZOS)

    # Create canvas
    canvas = Image.new("RGB", (total_w, total_h), bg_color)
    canvas.paste(map_img, (map_x, map_y_top))

    # Draw text
    draw = ImageDraw.Draw(canvas)

    # Font sizing relative to print height
    city_font_size = int(total_h * 0.038)
    state_font_size = int(total_h * 0.016)

    # Try to load font
    try:
        if font_path:
            city_font = ImageFont.truetype(font_path, city_font_size)
            state_font = ImageFont.truetype(font_path, state_font_size)
        else:
            for fname in ["CenturyGothic-Bold.ttf", "arial.ttf", "Arial.ttf",
                          "Helvetica.ttf", "calibri.ttf"]:
                try:
                    city_font = ImageFont.truetype(fname, city_font_size)
                    state_font = ImageFont.truetype(fname, state_font_size)
                    break
                except OSError:
                    continue
            else:
                city_font = ImageFont.load_default()
                state_font = ImageFont.load_default()
    except OSError:
        city_font = ImageFont.load_default()
        state_font = ImageFont.load_default()

    # Right edge of map = right-align anchor
    right_edge_x = map_x + map_w

    # Line 1: City name (letter-spaced uppercase, right-justified)
    city_text = letterspace(city_name)
    line_1_y = int((1.0 - LINE_1_Y_PCT) * total_h)
    bbox = draw.textbbox((0, 0), city_text, font=city_font)
    text_w = bbox[2] - bbox[0]
    draw.text((right_edge_x - text_w, line_1_y), city_text, fill=text_color, font=city_font)

    # Line 2: State/region (letter-spaced uppercase, right-justified)
    state_text = letterspace(state_or_region)
    line_2_y = int((1.0 - LINE_2_Y_PCT) * total_h)
    bbox = draw.textbbox((0, 0), state_text, font=state_font)
    text_w = bbox[2] - bbox[0]
    draw.text((right_edge_x - text_w, line_2_y), state_text, fill=text_color, font=state_font)

    # Save
    if output_path is None:
        slug = city_name.lower().replace(" ", "_")
        output_path = f"glcollective/output/{slug}_{size_name}_print.png"

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(out), dpi=(dpi, dpi))
    print(f"Composed print saved: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    return out
