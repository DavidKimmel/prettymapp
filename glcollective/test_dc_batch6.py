"""Batch 6: Abstract style WITH large landuse zoning blocks underneath."""

import copy
from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
from prettymapp.settings import STYLES

from glcollective.scaling import scaled_street_widths, scale_draw_settings
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.landuse import inject_landuse_blocks

from pathlib import Path

ADDRESS = "National Mall, Washington DC"
SIZE = "16x20"
RADIUS = 5000
DPI = 300

ps = PRINT_SIZES[SIZE]
fig_scale = get_fig_scale(SIZE)


def render_with_landuse(settings: dict, bg_color: str, landuse_colors: list, output_name: str):
    """Render a map with large landuse blocks underneath buildings."""

    print(f"Geocoding '{ADDRESS}'...")
    aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)

    print(f"Fetching OSM data (radius={RADIUS}m)...")
    df = get_osm_geometries(aoi=aoi)
    print(f"  {len(df)} base geometries")

    print("Fetching landuse blocks...")
    df, landuse_draw = inject_landuse_blocks(df, aoi, landuse_colors)
    print(f"  {len(df)} total geometries (with landuse)")

    # Add landuse_block to draw settings
    full_settings = copy.deepcopy(settings)
    if landuse_draw:
        full_settings["landuse_block"] = landuse_draw

    with scaled_street_widths(RADIUS, fig_scale) as zoom:
        scaled_settings = scale_draw_settings(full_settings, zoom)

        plot = Plot(
            df=df,
            aoi_bounds=aoi_bounds,
            draw_settings=scaled_settings,
            shape="rectangle",
            name_on=False,
            contour_width=0,
            bg_shape=None,
            bg_buffer=0,
            bg_color=bg_color,
            credits=False,
        )

        plot.fig.set_dpi(DPI)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
        fig = plot.plot_all()

    out = Path(f"glcollective/output/{output_name}")
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"Saving to {out}...")
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=bg_color)
    print(f"Done. {out.stat().st_size / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] if len(sys.argv) > 1 else ["26", "27", "28"]

    variations = {
        "26": {
            "name": "Atlas Blocks Warm",
            "bg_color": "#F5F0E6",
            "landuse_colors": ["#E8722A", "#D4A03C", "#4A4A4A"],
            "settings": {
                "urban": {"cmap": ["#E07A3A", "#D4A03C", "#2A9D8F"], "ec": "none", "lw": 0, "zorder": 4},
                "water": {"fc": "#F5F0E6", "ec": "none", "lw": 0, "zorder": 1},
                "grassland": {"fc": "#2A9D8F", "ec": "none", "lw": 0, "zorder": 2},
                "woodland": {"fc": "#5C7A5A", "ec": "none", "lw": 0, "zorder": 2},
                "streets": {"fc": "#F5F0E6", "zorder": 5},
                "other": {"fc": "#C8B89A", "ec": "none", "lw": 0, "zorder": 3},
            },
        },
        "27": {
            "name": "Atlas Blocks Colorful",
            "bg_color": "#F5F0E6",
            "landuse_colors": ["#E8722A", "#C8B89A", "#6B8E6B"],
            "settings": {
                "urban": {"cmap": ["#E07A3A", "#4A4A4A", "#2A9D8F"], "ec": "none", "lw": 0, "zorder": 4},
                "water": {"fc": "#F5F0E6", "ec": "none", "lw": 0, "zorder": 1},
                "grassland": {"fc": "#E8A84C", "ec": "none", "lw": 0, "zorder": 2},
                "woodland": {"fc": "#6B9E6B", "ec": "none", "lw": 0, "zorder": 2},
                "streets": {"fc": "#F5F0E6", "zorder": 5},
                "other": {"fc": "#D4856A", "ec": "none", "lw": 0, "zorder": 3},
            },
        },
        "28": {
            "name": "Atlas Blocks Midnight",
            "bg_color": "#0F1923",
            "landuse_colors": ["#D4A843", "#8B6914", "#2A4A3A"],
            "settings": {
                "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "none", "lw": 0, "zorder": 4},
                "water": {"fc": "#0F1923", "ec": "none", "lw": 0, "zorder": 1},
                "grassland": {"fc": "#1C2E1F", "ec": "none", "lw": 0, "zorder": 2},
                "woodland": {"fc": "#1A2818", "ec": "none", "lw": 0, "zorder": 2},
                "streets": {"fc": "#E8E0D0", "zorder": 5},
                "other": {"fc": "#1A2530", "ec": "none", "lw": 0, "zorder": 3},
            },
        },
    }

    for key in which:
        v = variations[key]
        slug = v["name"].lower().replace(" ", "_")
        print(f"\n{'='*60}\nRUN {key}: {v['name']}\n{'='*60}")
        render_with_landuse(
            settings=v["settings"],
            bg_color=v["bg_color"],
            landuse_colors=v["landuse_colors"],
            output_name=f"dc_run{key}_{slug}.png",
        )
