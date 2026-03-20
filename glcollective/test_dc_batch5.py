"""Batch 5: Clean abstract style — no dots, no outlines, white roads."""

from prettymapp.settings import STYLES
from glcollective.render import render_map

ADDRESS = "National Mall, Washington DC"
SIZE = "16x20"
RADIUS = 5000

COMMON = dict(
    address=ADDRESS,
    size=SIZE,
    radius=RADIUS,
    shape="rectangle",
    dpi=300,
    name_on=False,
    contour_width=0,
    bg_shape=None,  # NO hatched background — clean solid fill
    bg_buffer=0,
    credits=False,
)

VARIATIONS = {
    "23": {
        "name": "Atlas Warm",
        "bg_color": "#F5F0E6",
        "settings": {
            "urban": {"cmap": ["#E8722A", "#D4A03C", "#2A9D8F"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#F5F0E6", "ec": "none", "lw": 0, "zorder": 1},  # water = bg color (cream)
            "grassland": {"fc": "#2A9D8F", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5C7A5A", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 3},  # cream roads
            "other": {"fc": "#C8B89A", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "24": {
        "name": "Atlas Full Color",
        "bg_color": "#F5F0E6",
        "settings": {
            "urban": {"cmap": ["#E07A3A", "#4A4A4A", "#2A9D8F"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#F5F0E6", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#E8A84C", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#6B9E6B", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F5F0E6", "zorder": 3},
            "other": {"fc": "#D4856A", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "25": {
        "name": "Atlas Midnight Clean",
        "bg_color": "#0F1923",
        "settings": {
            "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#0F1923", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#1C2E1F", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#1A2818", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#E8E0D0", "zorder": 3},
            "other": {"fc": "#1A2530", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
}


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] if len(sys.argv) > 1 else VARIATIONS.keys()
    for key in which:
        v = VARIATIONS[key]
        name = v["name"]
        slug = name.lower().replace(" ", "_")
        print(f"\n{'='*60}\nRUN {key}: {name}\n{'='*60}")
        STYLES[f"_test_r{key}"] = v["settings"]
        try:
            render_map(**COMMON, theme=f"_test_r{key}", bg_color=v["bg_color"],
                       output_path=f"glcollective/output/dc_run{key}_{slug}.png")
        finally:
            del STYLES[f"_test_r{key}"]
        print(f"Run {key} complete.\n")
