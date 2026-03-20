"""Batch 4: Detail level experiments + white roads on Midnight Gold."""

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
    "18": {
        "name": "Midnight Gold White Roads",
        "bg_color": "#0F1923",
        "settings": {
            "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "#F0E6C8", "lw": 0.2, "zorder": 4},
            "water": {
                "fc": "#1A2A3A", "ec": "#2A3A4A", "lw": 0.5, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#0D1A28",
            },
            "grassland": {"fc": "#1C2E1F", "ec": "#D4A843", "lw": 0.1, "zorder": 2},
            "woodland": {"fc": "#1A2818", "ec": "#D4A843", "lw": 0.1, "zorder": 2},
            "streets": {"fc": "#E8E0D0", "zorder": 3},
            "other": {"fc": "#1A2530", "ec": "#D4A843", "lw": 0.1, "zorder": 3},
        },
    },
    "19": {
        "name": "Midnight Gold No Outlines",
        "bg_color": "#0F1923",
        "settings": {
            # No ec on buildings — adjacent same-color buildings merge into solid blocks
            "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {
                "fc": "#1A2A3A", "ec": "#2A3A4A", "lw": 0.5, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#0D1A28",
            },
            "grassland": {"fc": "#1C2E1F", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#1A2818", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#E8E0D0", "zorder": 3},
            "other": {"fc": "#1A2530", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "20": {
        "name": "Midnight Gold Thin Outlines",
        "bg_color": "#0F1923",
        "settings": {
            # Very thin outline in similar color — subtle separation but blocks still merge
            "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "#0F1923", "lw": 0.05, "zorder": 4},
            "water": {
                "fc": "#1A2A3A", "ec": "#2A3A4A", "lw": 0.5, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#0D1A28",
            },
            "grassland": {"fc": "#1C2E1F", "ec": "#0F1923", "lw": 0.05, "zorder": 2},
            "woodland": {"fc": "#1A2818", "ec": "#0F1923", "lw": 0.05, "zorder": 2},
            "streets": {"fc": "#E8E0D0", "zorder": 3},
            "other": {"fc": "#1A2530", "ec": "#0F1923", "lw": 0.05, "zorder": 3},
        },
    },
    "21": {
        "name": "Peach Hatched Water No Outlines",
        "bg_color": "#FFFFFF",
        "settings": {
            "urban": {"cmap": ["#FFC857", "#E9724C", "#C5283D"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {
                "fc": "#a1e3ff", "ec": "#85c9e6", "lw": 1, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#2F3737",
            },
            "grassland": {"fc": "#D0F1BF", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#64B96A", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#2F3737", "zorder": 3},
            "other": {"fc": "#F2F4CB", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "22": {
        "name": "Peach Hatched Water Thin Outlines",
        "bg_color": "#FFFFFF",
        "settings": {
            # Outline matches bg so buildings separate subtly
            "urban": {"cmap": ["#FFC857", "#E9724C", "#C5283D"], "ec": "#FFFFFF", "lw": 0.1, "zorder": 4},
            "water": {
                "fc": "#a1e3ff", "ec": "#85c9e6", "lw": 1, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#2F3737",
            },
            "grassland": {"fc": "#D0F1BF", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
            "woodland": {"fc": "#64B96A", "ec": "#FFFFFF", "lw": 0.1, "zorder": 2},
            "streets": {"fc": "#2F3737", "zorder": 3},
            "other": {"fc": "#F2F4CB", "ec": "#FFFFFF", "lw": 0.1, "zorder": 3},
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
