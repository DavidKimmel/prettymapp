"""Re-render New York Peach Blocks with railway removal + waterway fix."""

import copy
from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
from prettymapp.settings import STYLES

from glcollective.scaling import scaled_street_widths, scale_draw_settings
from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.landuse import inject_landuse_blocks
from glcollective.preprocessing import preprocess

from pathlib import Path

ADDRESS = "Midtown Manhattan, New York"
SIZE = "16x20"
RADIUS = 5000
DPI = 300
ps = PRINT_SIZES[SIZE]
fig_scale = get_fig_scale(SIZE)

PEACH_BLOCKS = {
    "urban": {"cmap": ["#FFC857", "#E9724C", "#C5283D"], "ec": "#FFFFFF", "lw": 0.1, "zorder": 4},
    "water": {
        "fc": "#a1e3ff", "ec": "#a1e3ff", "lw": 0.5, "zorder": 1,
        "hatch": "ooo...", "hatch_c": "#85c9e6",
    },
    "grassland": {"fc": "#D0F1BF", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
    "woodland": {"fc": "#64B96A", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
    "streets": {"fc": "#2F3737", "zorder": 5},
    "other": {"fc": "#F2F4CB", "ec": "#FFFFFF", "lw": 0.1, "zorder": 3},
}
LANDUSE_COLORS = ["#FFC857", "#E9724C", "#C5283D"]

print("Geocoding...")
aoi = get_aoi(address=ADDRESS, radius=RADIUS, rectangular=True)
aoi_bounds = list(aoi.bounds)

print("Fetching OSM data...")
df = get_osm_geometries(aoi=aoi)
print(f"  {len(df)} base geometries")

print("Preprocessing (remove railways, inject waterways)...")
df = preprocess(df, aoi, keep_railways=False)
print(f"  {len(df)} after preprocessing")

print("Fetching landuse blocks...")
df, landuse_draw = inject_landuse_blocks(df, aoi, LANDUSE_COLORS)
print(f"  {len(df)} total geometries")

settings = copy.deepcopy(PEACH_BLOCKS)
if landuse_draw:
    settings["landuse_block"] = landuse_draw

with scaled_street_widths(RADIUS, fig_scale) as zoom:
    scaled = scale_draw_settings(settings, zoom)
    plot = Plot(
        df=df, aoi_bounds=aoi_bounds, draw_settings=scaled,
        shape="rectangle", name_on=False, contour_width=0,
        bg_shape=None, bg_buffer=0, bg_color="#FFFFFF", credits=False,
    )
    plot.fig.set_dpi(DPI)
    plot.fig.set_size_inches(ps["width_in"], ps["height_in"])
    fig = plot.plot_all()

out = Path("glcollective/output/new_york_peach_blocks_fixed.png")
fig.savefig(str(out), dpi=DPI, bbox_inches="tight", pad_inches=0, facecolor="#FFFFFF")
print(f"Done. {out.stat().st_size / 1024 / 1024:.1f} MB")
