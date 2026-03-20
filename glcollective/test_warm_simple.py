"""Warm Abstract Simplified — 5 variations.

Starting from V1 warm abstract palette (oranges, yellows, greens, light blue water)
but simplified like the approved simple mono approach:
- Reduced street detail (SIMPLE_STREETS)
- Buildings hidden or minimal
- Landuse blocks carry the color
- Dotted water with light blue
- Cream/warm streets

Variations explore:
  v1: Buildings hidden (match bg), landuse blocks only for color
  v2: Buildings very subtle (slightly darker than bg), landuse blocks
  v3: No buildings, no landuse — just parks/water/streets on warm bg
  v4: Buildings hidden, landuse blocks + parks as distinct green
  v5: Bolder landuse blocks (more saturated), minimal everything else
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

from glcollective.landuse import inject_landuse_blocks
from glcollective.preprocessing import preprocess
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.scaling import compute_zoom_scale, scale_draw_settings

ADDRESS = "National Mall, Washington DC"
RADIUS = 5000
DPI = 100
SIZE = "8x10"
OUTPUT_DIR = Path("glcollective/output/themes")

# Reduced streets — same as approved simple style
SIMPLE_STREETS: dict[str, float] = {
    "motorway": 4,
    "trunk": 4,
    "primary": 3.5,
    "primary_link": 3.5,
    "motorway_link": 3,
    "secondary": 3,
    "secondary_link": 3,
    "tertiary": 2.0,
    "tertiary_link": 1.5,
    "cycleway": 0,
    "residential": 0.5,
    "service": 0,
    "unclassified": 0,
    "pedestrian": 0,
    "footway": 0,
}

BG = "#F0E8D8"  # warm sand base from V1

# Shared water style — light blue with dots
WATER_DOTTED = {
    "fc": "#C8E0E8", "ec": "#C8E0E8", "lw": 0, "zorder": 2,
    "hatch": "ooo...", "hatch_c": "#A8C8D4",
}

VARIATIONS = {
    # V1: Buildings hidden, landuse blocks carry all the color
    "warm_simple_v1": {
        "landuse_colors": ["#E8722A", "#D4A03C", "#7B9E6B"],
        "settings": {
            "urban": {"cmap": [BG], "ec": "none", "lw": 0, "zorder": 1},
            "water": WATER_DOTTED,
            "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 5},
            "other": {"fc": BG, "ec": "none", "lw": 0, "zorder": 1},
        },
    },

    # V2: Buildings as subtle warm tint (slightly darker than bg)
    "warm_simple_v2": {
        "landuse_colors": ["#E8722A", "#D4A03C", "#7B9E6B"],
        "settings": {
            "urban": {"cmap": ["#E6D8C0", "#E0D0B4", "#DCCAAE"], "ec": "none", "lw": 0, "zorder": 3},
            "water": WATER_DOTTED,
            "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 5},
            "other": {"fc": BG, "ec": "none", "lw": 0, "zorder": 1},
        },
    },

    # V3: No buildings, no landuse — just parks/water/streets on warm bg
    "warm_simple_v3": {
        "landuse_colors": None,
        "settings": {
            "urban": {"cmap": [BG], "ec": "none", "lw": 0, "zorder": 1},
            "water": WATER_DOTTED,
            "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 5},
            "other": {"fc": BG, "ec": "none", "lw": 0, "zorder": 1},
        },
    },

    # V4: Buildings hidden, landuse + parks as brighter distinct green
    "warm_simple_v4": {
        "landuse_colors": ["#E8722A", "#D4A03C", "#6AAA5A"],
        "settings": {
            "urban": {"cmap": [BG], "ec": "none", "lw": 0, "zorder": 1},
            "water": WATER_DOTTED,
            "grassland": {"fc": "#5CA84E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#4A8A3E", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 5},
            "other": {"fc": BG, "ec": "none", "lw": 0, "zorder": 1},
        },
    },

    # V5: Bolder/more saturated landuse, everything else minimal
    "warm_simple_v5": {
        "landuse_colors": ["#E05A1A", "#C89020", "#4A8A4A"],
        "settings": {
            "urban": {"cmap": [BG], "ec": "none", "lw": 0, "zorder": 1},
            "water": WATER_DOTTED,
            "grassland": {"fc": "#6AAE5A", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#4A8A3E", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 5},
            "other": {"fc": BG, "ec": "none", "lw": 0, "zorder": 1},
        },
    },
}


def render(name: str, settings: dict, bg: str, landuse_colors: list[str] | None) -> None:
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)

    print(f"\nRendering {name}...")
    aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)
    df = get_osm_geometries(aoi=aoi)
    df = preprocess(df, aoi, keep_railways=False)

    full_settings = copy.deepcopy(settings)

    if landuse_colors:
        df, landuse_draw = inject_landuse_blocks(df, aoi, landuse_colors)
        if landuse_draw:
            full_settings["landuse_block"] = landuse_draw

    zoom = compute_zoom_scale(RADIUS, fig_scale)
    scaled_streets = {k: v * zoom for k, v in SIMPLE_STREETS.items()}
    scaled_settings = scale_draw_settings(full_settings, zoom)

    original = _plotting_module.STREETS_WIDTH
    _plotting_module.STREETS_WIDTH = scaled_streets
    try:
        plot = Plot(
            df=df, aoi_bounds=aoi_bounds, draw_settings=scaled_settings,
            shape="rectangle", name_on=False, contour_width=0,
            bg_shape=None, bg_buffer=0, bg_color=bg, credits=False,
        )
        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()
    finally:
        _plotting_module.STREETS_WIDTH = original

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / f"{name}.png"
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=bg)
    print(f"  Saved: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)")
    plt.close(fig)
    del plot
    gc.collect()


if __name__ == "__main__":
    which = sys.argv[1:] if len(sys.argv) > 1 else list(VARIATIONS.keys())
    for name in which:
        if name not in VARIATIONS:
            print(f"Unknown: {name}. Options: {list(VARIATIONS.keys())}")
            continue
        v = VARIATIONS[name]
        render(name, v["settings"], BG, v["landuse_colors"])
