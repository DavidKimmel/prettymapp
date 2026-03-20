"""Warm Abstract V3 — no buildings, fixed water hatch, lighter streets.

Changes:
- Drop urban geometries entirely (huge speed boost)
- Drop "other" layer (parking/piers = noise)
- Fix water hatch: ec must contrast fc for dots to show
- Lighter dark gray streets (#4A4A4A instead of #3A3A3A)
- Landuse blocks + parks/woodland + water + streets only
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
DPI = 200
SIZE = "16x20"
OUTPUT_DIR = Path("glcollective/output/themes")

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

# Water: light blue fill, dot hatch, no polygon outline
# In matplotlib: ec controls BOTH edge color and hatch stroke color
# lw:0 hides the polygon edge, but hatch still renders with ec color
# Water hatch: softer color, rendered at higher DPI for finer dots
WATER = {
    "fc": "#a1e3ff",
    "ec": "#6A9AAA",       # soft blue-gray dots (not harsh dark)
    "lw": 0.01,            # near-invisible outline, but needed for hatch to render
    "zorder": 1,
    "hatch": "ooo...",
}

VARIATIONS = {
    # V3A: Standard landuse colors, lighter streets
    "warm_v3a": {
        "landuse_colors": ["#E8722A", "#D4A03C", "#7B9E6B"],
        "streets_fc": "#4A4A4A",
    },

    # V3B: Even lighter streets (#5A5A5A), same landuse
    "warm_v3b": {
        "landuse_colors": ["#E8722A", "#D4A03C", "#7B9E6B"],
        "streets_fc": "#5A5A5A",
    },

    # V3C: Lighter streets + more saturated landuse
    "warm_v3c": {
        "landuse_colors": ["#E05A1A", "#C89020", "#4A8A4A"],
        "streets_fc": "#4A4A4A",
    },
}


def render(name: str, landuse_colors: list[str], streets_fc: str) -> None:
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)

    print(f"\nRendering {name}...")
    aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)

    df = get_osm_geometries(aoi=aoi)

    # Drop urban and other — we only want water, parks, woodland, streets
    before = len(df)
    df = df[~df["landcover_class"].isin(["urban", "other"])].copy()
    print(f"  Dropped urban+other: {before} -> {len(df)} geometries")

    # Inject landuse blocks
    df, landuse_draw = inject_landuse_blocks(df, aoi, landuse_colors)

    settings = {
        "water": WATER,
        "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
        "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
        "streets": {"fc": streets_fc, "zorder": 5},
    }
    if landuse_draw:
        settings["landuse_block"] = landuse_draw

    zoom = compute_zoom_scale(RADIUS, fig_scale)
    scaled_streets = {k: v * zoom for k, v in SIMPLE_STREETS.items()}
    scaled_settings = scale_draw_settings(copy.deepcopy(settings), zoom)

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
        v = VARIATIONS[name]
        render(name, v["landuse_colors"], v["streets_fc"])
