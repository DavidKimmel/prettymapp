"""Abstract block style — pushing toward AtlasMapDesign competitor look.

Key changes from Peach Blocks:
- Warm base color (not white) so empty areas aren't blank
- Buildings blend into landuse blocks (matching/complementary colors, no outlines)
- More landuse block color variety
- Subtle dotted water in a light tone
- Cream/white roads for clean separation
"""

import copy
import numpy as np
from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
from prettymapp.settings import STYLES

from glcollective.scaling import scaled_street_widths, scale_draw_settings
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.landuse import inject_landuse_blocks
from glcollective.preprocessing import preprocess

from pathlib import Path

ADDRESS = "National Mall, Washington DC"
SIZE = "16x20"
RADIUS = 5000
DPI = 300
ps = PRINT_SIZES[SIZE]
fig_scale = get_fig_scale(SIZE)


def render_abstract(settings, bg_color, landuse_colors, output_name):
    print(f"\nRendering {output_name}...")
    aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)

    df = get_osm_geometries(aoi=aoi)
    df = preprocess(df, aoi, keep_railways=False)

    df, landuse_draw = inject_landuse_blocks(df, aoi, landuse_colors)
    print(f"  {len(df)} total geometries")

    full_settings = copy.deepcopy(settings)
    if landuse_draw:
        full_settings["landuse_block"] = landuse_draw

    with scaled_street_widths(RADIUS, fig_scale) as zoom:
        scaled = scale_draw_settings(full_settings, zoom)
        plot = Plot(
            df=df, aoi_bounds=aoi_bounds, draw_settings=scaled,
            shape="rectangle", name_on=False, contour_width=0,
            bg_shape=None, bg_buffer=0, bg_color=bg_color, credits=False,
        )
        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()

    out = Path(f"glcollective/output/{output_name}")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=bg_color)
    print(f"  Done. {out.stat().st_size / 1024 / 1024:.1f} MB")


VARIATIONS = {
    # V1: Warm earthy abstract — buildings match block colors, subtle water
    "v1_warm_abstract": {
        "bg_color": "#F0E8D8",  # warm sand base — NOT white
        "landuse_colors": ["#E8722A", "#D4A03C", "#7B9E6B"],  # orange, gold, sage
        "settings": {
            "urban": {"cmap": ["#E07A3A", "#C4893A", "#7B9E6B"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {
                "fc": "#D4E4E0", "ec": "#D4E4E0", "lw": 0, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#B8CEC8",
            },
            "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 5},
            "other": {"fc": "#E0D4C0", "ec": "none", "lw": 0, "zorder": 3},
        },
    },

    # V2: Bold multi-tone — more color variety, charcoal accents
    "v2_bold_multi": {
        "bg_color": "#EDE6D6",
        "landuse_colors": ["#E07A3A", "#4A6A7A", "#C4893A"],  # orange, slate blue, gold
        "settings": {
            "urban": {"cmap": ["#E07A3A", "#4A6A7A", "#C4893A"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {
                "fc": "#DCE8E4", "ec": "#DCE8E4", "lw": 0, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#C0D4CE",
            },
            "grassland": {"fc": "#8AAE7A", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C7A52", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F2EDE2", "zorder": 5},
            "other": {"fc": "#D8CEB8", "ec": "none", "lw": 0, "zorder": 3},
        },
    },

    # V3: Terracotta & teal — Mediterranean feel, strong contrast
    "v3_terracotta_teal": {
        "bg_color": "#F0E6DA",
        "landuse_colors": ["#C05A3C", "#2A8A7A", "#D4A050"],  # terracotta, teal, amber
        "settings": {
            "urban": {"cmap": ["#C05A3C", "#2A8A7A", "#D4A050"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {
                "fc": "#D8E8E2", "ec": "#D8E8E2", "lw": 0, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#B8D0C8",
            },
            "grassland": {"fc": "#6AA088", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#4A7A68", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5EEE4", "zorder": 5},
            "other": {"fc": "#DDD0BE", "ec": "none", "lw": 0, "zorder": 3},
        },
    },

    # V4: Sunset palette — coral, amber, sage with warm undertone
    "v4_sunset": {
        "bg_color": "#F2EADE",
        "landuse_colors": ["#E06050", "#E8A040", "#8AAA6A"],  # coral, amber, sage
        "settings": {
            "urban": {"cmap": ["#E06050", "#E8A040", "#8AAA6A"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {
                "fc": "#DAE6E0", "ec": "#DAE6E0", "lw": 0, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#BED0C8",
            },
            "grassland": {"fc": "#7AAE68", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5A8A4A", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5EEE4", "zorder": 5},
            "other": {"fc": "#DED4C2", "ec": "none", "lw": 0, "zorder": 3},
        },
    },

    # V5: Atlas original — closest to competitor, orange/teal/charcoal
    "v5_atlas_original": {
        "bg_color": "#EEE6D4",
        "landuse_colors": ["#E07838", "#5A5A5A", "#2A9080"],  # orange, charcoal, teal
        "settings": {
            "urban": {"cmap": ["#E07838", "#5A5A5A", "#2A9080"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {
                "fc": "#DDE8E2", "ec": "#DDE8E2", "lw": 0, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#C2D4CC",
            },
            "grassland": {"fc": "#7AAA6A", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#4A7A42", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F2ECDE", "zorder": 5},
            "other": {"fc": "#D8CEB6", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
}


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] if len(sys.argv) > 1 else VARIATIONS.keys()
    for key in which:
        v = VARIATIONS[key]
        render_abstract(
            settings=v["settings"],
            bg_color=v["bg_color"],
            landuse_colors=v["landuse_colors"],
            output_name=f"dc_abstract_{key}.png",
        )
