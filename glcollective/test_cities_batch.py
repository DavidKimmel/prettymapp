"""Multi-city test: Atlas Warm Refined + Peach Blocks across 5 cities."""

import copy
from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
from prettymapp.settings import STYLES

from glcollective.scaling import scaled_street_widths, scale_draw_settings
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.landuse import inject_landuse_blocks

from pathlib import Path

SIZE = "16x20"
DPI = 300
ps = PRINT_SIZES[SIZE]
fig_scale = get_fig_scale(SIZE)

# --- Theme A: Atlas Warm Refined (run 29 style) ---
ATLAS_WARM = {
    "settings": {
        "urban": {"cmap": ["#E07A3A", "#D4A03C", "#2A9D8F"], "ec": "none", "lw": 0, "zorder": 4},
        "water": {"fc": "#F5F0E6", "ec": "none", "lw": 0, "zorder": 1},
        "grassland": {"fc": "#2A9D8F", "ec": "none", "lw": 0, "zorder": 2},
        "woodland": {"fc": "#5C7A5A", "ec": "none", "lw": 0, "zorder": 2},
        "streets": {"fc": "#F5F0E6", "ec": "#D0C8B8", "lw": 0.15, "zorder": 5},
        "other": {"fc": "#E8E0D0", "ec": "#D0C8B8", "lw": 0.1, "zorder": 3},
    },
    "bg_color": "#F5F0E6",
    "landuse_colors": ["#E8A050", "#C8986A", "#8BAA7E"],
}

# --- Theme B: Peach Blocks (run 30 style) ---
PEACH_BLOCKS = {
    "settings": {
        "urban": {"cmap": ["#FFC857", "#E9724C", "#C5283D"], "ec": "#FFFFFF", "lw": 0.1, "zorder": 4},
        "water": {
            "fc": "#a1e3ff", "ec": "#85c9e6", "lw": 1, "zorder": 1,
            "hatch": "ooo...", "hatch_c": "#2F3737",
        },
        "grassland": {"fc": "#D0F1BF", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
        "woodland": {"fc": "#64B96A", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
        "streets": {"fc": "#2F3737", "zorder": 5},
        "other": {"fc": "#F2F4CB", "ec": "#FFFFFF", "lw": 0.1, "zorder": 3},
    },
    "bg_color": "#FFFFFF",
    "landuse_colors": ["#FFC857", "#E9724C", "#C5283D"],
}

CITIES = {
    "new_york": {"address": "Midtown Manhattan, New York", "radius": 5000},
    "baltimore": {"address": "Inner Harbor, Baltimore", "radius": 5000},
    "paris": {"address": "Notre-Dame, Paris", "radius": 6000},
    "pittsburgh": {"address": "Point State Park, Pittsburgh", "radius": 4000},
    "new_orleans": {"address": "French Quarter, New Orleans", "radius": 5000},
}


def render_with_landuse(address, radius, theme, output_name):
    """Render map with landuse blocks underneath."""
    settings = theme["settings"]
    bg_color = theme["bg_color"]
    landuse_colors = theme["landuse_colors"]

    print(f"  Geocoding '{address}'...")
    aoi = get_aoi(address=address, radius=radius, rectangular=True)
    aoi_bounds = list(aoi.bounds)

    print(f"  Fetching OSM data (radius={radius}m)...")
    df = get_osm_geometries(aoi=aoi)
    print(f"    {len(df)} base geometries")

    print("  Fetching landuse blocks...")
    df, landuse_draw = inject_landuse_blocks(df, aoi, landuse_colors)
    print(f"    {len(df)} total geometries")

    full_settings = copy.deepcopy(settings)
    if landuse_draw:
        full_settings["landuse_block"] = landuse_draw

    with scaled_street_widths(radius, fig_scale) as zoom:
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
    print(f"  Saving to {out}...")
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=bg_color)
    print(f"  Done. {out.stat().st_size / 1024 / 1024:.1f} MB\n")


if __name__ == "__main__":
    import sys

    # Accept city names or "all" as arguments
    requested = sys.argv[1:] if len(sys.argv) > 1 else list(CITIES.keys())

    for city_key in requested:
        city = CITIES[city_key]
        addr = city["address"]
        radius = city["radius"]

        # Atlas Warm
        print(f"\n{'='*60}")
        print(f"{city_key.upper()} — Atlas Warm Refined")
        print(f"{'='*60}")
        render_with_landuse(addr, radius, ATLAS_WARM,
                            f"{city_key}_atlas_warm.png")

        # Peach Blocks
        print(f"{'='*60}")
        print(f"{city_key.upper()} — Peach Blocks")
        print(f"{'='*60}")
        render_with_landuse(addr, radius, PEACH_BLOCKS,
                            f"{city_key}_peach_blocks.png")
