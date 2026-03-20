"""Locked-down favorite themes — approved designs ready for production.

DO NOT MODIFY these without explicit approval. These are finalized themes
that have been visually reviewed and approved for Etsy listings.

For experimental themes, use themes.py instead.
"""

# =============================================================================
# SIMPLE STREETS — reduced road widths for clean mono style
# =============================================================================
SIMPLE_STREETS: dict[str, float] = {
    "motorway": 3,
    "trunk": 3,
    "primary": 2.5,
    "primary_link": 2.5,
    "motorway_link": 2,
    "secondary": 2,
    "secondary_link": 2,
    "tertiary": 1.5,
    "tertiary_link": 1.0,
    "cycleway": 0,
    "residential": 0.5,
    "service": 0,
    "unclassified": 0,
    "pedestrian": 0,
    "footway": 0,
}


# =============================================================================
# FAVORITE: Simple Nordic
# Approved: 2026-03-17
# Style: Steel blue bg, green parks, white streets & water
# Works with both full-bleed and white-margin poster layouts
# =============================================================================
SIMPLE_NORDIC = {
    "name": "Simple Nordic",
    "bg_color": "#3A5A78",
    "streets": SIMPLE_STREETS,
    "draw_settings": {
        "urban": {"cmap": ["#3A5A78"], "ec": "none", "lw": 0, "zorder": 1},
        "water": {"fc": "#FFFFFF", "ec": "none", "lw": 0, "zorder": 2},
        "grassland": {"fc": "#4A7A6A", "ec": "none", "lw": 0, "zorder": 2},
        "woodland": {"fc": "#4A7A6A", "ec": "none", "lw": 0, "zorder": 2},
        "streets": {"fc": "#FFFFFF", "zorder": 5},
        "other": {"fc": "#3A5A78", "ec": "none", "lw": 0, "zorder": 1},
    },
    "use_preprocessing": True,
    "landuse_colors": None,
}


# =============================================================================
# FAVORITE: Warm V3A
# Approved: 2026-03-18
# Style: Warm sand bg, landuse blocks (orange/gold/green), dotted blue water,
#        dark gray streets, no buildings, railways removed
# Notes: Drop urban+other from dataframe before rendering. Remove railways.
#        Do NOT inject waterways (causes line artifacts).
# =============================================================================
WARM_V3A = {
    "name": "Warm V3A",
    "bg_color": "#F0E8D8",
    "streets": SIMPLE_STREETS,
    "draw_settings": {
        "water": {
            "fc": "#a1e3ff", "ec": "#6A9AAA", "lw": 0.01,
            "zorder": 1, "hatch": "ooo...",
        },
        "grassland": {"fc": "#7BAE6E", "ec": "none", "lw": 0, "zorder": 2},
        "woodland": {"fc": "#5C8A52", "ec": "none", "lw": 0, "zorder": 2},
        "streets": {"fc": "#4A4A4A", "zorder": 5},
    },
    "landuse_colors": ["#E8722A", "#D4A03C", "#7B9E6B"],
    "use_preprocessing": False,  # skip waterway injection
    "remove_railways": True,
    "drop_layers": ["urban", "other"],
}


# =============================================================================
# FAVORITE: Florence Style
# Approved: 2026-03-19
# Style: City block mosaic via polygonize() on street network.
#        Random palette color per block + landuse overlay + cream water/streets.
# Renderer: glcollective/florence_style.py (NOT prettymapp — uses osmnx directly)
# Poster: glcollective/compose_florence.py
# Font: Switzer Bold
# =============================================================================
FLORENCE = {
    "name": "Florence",
    "palette_name": "florence",
    "palette": [
        "#E8760A",  # burnt orange
        "#F5A623",  # amber/yellow
        "#F4A68C",  # salmon/peach
        "#4ECDC4",  # teal (contrast)
        "#2C3E50",  # dark charcoal
        "#BDC3C7",  # silver/grey
        "#7A9E6B",  # olive green
        "#C0392B",  # deep red
        "#D4752A",  # copper
        "#4A6A5A",  # dark sage
    ],
    "bg_color": "#E8760A",       # dominant palette color for edge fill
    "water_color": "#F0EBE1",    # cream
    "street_color": "#F0EBE1",   # cream (matches water)
    "poster_bg": "#F0EBE1",      # cream poster background
    "text_color": "#2C3E50",     # dark charcoal
    "font_path": "C:/Users/kimme/Downloads/Switzer_Complete/Switzer_Complete/Fonts/WEB/fonts/Switzer-Bold.ttf",
    "font_state_path": "C:/Users/kimme/Downloads/Switzer_Complete/Switzer_Complete/Fonts/WEB/fonts/Switzer-Bold.ttf",
}


# =============================================================================
# Registry of all favorites — import this for batch operations
# =============================================================================
FAVORITES: dict[str, dict] = {
    "simple_nordic": SIMPLE_NORDIC,
    "warm_v3a": WARM_V3A,
    "florence": FLORENCE,
}
