"""Batch city poster generator — Warm V3A + Simple Nordic across multiple cities.

Renders both themes for each city at 200 DPI / 16x20, then composes
into white-margin poster layouts.
"""

import copy
import gc
import sys
from pathlib import Path

import matplotlib.pyplot as plt

from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
import prettymapp.plotting as _plotting_module

from glcollective.compose import compose_print
from glcollective.favorites import SIMPLE_STREETS
from glcollective.landuse import inject_landuse_blocks
from glcollective.preprocessing import preprocess, remove_railways
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.scaling import compute_zoom_scale, scale_draw_settings

DPI = 200
SIZE = "16x20"
OUTPUT_DIR = Path("glcollective/output/city_posters")

# Cities — all previously cached
CITIES = [
    {"address": "National Mall, Washington DC", "city": "Washington", "state": "District of Columbia", "radius": 5000},
    {"address": "Midtown Manhattan, New York", "city": "New York", "state": "New York", "radius": 5000},
    {"address": "French Quarter, New Orleans", "city": "New Orleans", "state": "Louisiana", "radius": 5000},
    {"address": "Inner Harbor, Baltimore", "city": "Baltimore", "state": "Maryland", "radius": 5000},
    {"address": "Notre-Dame, Paris", "city": "Paris", "state": "France", "radius": 6000},
    {"address": "Point State Park, Pittsburgh", "city": "Pittsburgh", "state": "Pennsylvania", "radius": 4000},
]

# --- Theme: Warm V3A ---
WARM_LANDUSE = ["#E8722A", "#D4A03C", "#7B9E6B"]
WARM_BG = "#F0E8D8"
WARM_SETTINGS = {
    "water": {
        "fc": "#a1e3ff", "ec": "#6A9AAA", "lw": 0.01,
        "zorder": 1, "hatch": "ooo...",
    },
    "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
    "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
    "streets": {"fc": "#4A4A4A", "zorder": 5},
}

# --- Theme: Simple Nordic ---
NORDIC_BG = "#3A5A78"
NORDIC_SETTINGS = {
    "urban": {"cmap": [NORDIC_BG], "ec": "none", "lw": 0, "zorder": 1},
    "water": {"fc": "#FFFFFF", "ec": "none", "lw": 0, "zorder": 2},
    "grassland": {"fc": "#4A7A6A", "ec": "none", "lw": 0, "zorder": 2},
    "woodland": {"fc": "#4A7A6A", "ec": "none", "lw": 0, "zorder": 2},
    "streets": {"fc": "#FFFFFF", "zorder": 5},
    "other": {"fc": NORDIC_BG, "ec": "none", "lw": 0, "zorder": 1},
}


def slug(text: str) -> str:
    return text.lower().replace(" ", "_").replace(",", "")


def render_warm(city_info: dict) -> Path:
    """Render Warm V3A for a city — no buildings, landuse blocks, dotted water."""
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)
    name = f"warm_v3a_{slug(city_info['city'])}"

    print(f"\n[Warm V3A] {city_info['city']}...")
    aoi = get_aoi(address=city_info["address"], radius=city_info["radius"], rectangular=True)
    aoi_bounds = list(aoi.bounds)

    df = get_osm_geometries(aoi=aoi)
    # Drop buildings and other — only keep water, parks, woodland, streets
    df = df[~df["landcover_class"].isin(["urban", "other"])].copy()
    # Remove railways — they stack up into thick corridors
    df = remove_railways(df)

    # Inject landuse blocks
    settings = copy.deepcopy(WARM_SETTINGS)
    df, landuse_draw = inject_landuse_blocks(df, aoi, WARM_LANDUSE)
    if landuse_draw:
        settings["landuse_block"] = landuse_draw

    zoom = compute_zoom_scale(city_info["radius"], fig_scale)
    scaled_streets = {k: v * zoom for k, v in SIMPLE_STREETS.items()}
    scaled_settings = scale_draw_settings(settings, zoom)

    original = _plotting_module.STREETS_WIDTH
    _plotting_module.STREETS_WIDTH = scaled_streets
    try:
        plot = Plot(
            df=df, aoi_bounds=aoi_bounds, draw_settings=scaled_settings,
            shape="rectangle", name_on=False, contour_width=0,
            bg_shape=None, bg_buffer=0, bg_color=WARM_BG, credits=False,
        )
        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()
    finally:
        _plotting_module.STREETS_WIDTH = original

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / f"{name}.png"
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=WARM_BG)
    print(f"  Map saved: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    plt.close(fig)
    del plot, fig
    gc.collect()
    return out


def render_nordic(city_info: dict) -> Path:
    """Render Simple Nordic for a city — preprocessed, simplified streets."""
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)
    name = f"nordic_{slug(city_info['city'])}"

    print(f"\n[Nordic] {city_info['city']}...")
    aoi = get_aoi(address=city_info["address"], radius=city_info["radius"], rectangular=True)
    aoi_bounds = list(aoi.bounds)

    df = get_osm_geometries(aoi=aoi)
    df = preprocess(df, aoi, keep_railways=False)

    settings = copy.deepcopy(NORDIC_SETTINGS)

    zoom = compute_zoom_scale(city_info["radius"], fig_scale)
    scaled_streets = {k: v * zoom for k, v in SIMPLE_STREETS.items()}
    scaled_settings = scale_draw_settings(settings, zoom)

    original = _plotting_module.STREETS_WIDTH
    _plotting_module.STREETS_WIDTH = scaled_streets
    try:
        plot = Plot(
            df=df, aoi_bounds=aoi_bounds, draw_settings=scaled_settings,
            shape="rectangle", name_on=False, contour_width=0,
            bg_shape=None, bg_buffer=0, bg_color=NORDIC_BG, credits=False,
        )
        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()
    finally:
        _plotting_module.STREETS_WIDTH = original

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / f"{name}.png"
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=NORDIC_BG)
    print(f"  Map saved: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    plt.close(fig)
    del plot, fig
    gc.collect()
    return out


def make_poster(map_path: Path, city_info: dict, theme: str, bg: str) -> Path:
    """Compose a map into a white-margin poster."""
    name = f"{theme}_{slug(city_info['city'])}_poster"
    out_path = str(OUTPUT_DIR / f"{name}.png")

    text_color = "#1A1A1A"
    poster_bg = "#FFFFFF"

    return compose_print(
        map_image_path=str(map_path),
        city_name=city_info["city"],
        state_or_region=city_info["state"],
        address=city_info["address"],
        size_name=SIZE,
        dpi=DPI,
        bg_color=poster_bg,
        text_color=text_color,
        output_path=out_path,
    )


def main() -> None:
    cities = CITIES

    print(f"Rendering {len(cities)} cities x 2 themes at {DPI} DPI / {SIZE}")
    print(f"Output: {OUTPUT_DIR}/\n")

    for city in cities:
        # Warm V3A
        warm_map = render_warm(city)
        warm_poster = make_poster(warm_map, city, "warm_v3a", WARM_BG)
        print(f"  Poster: {warm_poster}")

        # Nordic
        nordic_map = render_nordic(city)
        nordic_poster = make_poster(nordic_map, city, "nordic", NORDIC_BG)
        print(f"  Poster: {nordic_poster}")

    print(f"\nDone! All posters in {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
