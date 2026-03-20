"""Production batch — Nordic + Florence posters at 300 DPI.

Renders 4 cities x 2 styles = 8 posters. Only saves final posters.
Full extent (8000m radius), 300 DPI, 16x20.
"""

import copy
import gc
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt

from glcollective.florence_style import render_florence
from glcollective.compose_florence import compose_florence_poster

from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
import prettymapp.plotting as _plotting_module

from glcollective.compose import compose_print
from glcollective.favorites import SIMPLE_STREETS, SIMPLE_NORDIC
from glcollective.preprocessing import preprocess
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.scaling import compute_zoom_scale, scale_draw_settings

DPI = 300
SIZE = "16x20"
OUTPUT_DIR = Path("glcollective/output/TestBatch")
SWITZER_BOLD = "C:/Users/kimme/Downloads/Switzer_Complete/Switzer_Complete/Fonts/WEB/fonts/Switzer-Bold.ttf"

CITIES = [
    {"address": "National Mall, Washington DC", "city": "Washington", "state": "District of Columbia", "slug": "dc", "radius": 8000, "lat": 38.8894, "lon": -77.0352},
    {"address": "Inner Harbor, Baltimore", "city": "Baltimore", "state": "Maryland", "slug": "balt", "radius": 8000, "lat": 39.2860, "lon": -76.6122},
    {"address": "Point State Park, Pittsburgh", "city": "Pittsburgh", "state": "Pennsylvania", "slug": "pgh", "radius": 8000, "lat": 40.4417, "lon": -79.9959},
    {"address": "Dam Square, Amsterdam", "city": "Amsterdam", "state": "Netherlands", "slug": "ams", "radius": 8000, "lat": 52.3731, "lon": 4.8932},
]


def render_nordic_poster(city: dict) -> Path:
    """Render Nordic map and compose into poster. Only saves poster."""
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)

    print(f"\n[Nordic] {city['city']} (r={city['radius']}m, {DPI} DPI)...")
    aoi = get_aoi(address=city["address"], radius=city["radius"], rectangular=True)
    aoi_bounds = list(aoi.bounds)

    df = get_osm_geometries(aoi=aoi)
    df = preprocess(df, aoi, keep_railways=False)

    settings = copy.deepcopy(SIMPLE_NORDIC["draw_settings"])
    zoom = compute_zoom_scale(city["radius"], fig_scale)
    scaled_streets = {k: v * zoom for k, v in SIMPLE_STREETS.items()}
    scaled_settings = scale_draw_settings(settings, zoom)

    original = _plotting_module.STREETS_WIDTH
    _plotting_module.STREETS_WIDTH = scaled_streets
    try:
        plot = Plot(
            df=df, aoi_bounds=aoi_bounds, draw_settings=scaled_settings,
            shape="rectangle", name_on=False, contour_width=0,
            bg_shape=None, bg_buffer=0, bg_color=SIMPLE_NORDIC["bg_color"], credits=False,
        )
        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()
    finally:
        _plotting_module.STREETS_WIDTH = original

    # Save temp map
    tmp = OUTPUT_DIR / f"_tmp_nordic_{city['slug']}.png"
    fig.savefig(str(tmp), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=SIMPLE_NORDIC["bg_color"])
    plt.close(fig)
    del plot, fig
    gc.collect()

    # Compose poster
    out_path = str(OUTPUT_DIR / f"nordic_{city['slug']}_poster.png")
    result = compose_print(
        map_image_path=str(tmp),
        city_name=city["city"],
        state_or_region=city["state"],
        address=city["address"],
        size_name=SIZE,
        dpi=DPI,
        bg_color="#FFFFFF",
        text_color="#1A1A1A",
        output_path=out_path,
    )

    # Clean up temp
    os.remove(str(tmp))
    return result


def render_florence_poster(city: dict) -> Path:
    """Render Florence map and compose into poster. Only saves poster."""
    print(f"\n[Florence] {city['city']} (r={city['radius']}m, {DPI} DPI)...")

    # Render map to temp
    tmp = str(OUTPUT_DIR / f"_tmp_florence_{city['slug']}.png")
    render_florence(
        address=city["address"],
        radius=city["radius"],
        palette_name="florence",
        dpi=DPI,
        output_path=tmp,
    )

    # Compose poster
    out_path = str(OUTPUT_DIR / f"florence_{city['slug']}_poster.png")
    result = compose_florence_poster(
        map_image_path=tmp,
        city_name=city["city"],
        state_or_region=city["state"],
        lat=city["lat"],
        lon=city["lon"],
        palette_name="florence",
        dpi=DPI,
        font_path=SWITZER_BOLD,
        output_path=out_path,
    )

    # Clean up temp
    os.remove(tmp)
    return result


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Production batch: {len(CITIES)} cities x 2 styles at {DPI} DPI / {SIZE}")
    print(f"Output: {OUTPUT_DIR}/\n")

    for city in CITIES:
        florence = render_florence_poster(city)
        print(f"  Done: {florence}")

        nordic = render_nordic_poster(city)
        print(f"  Done: {nordic}")

    print(f"\nDone! All posters in {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
