"""Batch 2: 10 more DC style variations — monochromatic + color combos."""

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
    "5": {
        "name": "Mono Navy",
        "bg_color": "#F0F4F8",
        "settings": {
            "urban": {"cmap": ["#1B3A5C", "#2C5F8A", "#4A7FB5"], "ec": "#0D1F33", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#C5D5E4", "ec": "#A3B8CC", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#D4DEE8", "ec": "#1B3A5C", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#B8C8D8", "ec": "#1B3A5C", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#E8EDF2", "zorder": 3},
            "other": {"fc": "#DDE4EB", "ec": "#1B3A5C", "lw": 0.2, "zorder": 3},
        },
    },
    "6": {
        "name": "Mono Charcoal",
        "bg_color": "#F5F5F0",
        "settings": {
            "urban": {"cmap": ["#2D2D2D", "#4A4A4A", "#6B6B6B"], "ec": "#1A1A1A", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#D0D0D0", "ec": "#B8B8B8", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#DCDCDC", "ec": "#3D3D3D", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#C8C8C8", "ec": "#3D3D3D", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#ECECEC", "zorder": 3},
            "other": {"fc": "#E0E0E0", "ec": "#3D3D3D", "lw": 0.2, "zorder": 3},
        },
    },
    "7": {
        "name": "Sunset",
        "bg_color": "#FFF8F0",
        "settings": {
            "urban": {"cmap": ["#E85D4A", "#F2A65A", "#C44569"], "ec": "#3D2028", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#E8D5C4", "ec": "#D4B8A0", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#F0DCC8", "ec": "#3D2028", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#E2C8AE", "ec": "#3D2028", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#FAF0E6", "zorder": 3},
            "other": {"fc": "#F0E0D0", "ec": "#3D2028", "lw": 0.2, "zorder": 3},
        },
    },
    "8": {
        "name": "Ocean Breeze",
        "bg_color": "#FAFAF5",
        "settings": {
            "urban": {"cmap": ["#1A7A6D", "#F4A261", "#264653"], "ec": "#1A332E", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#BFD7D4", "ec": "#9CBEB8", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#D5E5D0", "ec": "#264653", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#A8CFC0", "ec": "#264653", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#EDE8D8", "zorder": 3},
            "other": {"fc": "#E0DDD0", "ec": "#264653", "lw": 0.2, "zorder": 3},
        },
    },
    "9": {
        "name": "Deep Forest",
        "bg_color": "#F5F2ED",
        "settings": {
            "urban": {"cmap": ["#2D5016", "#5C3A1E", "#8B6914"], "ec": "#1A2E0A", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#C4D4BC", "ec": "#A0B898", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#D0DFC6", "ec": "#2D5016", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#A8C494", "ec": "#2D5016", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#EAE6DF", "zorder": 3},
            "other": {"fc": "#DDD8CE", "ec": "#2D5016", "lw": 0.2, "zorder": 3},
        },
    },
    "10": {
        "name": "Coral Pop",
        "bg_color": "#FFFBF7",
        "settings": {
            "urban": {"cmap": ["#FF6B6B", "#EE9B00", "#FFB4A2"], "ec": "#4A2C2A", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#D4EBE8", "ec": "#B0D4CF", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#E0EDD5", "ec": "#4A2C2A", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#C2D9AF", "ec": "#4A2C2A", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#F5EDE5", "zorder": 3},
            "other": {"fc": "#EDE5DA", "ec": "#4A2C2A", "lw": 0.2, "zorder": 3},
        },
    },
    "11": {
        "name": "Midnight Gold",
        "bg_color": "#0F1923",
        "settings": {
            "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "#F0E6C8", "lw": 0.2, "zorder": 4},
            "water": {"fc": "#1A2A3A", "ec": "#2A3A4A", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#1C2E1F", "ec": "#D4A843", "lw": 0.1, "zorder": 2},
            "woodland": {"fc": "#1A2818", "ec": "#D4A843", "lw": 0.1, "zorder": 2},
            "streets": {"fc": "#2A3A4A", "zorder": 3},
            "other": {"fc": "#1A2530", "ec": "#D4A843", "lw": 0.1, "zorder": 3},
        },
    },
    "12": {
        "name": "Pastel Dream",
        "bg_color": "#FEFCFA",
        "settings": {
            "urban": {"cmap": ["#9DB5C4", "#C4A882", "#D4A0A0"], "ec": "#6B7B8A", "lw": 0.2, "zorder": 4},
            "water": {"fc": "#DAE6ED", "ec": "#C4D4DE", "lw": 0.4, "zorder": 1},
            "grassland": {"fc": "#D4E2D0", "ec": "#8A9A8A", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#BCD4B4", "ec": "#8A9A8A", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#F0ECE6", "zorder": 3},
            "other": {"fc": "#E8E2D8", "ec": "#8A9A8A", "lw": 0.2, "zorder": 3},
        },
    },
    "13": {
        "name": "Bold Primary",
        "bg_color": "#FAFAFA",
        "settings": {
            "urban": {"cmap": ["#D64045", "#1B75BB", "#F4B942"], "ec": "#1A1A1A", "lw": 0.3, "zorder": 4},
            "water": {"fc": "#D8E8F0", "ec": "#B0C8D8", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#C8DCC0", "ec": "#1A1A1A", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#88B878", "ec": "#1A1A1A", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#EDEDED", "zorder": 3},
            "other": {"fc": "#E0E0E0", "ec": "#1A1A1A", "lw": 0.2, "zorder": 3},
        },
    },
    "14": {
        "name": "Noir Cream",
        "bg_color": "#FAF6EF",
        "settings": {
            "urban": {"cmap": ["#1A1A1A", "#2C2C2C", "#3E3E3E"], "ec": "#0A0A0A", "lw": 0.2, "zorder": 4},
            "water": {"fc": "#D8D0C4", "ec": "#C0B8AC", "lw": 0.5, "zorder": 1},
            "grassland": {"fc": "#E0DAD0", "ec": "#2C2C2C", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#CCC4B8", "ec": "#2C2C2C", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#EDE8E0", "zorder": 3},
            "other": {"fc": "#E4DED5", "ec": "#2C2C2C", "lw": 0.2, "zorder": 3},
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
