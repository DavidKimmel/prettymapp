"""Batch theme tester — renders all themes from themes.py one at a time.

Designed for fast iteration: low DPI, small size, cached OSM data, gc between renders.

Usage:
    python -m glcollective.test_theme_collection                      # all themes
    python -m glcollective.test_theme_collection mono_burgundy noir   # specific themes
    python -m glcollective.test_theme_collection --category textured  # one category
"""

import copy
import gc
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt

from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot

from glcollective.landuse import inject_landuse_blocks
from glcollective.preprocessing import preprocess
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.scaling import scale_draw_settings, scaled_street_widths
from glcollective.themes import THEMES

# --- Fast iteration settings ---
ADDRESS = "National Mall, Washington DC"
RADIUS = 5000
DPI = 100
SIZE = "8x10"
OUTPUT_DIR = Path("glcollective/output/themes")


def load_base_data():
    """Fetch OSM data once (cached by osmnx). Returns (aoi, aoi_bounds, df_raw)."""
    print(f"Loading base data: {ADDRESS} (radius={RADIUS}m)...")
    aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
    aoi_bounds = list(aoi.bounds)
    df = get_osm_geometries(aoi=aoi)
    print(f"  {len(df)} geometries loaded (from cache if available)")
    return aoi, aoi_bounds, df


def render_theme(
    theme_key: str,
    aoi,
    aoi_bounds: list[float],
    df_raw,
) -> Path:
    """Render one theme, save to OUTPUT_DIR, clean up memory."""
    config = THEMES[theme_key]
    ps = PRINT_SIZES[SIZE]
    fig_scale = get_fig_scale(SIZE)

    print(f"\n[{config['category']}] {config['name']} ({theme_key})")

    # Fresh copy — preprocess and landuse mutate the dataframe
    df = df_raw.copy()

    if config["use_preprocessing"]:
        df = preprocess(df, aoi, keep_railways=False)

    settings = copy.deepcopy(config["draw_settings"])

    if config["landuse_colors"]:
        df, landuse_draw = inject_landuse_blocks(df, aoi, config["landuse_colors"])
        if landuse_draw:
            settings["landuse_block"] = landuse_draw

    bg_color = config["bg_color"]

    with scaled_street_widths(RADIUS, fig_scale) as zoom:
        scaled = scale_draw_settings(settings, zoom)
        plot = Plot(
            df=df,
            aoi_bounds=aoi_bounds,
            draw_settings=scaled,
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

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / f"{theme_key}.png"
    fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor=bg_color)
    size_mb = out.stat().st_size / 1024 / 1024
    print(f"  Saved: {out} ({size_mb:.1f} MB)")

    # Clean up to prevent RAM accumulation
    plt.close(fig)
    del plot, fig, df, scaled, settings
    gc.collect()

    return out


def main() -> None:
    args = sys.argv[1:]

    # Parse --category flag
    category_filter: str | None = None
    theme_filter: list[str] = []

    i = 0
    while i < len(args):
        if args[i] == "--category" and i + 1 < len(args):
            category_filter = args[i + 1]
            i += 2
        else:
            theme_filter.append(args[i])
            i += 1

    # Determine which themes to render
    if category_filter:
        keys = [k for k, v in THEMES.items() if v["category"] == category_filter]
        if not keys:
            valid = sorted(set(v["category"] for v in THEMES.values()))
            print(f"Unknown category '{category_filter}'. Valid: {valid}")
            sys.exit(1)
    elif theme_filter:
        keys = []
        for k in theme_filter:
            if k not in THEMES:
                print(f"Unknown theme '{k}'. Valid: {sorted(THEMES.keys())}")
                sys.exit(1)
            keys.append(k)
    else:
        keys = list(THEMES.keys())

    print(f"Rendering {len(keys)} theme(s) at {DPI} DPI / {SIZE}...")
    print(f"Themes: {', '.join(keys)}\n")

    # Load OSM data once
    aoi, aoi_bounds, df_raw = load_base_data()

    # Render each theme sequentially
    t0 = time.time()
    results: list[tuple[str, Path]] = []

    for theme_key in keys:
        t1 = time.time()
        out = render_theme(theme_key, aoi, aoi_bounds, df_raw)
        elapsed = time.time() - t1
        print(f"  Render time: {elapsed:.1f}s")
        results.append((theme_key, out))

    total = time.time() - t0
    print(f"\n{'=' * 60}")
    print(f"Done! {len(results)} themes rendered in {total:.0f}s")
    print(f"Output: {OUTPUT_DIR}/")
    for name, path in results:
        print(f"  {name}: {path.name}")


if __name__ == "__main__":
    main()
