"""Simple Navy v2 — reduced street detail, lighter parks.

Changes from v1:
- Zero out residential, service, unclassified, pedestrian, footway streets
- Parks/woodland as a lighter navy shade (visible but subtle)
"""

import copy
import gc
from pathlib import Path

import matplotlib.pyplot as plt

from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
import prettymapp.plotting as _plotting_module

from glcollective.preprocessing import preprocess
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.scaling import compute_zoom_scale, scale_draw_settings

ADDRESS = "National Mall, Washington DC"
RADIUS = 5000
DPI = 100
SIZE = "8x10"
OUTPUT_DIR = Path("glcollective/output/themes")

# Street widths — zero out minor roads, keep only major network
SIMPLE_STREETS = {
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

BG = "#1B2A4A"
PARKS = "#243A5E"  # lighter navy for parks/green

SETTINGS = {
    "urban": {"cmap": [BG], "ec": "none", "lw": 0, "zorder": 1},
    "water": {"fc": "#FFFFFF", "ec": "none", "lw": 0, "zorder": 2},
    "grassland": {"fc": PARKS, "ec": "none", "lw": 0, "zorder": 2},
    "woodland": {"fc": PARKS, "ec": "none", "lw": 0, "zorder": 2},
    "streets": {"fc": "#FFFFFF", "zorder": 5},
    "other": {"fc": BG, "ec": "none", "lw": 0, "zorder": 1},
}


def render(name: str, streets: dict, settings: dict, bg: str) -> None:
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)

    print(f"\nRendering {name}...")
    aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)
    df = get_osm_geometries(aoi=aoi)
    df = preprocess(df, aoi, keep_railways=False)

    zoom = compute_zoom_scale(RADIUS, fig_scale)
    scaled_streets = {k: v * zoom for k, v in streets.items()}
    scaled_settings = scale_draw_settings(copy.deepcopy(settings), zoom)

    # Monkey-patch street widths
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


def render_poster(map_path: str, city: str, state: str, address: str, bg: str) -> None:
    """Compose the map into a poster template."""
    from glcollective.compose import compose_print

    compose_print(
        map_image_path=map_path,
        city_name=city,
        state_or_region=state,
        address=address,
        size_name="16x20",
        dpi=150,
        bg_color=bg,
        text_color="#FFFFFF",
        output_path="glcollective/output/themes/simple_navy_v2_poster.png",
    )


def render_poster(map_path: str, city: str, state: str, address: str, bg: str, out_name: str) -> None:
    """Compose the map into a poster template."""
    from glcollective.compose import compose_print

    compose_print(
        map_image_path=map_path,
        city_name=city,
        state_or_region=state,
        address=address,
        size_name="16x20",
        dpi=150,
        bg_color=bg,
        text_color="#FFFFFF" if _is_dark(bg) else "#1A1A1A",
        output_path=f"glcollective/output/themes/{out_name}_poster.png",
    )


def _is_dark(hex_color: str) -> bool:
    """Check if a hex color is dark (for choosing text color)."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (r * 299 + g * 587 + b * 114) / 1000 < 128


# --- Nordic simple: cool blues with green parks ---
NORDIC_BG = "#3A5A78"
NORDIC_PARKS = "#4A7A6A"  # blue-green for parks
NORDIC_SETTINGS = {
    "urban": {"cmap": [NORDIC_BG], "ec": "none", "lw": 0, "zorder": 1},
    "water": {"fc": "#FFFFFF", "ec": "none", "lw": 0, "zorder": 2},
    "grassland": {"fc": NORDIC_PARKS, "ec": "none", "lw": 0, "zorder": 2},
    "woodland": {"fc": NORDIC_PARKS, "ec": "none", "lw": 0, "zorder": 2},
    "streets": {"fc": "#FFFFFF", "zorder": 5},
    "other": {"fc": NORDIC_BG, "ec": "none", "lw": 0, "zorder": 1},
}

# --- Simple color variants ---
VARIANTS = {
    "simple_navy_v2": {"bg": "#1B2A4A", "parks": "#243A5E", "settings": SETTINGS},
    "simple_nordic": {"bg": NORDIC_BG, "parks": NORDIC_PARKS, "settings": NORDIC_SETTINGS},
    "simple_burgundy": {
        "bg": "#6B1D3A", "parks": "#7A3050",
        "settings": None,  # built on the fly
    },
    "simple_forest": {
        "bg": "#1A3C27", "parks": "#2A5040",
        "settings": None,
    },
    "simple_terracotta": {
        "bg": "#8B4A2B", "parks": "#7A5A40",
        "settings": None,
    },
    "simple_slate": {
        "bg": "#3A3F47", "parks": "#4A5060",
        "settings": None,
    },
    "simple_indigo": {
        "bg": "#312466", "parks": "#3E3478",
        "settings": None,
    },
    "simple_dusty_rose": {
        "bg": "#9E6B7B", "parks": "#8A7080",
        "settings": None,
    },
}


def _build_settings(bg: str, parks: str) -> dict:
    return {
        "urban": {"cmap": [bg], "ec": "none", "lw": 0, "zorder": 1},
        "water": {"fc": "#FFFFFF", "ec": "none", "lw": 0, "zorder": 2},
        "grassland": {"fc": parks, "ec": "none", "lw": 0, "zorder": 2},
        "woodland": {"fc": parks, "ec": "none", "lw": 0, "zorder": 2},
        "streets": {"fc": "#FFFFFF", "zorder": 5},
        "other": {"fc": bg, "ec": "none", "lw": 0, "zorder": 1},
    }


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] if len(sys.argv) > 1 else list(VARIANTS.keys())

    for name in which:
        if name not in VARIANTS:
            print(f"Unknown: {name}. Options: {list(VARIANTS.keys())}")
            continue
        v = VARIANTS[name]
        settings = v["settings"] or _build_settings(v["bg"], v["parks"])
        render(name, SIMPLE_STREETS, settings, v["bg"])
        # Also make poster for nordic
        if name == "simple_nordic":
            render_poster(
                f"glcollective/output/themes/{name}.png",
                "Washington", "District of Columbia",
                "National Mall, Washington DC", v["bg"], name,
            )

    # --- Full quality poster mode ---
    if "--hq" in sys.argv:
        for name in [n for n in which if n != "--hq"]:
            if name not in VARIANTS:
                continue
            v = VARIANTS[name]
            settings = v["settings"] or _build_settings(v["bg"], v["parks"])
            # Re-render at 300 DPI / 16x20
            DPI = 300
            SIZE = "16x20"
            render(f"{name}_hq", SIMPLE_STREETS, settings, v["bg"])
            render_poster(
                f"glcollective/output/themes/{name}_hq.png",
                "Washington", "District of Columbia",
                "National Mall, Washington DC", v["bg"], f"{name}_hq",
            )
