"""Batch test: 5 DC map variations for Etsy product development."""

import copy
from prettymapp.settings import STYLES
from glcollective.render import render_map

ADDRESS = "National Mall, Washington DC"
SIZE = "16x20"
RADIUS = 5000

# Shared settings for clean Etsy-style output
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
    bg_color="#FFFFFF",
    credits=False,
)


def run_1_baseline():
    """Run 1: Clean Peach baseline — no hatching, no text, white bg."""
    # Use Peach but strip hatching for cleaner look
    settings = copy.deepcopy(STYLES["Peach"])
    for lc in settings.values():
        lc.pop("hatch", None)
        lc.pop("hatch_c", None)

    # Temporarily inject custom settings by adding to STYLES
    STYLES["_test_r1"] = settings
    try:
        render_map(
            **COMMON,
            theme="_test_r1",
            output_path="glcollective/output/dc_run1_peach_clean.png",
        )
    finally:
        del STYLES["_test_r1"]


def run_2_cream_streets():
    """Run 2: Peach with light cream streets instead of dark."""
    settings = copy.deepcopy(STYLES["Peach"])
    for lc in settings.values():
        lc.pop("hatch", None)
        lc.pop("hatch_c", None)
    settings["streets"]["fc"] = "#F0EBD8"  # cream streets
    settings["other"]["fc"] = "#F0EBD8"

    STYLES["_test_r2"] = settings
    try:
        render_map(
            **COMMON,
            theme="_test_r2",
            output_path="glcollective/output/dc_run2_cream_streets.png",
        )
    finally:
        del STYLES["_test_r2"]


def run_3_warm_palette():
    """Run 3: Warm orange/gold/teal — inspired by the Etsy reference."""
    settings = {
        "urban": {
            "cmap": ["#E8722A", "#D4A03C", "#2A9D8F"],
            "ec": "#3D3D3D",
            "lw": 0.3,
            "zorder": 4,
        },
        "water": {
            "fc": "#D6E5E3",
            "ec": "#B8CEC9",
            "lw": 0.5,
            "zorder": 1,
        },
        "grassland": {
            "fc": "#A8C69F",
            "ec": "#3D3D3D",
            "lw": 0.3,
            "zorder": 2,
        },
        "woodland": {
            "fc": "#7BAE6E",
            "ec": "#3D3D3D",
            "lw": 0.3,
            "zorder": 2,
        },
        "streets": {
            "fc": "#F0EBD8",
            "zorder": 3,
        },
        "other": {
            "fc": "#E8E0D0",
            "ec": "#3D3D3D",
            "lw": 0.3,
            "zorder": 3,
        },
    }

    STYLES["_test_r3"] = settings
    try:
        render_map(
            **COMMON,
            theme="_test_r3",
            output_path="glcollective/output/dc_run3_warm_palette.png",
        )
    finally:
        del STYLES["_test_r3"]


def run_4_earth_tones():
    """Run 4: Muted earth — terracotta/sage/charcoal buildings."""
    settings = {
        "urban": {
            "cmap": ["#C17A56", "#8B9E7E", "#4A4A4A"],
            "ec": "#2C2C2C",
            "lw": 0.3,
            "zorder": 4,
        },
        "water": {
            "fc": "#C4D7D1",
            "ec": "#A8BCB5",
            "lw": 0.5,
            "zorder": 1,
        },
        "grassland": {
            "fc": "#B5C9A8",
            "ec": "#2C2C2C",
            "lw": 0.3,
            "zorder": 2,
        },
        "woodland": {
            "fc": "#8AAE7B",
            "ec": "#2C2C2C",
            "lw": 0.3,
            "zorder": 2,
        },
        "streets": {
            "fc": "#EDE8DF",
            "zorder": 3,
        },
        "other": {
            "fc": "#DDD5C8",
            "ec": "#2C2C2C",
            "lw": 0.3,
            "zorder": 3,
        },
    }

    STYLES["_test_r4"] = settings
    try:
        render_map(
            **COMMON,
            theme="_test_r4",
            output_path="glcollective/output/dc_run4_earth_tones.png",
        )
    finally:
        del STYLES["_test_r4"]


if __name__ == "__main__":
    import sys

    runs = {
        "1": ("Baseline Peach (clean)", run_1_baseline),
        "2": ("Cream streets", run_2_cream_streets),
        "3": ("Warm orange/gold/teal", run_3_warm_palette),
        "4": ("Earth tones", run_4_earth_tones),
    }

    which = sys.argv[1:] if len(sys.argv) > 1 else runs.keys()

    for key in which:
        name, fn = runs[key]
        print(f"\n{'='*60}")
        print(f"RUN {key}: {name}")
        print(f"{'='*60}")
        fn()
        print(f"Run {key} complete.\n")
