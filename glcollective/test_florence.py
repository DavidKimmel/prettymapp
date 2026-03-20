"""Test Florence-style renderer across multiple cities."""

import sys
from glcollective.florence_style import render_florence

DPI = 200

CITIES = [
    {"address": "National Mall, Washington DC", "slug": "dc", "radius": 5000},
    {"address": "Midtown Manhattan, New York", "slug": "nyc", "radius": 5000},
    {"address": "French Quarter, New Orleans", "slug": "nola", "radius": 5000},
    {"address": "Inner Harbor, Baltimore", "slug": "balt", "radius": 5000},
    {"address": "Notre-Dame, Paris", "slug": "paris", "radius": 6000},
    {"address": "Point State Park, Pittsburgh", "slug": "pgh", "radius": 4000},
]

PALETTES = ["florence", "warm_earth"]

if __name__ == "__main__":
    args = sys.argv[1:]

    # Filter palettes if specified
    pal_filter = [a for a in args if a in ("florence", "warm_earth", "cool", "pastel")]
    city_filter = [a for a in args if a not in pal_filter]

    palettes = pal_filter if pal_filter else PALETTES
    cities = [c for c in CITIES if c["slug"] in city_filter] if city_filter else CITIES

    for city in cities:
        for pal in palettes:
            print(f"\n{'='*60}")
            print(f"[Florence] {pal} — {city['address']}")
            print(f"{'='*60}")
            render_florence(
                address=city["address"],
                radius=city["radius"],
                palette_name=pal,
                dpi=DPI,
                output_path=f"glcollective/output/florence/{city['slug']}_{pal}_r8.png",
            )
