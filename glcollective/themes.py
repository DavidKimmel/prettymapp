"""Central theme registry for GLcollective map prints.

18 themes across 4 categories:
- Monochromatic (8): single-hue, clean modern look
- Textured Signature (3): hatching/outlines, our differentiator
- Bold Abstract (4): landuse blocks, non-competitor palettes
- Dark Premium (3): night-map aesthetic
"""

from typing import TypedDict


class ThemeConfig(TypedDict):
    name: str
    category: str  # monochromatic | textured | bold_abstract | dark_premium
    bg_color: str
    draw_settings: dict[str, dict]
    landuse_colors: list[str] | None
    use_preprocessing: bool


def _mono_theme(
    name: str,
    shades: list[str],
    streets_fc: str,
    grassland_fc: str,
    woodland_fc: str,
    other_fc: str,
) -> ThemeConfig:
    """Build a monochromatic theme from 3 shades of one hue."""
    return {
        "name": name,
        "category": "monochromatic",
        "bg_color": "#FFFFFF",
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": shades, "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#FFFFFF", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": grassland_fc, "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": woodland_fc, "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": streets_fc, "zorder": 3},
            "other": {"fc": other_fc, "ec": "none", "lw": 0, "zorder": 3},
        },
    }


def _mono_simple_theme(
    name: str,
    bg: str,
    parks: str,
    streets: str = "#FFFFFF",
    water: str = "#FFFFFF",
) -> ThemeConfig:
    """Build a simplified monochromatic theme — street network art.

    No individual buildings. Solid color bg, white streets/water, parks as subtle shade.
    The city's texture comes from the road network only.
    """
    return {
        "name": name,
        "category": "mono_simple",
        "bg_color": bg,
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": [bg], "ec": "none", "lw": 0, "zorder": 1},
            "water": {"fc": water, "ec": "none", "lw": 0, "zorder": 2},
            "grassland": {"fc": parks, "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": parks, "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": streets, "zorder": 5},
            "other": {"fc": bg, "ec": "none", "lw": 0, "zorder": 1},
        },
    }


THEMES: dict[str, ThemeConfig] = {
    # =========================================================================
    # A0. MONO SIMPLE SERIES — street network art, minimal layers
    # =========================================================================
    "simple_navy": _mono_simple_theme(
        name="Simple Navy",
        bg="#1B2A4A",
        parks="#152240",
    ),
    "simple_burgundy": _mono_simple_theme(
        name="Simple Burgundy",
        bg="#6B1D3A",
        parks="#5A1530",
    ),
    "simple_forest": _mono_simple_theme(
        name="Simple Forest",
        bg="#1A3C27",
        parks="#123020",
    ),
    "simple_slate": _mono_simple_theme(
        name="Simple Slate",
        bg="#3A3F47",
        parks="#30343C",
    ),
    "simple_terracotta": _mono_simple_theme(
        name="Simple Terracotta",
        bg="#8B4A2B",
        parks="#7A3E22",
    ),
    "simple_indigo": _mono_simple_theme(
        name="Simple Indigo",
        bg="#312466",
        parks="#281C56",
    ),
    "simple_dusty_rose": _mono_simple_theme(
        name="Simple Dusty Rose",
        bg="#9E6B7B",
        parks="#8E5E6E",
    ),
    "simple_sage": _mono_simple_theme(
        name="Simple Sage",
        bg="#5A6B58",
        parks="#4E5E4C",
    ),

    # =========================================================================
    # A. MONOCHROMATIC SERIES — clean, modern, one-hue
    # =========================================================================
    "mono_burgundy": _mono_theme(
        name="Mono Burgundy",
        shades=["#6B1D3A", "#8C2F50", "#A34466"],
        streets_fc="#E8D5DC",
        grassland_fc="#C4899A",
        woodland_fc="#A34466",
        other_fc="#F0E4E8",
    ),
    "mono_navy": _mono_theme(
        name="Mono Navy",
        shades=["#1B2A4A", "#2C4068", "#3D5A80"],
        streets_fc="#D5DCE8",
        grassland_fc="#7A92B5",
        woodland_fc="#3D5A80",
        other_fc="#E8ECF2",
    ),
    "mono_forest": _mono_theme(
        name="Mono Forest",
        shades=["#1A3C27", "#2D5A3E", "#3F7A55"],
        streets_fc="#D5E4DB",
        grassland_fc="#6AAA80",
        woodland_fc="#3F7A55",
        other_fc="#E4F0EA",
    ),
    "mono_slate": _mono_theme(
        name="Mono Slate",
        shades=["#3A3F47", "#555D68", "#6E7885"],
        streets_fc="#DCDEE2",
        grassland_fc="#9AA2AD",
        woodland_fc="#6E7885",
        other_fc="#ECEDF0",
    ),
    "mono_dusty_rose": _mono_theme(
        name="Mono Dusty Rose",
        shades=["#9E6B7B", "#B5889A", "#C8A0B0"],
        streets_fc="#ECDFE5",
        grassland_fc="#D4B5C2",
        woodland_fc="#B5889A",
        other_fc="#F4ECF0",
    ),
    "mono_terracotta": _mono_theme(
        name="Mono Terracotta",
        shades=["#8B4A2B", "#A86240", "#C07A55"],
        streets_fc="#E8DCD4",
        grassland_fc="#CDA08A",
        woodland_fc="#A86240",
        other_fc="#F2EAE4",
    ),
    "mono_indigo": _mono_theme(
        name="Mono Indigo",
        shades=["#312466", "#4A3A8A", "#6350AA"],
        streets_fc="#DDD8EC",
        grassland_fc="#8E80BF",
        woodland_fc="#6350AA",
        other_fc="#ECEAF4",
    ),
    "mono_sage": _mono_theme(
        name="Mono Sage",
        shades=["#5A6B58", "#748570", "#8EA088"],
        streets_fc="#DDE2DC",
        grassland_fc="#A8B8A5",
        woodland_fc="#8EA088",
        other_fc="#ECF0EC",
    ),

    # =========================================================================
    # B. TEXTURED SIGNATURE SERIES — hatching/outlines, our differentiator
    # =========================================================================
    "copper_ink": {
        "name": "Copper & Ink",
        "category": "textured",
        "bg_color": "#1A1A1A",
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {
                "cmap": ["#2A2A2A", "#333333", "#3D3D3D"],
                "ec": "#C87533", "lw": 0.3, "zorder": 4,
            },
            "water": {
                "fc": "#0D1117", "ec": "#C87533", "lw": 0.5, "zorder": 1,
                "hatch": "ooo...", "hatch_c": "#C87533",
            },
            "grassland": {"fc": "#1E2D1E", "ec": "#C87533", "lw": 0.2, "zorder": 2},
            "woodland": {"fc": "#162416", "ec": "#C87533", "lw": 0.2, "zorder": 2},
            "streets": {"fc": "#C87533", "zorder": 3},
            "other": {"fc": "#1A1A1A", "ec": "#C87533", "lw": 0.15, "zorder": 3},
        },
    },
    "blueprint": {
        "name": "Blueprint",
        "category": "textured",
        "bg_color": "#1A2744",
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {
                "cmap": ["#E8E4DA", "#D8D2C6", "#C8C0B2"],
                "ec": "#8AACCF", "lw": 0.2, "zorder": 4,
            },
            "water": {
                "fc": "#142038", "ec": "#4A7AAA", "lw": 0.5, "zorder": 1,
                "hatch": "///...", "hatch_c": "#4A7AAA",
            },
            "grassland": {
                "fc": "#1E3454", "ec": "#4A7AAA", "lw": 0.3, "zorder": 2,
                "hatch": "xxx", "hatch_c": "#4A7AAA",
            },
            "woodland": {
                "fc": "#1A2E4A", "ec": "#4A7AAA", "lw": 0.3, "zorder": 2,
                "hatch": "xxx", "hatch_c": "#4A7AAA",
            },
            "streets": {"fc": "#4A7AAA", "zorder": 3},
            "other": {"fc": "#1E2E48", "ec": "#4A7AAA", "lw": 0.2, "zorder": 3},
        },
    },
    "woodblock": {
        "name": "Woodblock",
        "category": "textured",
        "bg_color": "#F0E6D0",
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {
                "cmap": ["#2A2018", "#3A2E22", "#4A3C2C"],
                "ec": "#1A1410", "lw": 0.4, "zorder": 4,
            },
            "water": {
                "fc": "#E8DCC4", "ec": "#8A7A60", "lw": 0.5, "zorder": 1,
                "hatch": "|||...", "hatch_c": "#8A7A60",
            },
            "grassland": {
                "fc": "#D8CCA8", "ec": "#6A5A40", "lw": 0.3, "zorder": 2,
                "hatch": "...", "hatch_c": "#6A5A40",
            },
            "woodland": {
                "fc": "#C8BA96", "ec": "#5A4A30", "lw": 0.3, "zorder": 2,
                "hatch": "...", "hatch_c": "#5A4A30",
            },
            "streets": {"fc": "#D4C8AA", "zorder": 3},
            "other": {"fc": "#E4D8BC", "ec": "#8A7A60", "lw": 0.2, "zorder": 3},
        },
    },

    # =========================================================================
    # C. BOLD ABSTRACT SERIES — landuse blocks, non-Atlas palettes
    # =========================================================================
    "jewel": {
        "name": "Jewel",
        "category": "bold_abstract",
        "bg_color": "#F5F0EA",
        "landuse_colors": ["#1A7A5C", "#2856A6", "#A62856"],
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": ["#1A7A5C", "#2856A6", "#8B2FC6"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#E4E8EC", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#3AAA7A", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#2A8A60", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F0ECE6", "zorder": 5},
            "other": {"fc": "#E8E2DA", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "nordic": {
        "name": "Nordic",
        "category": "bold_abstract",
        "bg_color": "#F2F4F6",
        "landuse_colors": ["#5B8BA8", "#8AACBE", "#A0B8C8"],
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": ["#4A7A98", "#6A96B0", "#8AB0C4"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#FFFFFF", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#9AB0A8", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#7A9890", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#E8ECF0", "zorder": 5},
            "other": {"fc": "#EAF0F0", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "desert_bloom": {
        "name": "Desert Bloom",
        "category": "bold_abstract",
        "bg_color": "#F4EDE2",
        "landuse_colors": ["#C4A06A", "#A8644A", "#5A8A5A"],
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": ["#C4A06A", "#A8644A", "#5A8A5A"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#B8D4E0", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#7AAA6A", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#5A8A50", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#F0E8DA", "zorder": 5},
            "other": {"fc": "#E8DED0", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "neon_noir": {
        "name": "Neon Noir",
        "category": "bold_abstract",
        "bg_color": "#0A0A0A",
        "landuse_colors": ["#00D4FF", "#FF2E8A", "#00FF8A"],
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": ["#00D4FF", "#FF2E8A", "#00FF8A"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#0A0A14", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#0A2A1A", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#0A200A", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#1A1A2A", "zorder": 5},
            "other": {"fc": "#0E0E14", "ec": "none", "lw": 0, "zorder": 3},
        },
    },

    # =========================================================================
    # D. DARK PREMIUM SERIES — night-map aesthetic
    # =========================================================================
    "midnight_gold": {
        "name": "Midnight Gold",
        "category": "dark_premium",
        "bg_color": "#0A0A0A",
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": ["#D4A843", "#B8860B", "#C9A84C"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#0F1923", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#1C2E1F", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#1A2818", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#E8E0D0", "zorder": 3},
            "other": {"fc": "#1A2530", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "city_lights": {
        "name": "City Lights",
        "category": "dark_premium",
        "bg_color": "#0C1425",
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": ["#F5E6C8", "#FFEAAA", "#FFF4D6"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#081020", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#0E1E2E", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#0A1822", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#2A3A55", "zorder": 3},
            "other": {"fc": "#10182A", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
    "noir": {
        "name": "Noir",
        "category": "dark_premium",
        "bg_color": "#0A0A0A",
        "landuse_colors": None,
        "use_preprocessing": True,
        "draw_settings": {
            "urban": {"cmap": ["#FFFFFF", "#E0E0E0", "#C8C8C8"], "ec": "none", "lw": 0, "zorder": 4},
            "water": {"fc": "#0A0A0A", "ec": "none", "lw": 0, "zorder": 1},
            "grassland": {"fc": "#1A1A1A", "ec": "none", "lw": 0, "zorder": 2},
            "woodland": {"fc": "#141414", "ec": "none", "lw": 0, "zorder": 2},
            "streets": {"fc": "#4A4A4A", "zorder": 3},
            "other": {"fc": "#121212", "ec": "none", "lw": 0, "zorder": 3},
        },
    },
}
