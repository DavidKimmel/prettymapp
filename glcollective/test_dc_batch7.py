"""Batch 7: Refined versions based on feedback + Amsterdam tests."""

import copy
from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
from prettymapp.settings import STYLES

from glcollective.scaling import scaled_street_widths, scale_draw_settings
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.landuse import inject_landuse_blocks
from glcollective.render import render_map

from pathlib import Path

SIZE = "16x20"
RADIUS = 5000
DPI = 300
ps = PRINT_SIZES[SIZE]
fig_scale = get_fig_scale(SIZE)


def render_with_landuse(address, settings, bg_color, landuse_colors, output_name):
    """Render map with landuse blocks underneath."""
    print(f"Geocoding '{address}'...")
    aoi = get_aoi(address=address, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)

    print(f"Fetching OSM data (radius={RADIUS}m)...")
    df = get_osm_geometries(aoi=aoi)
    print(f"  {len(df)} base geometries")

    print("Fetching landuse blocks...")
    df, landuse_draw = inject_landuse_blocks(df, aoi, landuse_colors)
    print(f"  {len(df)} total geometries (with landuse)")

    full_settings = copy.deepcopy(settings)
    if landuse_draw:
        full_settings["landuse_block"] = landuse_draw

    with scaled_street_widths(RADIUS, fig_scale) as zoom:
        scaled_settings = scale_draw_settings(full_settings, zoom)
        plot = Plot(
            df=df, aoi_bounds=aoi_bounds, draw_settings=scaled_settings,
            shape="rectangle", name_on=False, contour_width=0,
            bg_shape=None, bg_buffer=0, bg_color=bg_color, credits=False,
        )
        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()

    out = Path(f"glcollective/output/{output_name}")
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"Saving to {out}...")
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=bg_color)
    print(f"Done. {out.stat().st_size / 1024 / 1024:.1f} MB")


# --- Run 29: Fix run 26 — softer grey, street outlines, airport differentiated ---
RUN29_SETTINGS = {
    "urban": {"cmap": ["#E07A3A", "#D4A03C", "#2A9D8F"], "ec": "none", "lw": 0, "zorder": 4},
    "water": {"fc": "#F5F0E6", "ec": "none", "lw": 0, "zorder": 1},
    "grassland": {"fc": "#2A9D8F", "ec": "none", "lw": 0, "zorder": 2},
    "woodland": {"fc": "#5C7A5A", "ec": "none", "lw": 0, "zorder": 2},
    # Streets get thin outline so they separate from water
    "streets": {"fc": "#F5F0E6", "ec": "#D0C8B8", "lw": 0.15, "zorder": 5},
    # Other (airports, parking, piers) — light warm fill instead of white
    "other": {"fc": "#E8E0D0", "ec": "#D0C8B8", "lw": 0.1, "zorder": 3},
}
RUN29_LANDUSE = ["#E8A050", "#C8986A", "#8BAA7E"]  # softer — warm orange, tan, sage (no dark grey)

# --- Run 30: Run 22 style (Peach + hatched water + thin white outlines) WITH landuse blocks ---
RUN30_SETTINGS = {
    "urban": {"cmap": ["#FFC857", "#E9724C", "#C5283D"], "ec": "#FFFFFF", "lw": 0.1, "zorder": 4},
    "water": {
        "fc": "#a1e3ff", "ec": "#85c9e6", "lw": 1, "zorder": 1,
        "hatch": "ooo...", "hatch_c": "#2F3737",
    },
    "grassland": {"fc": "#D0F1BF", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
    "woodland": {"fc": "#64B96A", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
    "streets": {"fc": "#2F3737", "zorder": 5},
    "other": {"fc": "#F2F4CB", "ec": "#FFFFFF", "lw": 0.1, "zorder": 3},
}
RUN30_LANDUSE = ["#FFC857", "#E9724C", "#C5283D"]  # same peach cmap for blocks


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] if len(sys.argv) > 1 else ["29", "30", "31", "32", "33"]

    for key in which:
        print(f"\n{'='*60}")

        if key == "29":
            print("RUN 29: Atlas Warm Refined (DC)")
            print("="*60)
            render_with_landuse(
                "National Mall, Washington DC", RUN29_SETTINGS, "#F5F0E6",
                RUN29_LANDUSE, "dc_run29_atlas_warm_refined.png",
            )

        elif key == "30":
            print("RUN 30: Peach Blocks (DC)")
            print("="*60)
            render_with_landuse(
                "National Mall, Washington DC", RUN30_SETTINGS, "#FFFFFF",
                RUN30_LANDUSE, "dc_run30_peach_blocks.png",
            )

        elif key == "31":
            print("RUN 31: Atlas Warm Refined (Amsterdam)")
            print("="*60)
            render_with_landuse(
                "Dam Square, Amsterdam", RUN29_SETTINGS, "#F5F0E6",
                RUN29_LANDUSE, "amsterdam_run31_atlas_warm.png",
            )

        elif key == "32":
            print("RUN 32: Midnight Clean (Amsterdam)")
            print("="*60)
            # Run 25 style — no landuse blocks needed
            STYLES["_test_r32"] = {
                "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "none", "lw": 0, "zorder": 4},
                "water": {"fc": "#0F1923", "ec": "none", "lw": 0, "zorder": 1},
                "grassland": {"fc": "#1C2E1F", "ec": "none", "lw": 0, "zorder": 2},
                "woodland": {"fc": "#1A2818", "ec": "none", "lw": 0, "zorder": 2},
                "streets": {"fc": "#E8E0D0", "zorder": 3},
                "other": {"fc": "#1A2530", "ec": "none", "lw": 0, "zorder": 3},
            }
            try:
                render_map(
                    address="Dam Square, Amsterdam", theme="_test_r32", size=SIZE,
                    radius=RADIUS, shape="rectangle", dpi=DPI, name_on=False,
                    contour_width=0, bg_shape=None, bg_buffer=0,
                    bg_color="#0F1923", credits=False,
                    output_path="glcollective/output/amsterdam_run32_midnight_clean.png",
                )
            finally:
                del STYLES["_test_r32"]

        elif key == "33":
            print("RUN 33: Peach Blocks (Amsterdam)")
            print("="*60)
            render_with_landuse(
                "Dam Square, Amsterdam", RUN30_SETTINGS, "#FFFFFF",
                RUN30_LANDUSE, "amsterdam_run33_peach_blocks.png",
            )

        print(f"Run {key} complete.\n")
