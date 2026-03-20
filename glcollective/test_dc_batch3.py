"""Batch 3: Tweaked variations based on user feedback."""

import copy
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
    bg_shape="rectangle",
    bg_buffer=0,
    credits=False,
)

VARIATIONS = {
    "15": {
        "name": "Bold Primary Hatched Greens",
        "bg_color": "#FAFAFA",
        "settings": {
            "urban": {"cmap": ["#D64045", "#1B75BB", "#F4B942"], "ec": "#1A1A1A", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#D8E8F0", "ec": "#B0C8D8", "lw": 0.5, "zorder": 1},
            "grassland": {
                "fc": "#C8DCC0", "ec": "#1A1A1A", "lw": 0.2, "zorder": 2,
                "hatch": "ooo...", "hatch_c": "#A8C498",
            },
            "woodland": {
                "fc": "#88B878", "ec": "#1A1A1A", "lw": 0.2, "zorder": 2,
                "hatch": "ooo...", "hatch_c": "#6A9A5A",
            },
            "streets": {"fc": "#EDEDED", "zorder": 3},
            "other": {"fc": "#E0E0E0", "ec": "#1A1A1A", "lw": 0.2, "zorder": 3},
        },
    },
    "16": {
        "name": "Midnight Gold Hatched Water",
        "bg_color": "#0F1923",
        "settings": {
            "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "#F0E6C8", "lw": 0.2, "zorder": 4},
            "water": {
                "fc": "#1A2A3A", "ec": "#2A3A4A", "lw": 0.5, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#0D1A28",
            },
            "grassland": {"fc": "#1C2E1F", "ec": "#D4A843", "lw": 0.1, "zorder": 2},
            "woodland": {"fc": "#1A2818", "ec": "#D4A843", "lw": 0.1, "zorder": 2},
            "streets": {"fc": "#2A3A4A", "zorder": 3},
            "other": {"fc": "#1A2530", "ec": "#D4A843", "lw": 0.1, "zorder": 3},
        },
    },
    "17": {
        "name": "Peach Clean Hatched Water",
        "bg_color": "#FFFFFF",
        "settings": {
            "urban": {
                "cmap": ["#FFC857", "#E9724C", "#C5283D"],
                "ec": "#2F3737", "lw": 0.5, "zorder": 4,
            },
            "water": {
                "fc": "#a1e3ff", "ec": "#85c9e6", "lw": 1, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#2F3737",
            },
            "grassland": {"fc": "#D0F1BF", "ec": "#2F3737", "lw": 1, "zorder": 2},
            "woodland": {"fc": "#64B96A", "ec": "#2F3737", "lw": 1, "zorder": 2},
            "streets": {"fc": "#2F3737", "zorder": 3},
            "other": {"fc": "#F2F4CB", "ec": "#2F3737", "lw": 1, "zorder": 3},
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

        print(f"\n{'='*60}")
        print(f"RUN {key}: {name}")
        print(f"{'='*60}")

        STYLES[f"_test_r{key}"] = v["settings"]
        try:
            render_map(
                **COMMON,
                theme=f"_test_r{key}",
                bg_color=v["bg_color"],
                output_path=f"glcollective/output/dc_run{key}_{slug}.png",
            )
        finally:
            del STYLES[f"_test_r{key}"]

        print(f"Run {key} complete.\n")
