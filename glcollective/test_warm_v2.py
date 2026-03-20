"""Warm Abstract V2 — between original detail and simplified.

Key changes from previous tests:
- Water: solid light blue + dot hatch, NO waterway injection (avoids line artifacts)
- Landuse blocks for neighborhood color mosaic
- Streets: dark gray (#3A3A3A) instead of white or black
- Reduced street widths (simplified road network)
- Two approaches for gap-filling:

  VA: Flat warm mid-tone for urban areas (no individual buildings visible)
  VB: Buildings ON but as 2-3 warm tones blending with landuse blocks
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
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.scaling import compute_zoom_scale, scale_draw_settings

ADDRESS = "National Mall, Washington DC"
RADIUS = 5000
DPI = 100
SIZE = "8x10"
OUTPUT_DIR = Path("glcollective/output/themes")

# Reduced streets with dark gray color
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

BG = "#F0E8D8"
LANDUSE_COLORS = ["#E8722A", "#D4A03C", "#7B9E6B"]

# Water: solid light blue + dot hatch, no edge lines
WATER = {
    "fc": "#a1e3ff", "ec": "#a1e3ff", "lw": 0, "zorder": 1,
    "hatch": "ooo...", "hatch_c": "#2F3737",
}

VARIATIONS = {
    # VA: Flat warm mid-tone urban fill — no individual buildings
    "warm_v2a": {
        "settings": {
            "urban": {"cmap": ["#D8C0A0"], "ec": "none", "lw": 0, "zorder": 3},
            "water": WATER,
            "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#3A3A3A", "zorder": 5},
            "other": {"fc": "#E0D0B8", "ec": "none", "lw": 0, "zorder": 3},
        },
    },

    # VB: Buildings as warm tones blending with landuse palette
    "warm_v2b": {
        "settings": {
            "urban": {"cmap": ["#E0A050", "#D4A03C", "#C8986A"], "ec": "none", "lw": 0, "zorder": 3},
            "water": WATER,
            "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#3A3A3A", "zorder": 5},
            "other": {"fc": "#E0D0B8", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
}


def render(name: str, settings: dict) -> None:
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)

    print(f"\nRendering {name}...")
    aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)

    # NO preprocessing — skip waterway injection to avoid line artifacts
    df = get_osm_geometries(aoi=aoi)

    full_settings = copy.deepcopy(settings)

    # Inject landuse blocks for neighborhood color
    df, landuse_draw = inject_landuse_blocks(df, aoi, LANDUSE_COLORS)
    if landuse_draw:
        full_settings["landuse_block"] = landuse_draw
    print(f"  {len(df)} geometries")

    zoom = compute_zoom_scale(RADIUS, fig_scale)
    scaled_streets = {k: v * zoom for k, v in SIMPLE_STREETS.items()}
    scaled_settings = scale_draw_settings(full_settings, zoom)

    original = _plotting_module.STREETS_WIDTH
    _plotting_module.STREETS_WIDTH = scaled_streets
    try:
        plot = Plot(
            df=df, aoi_bounds=aoi_bounds, draw_settings=scaled_settings,
            shape="rectangle", name_on=False, contour_width=0,
            bg_shape=None, bg_buffer=0, bg_color=BG, credits=False,
        )
        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()
    finally:
        _plotting_module.STREETS_WIDTH = original

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / f"{name}.png"
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=BG)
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
        render(name, VARIATIONS[name]["settings"])
