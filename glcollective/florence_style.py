"""Florence-style city block mosaic map renderer.

Uses polygonize() on the street network to create individual city block polygons,
then colors each block randomly from a palette. Landuse/park/forest polygons
are rendered ON TOP to create larger semantic zones. Water rendered as neutral.
Streets drawn last as thin white lines.

The mosaic/quilt look comes entirely from polygonize() — every enclosed area
between streets becomes its own randomly colored tile.
"""

import gc
import random
from pathlib import Path
from typing import Optional

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import osmnx as ox
from shapely.geometry import Point, box
from shapely.ops import polygonize, unary_union

# ─── PALETTES ────────────────────────────────────────────────────────────────

PALETTES: dict[str, list[str]] = {
    "florence": [
        "#E8760A",  # burnt orange
        "#F5A623",  # amber/yellow
        "#F4A68C",  # salmon/peach (light warm)
        "#4ECDC4",  # teal (cool contrast)
        "#2C3E50",  # dark charcoal (anchor)
        "#BDC3C7",  # silver/grey
        "#7A9E6B",  # olive green
        "#C0392B",  # deep red (one red only)
        "#D4752A",  # copper/brown-orange
        "#4A6A5A",  # dark sage
    ],
    "warm_earth": [
        "#D4752A",  # warm orange
        "#C4943C",  # golden ochre
        "#A85A3A",  # burnt sienna
        "#7A9E6B",  # sage green
        "#5C8A52",  # forest green
        "#B8A080",  # warm tan
        "#4A5A3A",  # dark olive
        "#E8D8C0",  # warm cream
        "#C06A30",  # copper
        "#8A6A4A",  # brown
    ],
    "cool": [
        "#2980B9", "#1ABC9C", "#4ECDC4", "#8E44AD",
        "#2C3E50", "#BDC3C7", "#ECF0F1", "#3498DB",
        "#16A085", "#9B59B6",
    ],
    "pastel": [
        "#FFB3BA", "#FFDFBA", "#FFFFBA", "#BAFFC9",
        "#BAE1FF", "#E8BAFF", "#FFD9BA", "#C9C9FF",
        "#BAFFEE", "#FFE4BA",
    ],
}

# ─── LANDUSE TYPE → PALETTE INDEX (semantic seeding) ─────────────────────────

TYPE_SEED: dict[str, int] = {
    "farmland": 0, "farmyard": 0, "orchard": 0, "vineyard": 0,
    "forest": 6, "wood": 6,
    "scrub": 2, "heath": 2,
    "grassland": 1, "meadow": 3, "grass": 3,
    "park": 3, "garden": 3, "nature_reserve": 6,
    "residential": 0, "commercial": 4, "retail": 4,
    "industrial": 5, "construction": 5, "military": 6,
    "cemetery": 7, "allotments": 1,
    "beach": 7, "sand": 7, "bare_rock": 5,
    "aerodrome": 8, "quarry": 5,
    "recreation_ground": 3, "pitch": 3, "golf_course": 3,
    "university": 5, "hospital": 4, "school": 7,
}

# ─── FEATURE TAGS — landuse + natural + leisure (NO water) ────────────────────

FEATURE_TAGS: dict = {
    "landuse": True,
    "natural": ["wood", "scrub", "heath", "grassland", "beach",
                "sand", "bare_rock"],
    "leisure": ["park", "garden", "golf_course", "nature_reserve",
                "recreation_ground", "pitch"],
    "amenity": ["university", "hospital", "school"],
    "aeroway": ["aerodrome"],
}

WATER_TAGS: dict = {
    "natural": ["water", "bay"],
    "waterway": ["riverbank"],
    "water": True,
}

# ─── STREET WIDTHS ───────────────────────────────────────────────────────────

STREET_WEIGHTS: dict[str, float] = {
    "motorway": 1.2, "motorway_link": 0.8,
    "trunk": 1.0, "trunk_link": 0.7,
    "primary": 0.8, "primary_link": 0.6,
    "secondary": 0.6, "secondary_link": 0.5,
    "tertiary": 0.4, "tertiary_link": 0.3,
    "residential": 0.25, "unclassified": 0.25,
    "service": 0.15, "living_street": 0.2,
}


def _get_type_color(
    val: str, palette: list[str], used_map: dict[str, str],
) -> str:
    """Return a consistent color for a landuse/natural type value."""
    val = str(val).lower().strip() if val else "unknown"
    if val not in used_map:
        idx = TYPE_SEED.get(val, hash(val) % len(palette))
        used_map[val] = palette[idx % len(palette)]
    return used_map[val]


def _assign_color(row, palette: list[str], used_map: dict[str, str]) -> str:
    """Assign color based on landuse > natural > leisure > amenity priority."""
    for col in ["landuse", "natural", "leisure", "amenity"]:
        if col in row.index and row[col] not in [None, np.nan, "nan", ""]:
            return _get_type_color(row[col], palette, used_map)
    return random.choice(palette)


def _road_weight(row) -> float:
    """Get line width for a road based on highway type."""
    hw = str(row.get("highway", "")).lower() if "highway" in row.index else ""
    for key, weight in STREET_WEIGHTS.items():
        if key in hw:
            return weight
    return 0.15


def render_florence(
    address: str,
    radius: int = 5000,
    palette_name: str = "florence",
    bg_color: str = "#E8760A",
    water_color: str = "#F0EBE1",
    street_color: str = "#F0EBE1",
    dpi: int = 200,
    fig_width: float = 16,
    fig_height: float = 20,
    output_path: Optional[str] = None,
    seed: int = 42,
) -> Path:
    """Render a Florence-style city block mosaic map.

    1. Fetch street network → polygonize into city blocks → random palette colors
    2. Fetch landuse/parks/forests → semantic colors on top of blocks
    3. Fetch water → neutral color on top
    4. Streets as thin white lines on top of everything
    """
    random.seed(seed)
    np.random.seed(seed)
    palette = PALETTES.get(palette_name, PALETTES["florence"])

    # 1. Compute AOI
    print(f"  Computing AOI for: {address} (r={radius}m)...")
    center = ox.geocode(address)
    center_pt = Point(center[1], center[0])
    center_gdf = gpd.GeoDataFrame(geometry=[center_pt], crs="EPSG:4326")
    utm_crs = center_gdf.estimate_utm_crs()
    center_proj = center_gdf.to_crs(utm_crs).geometry[0]
    aoi_box = box(
        center_proj.x - radius, center_proj.y - radius,
        center_proj.x + radius, center_proj.y + radius,
    )

    # 2. Fetch street network and polygonize into city blocks
    print("  Fetching street network...")
    G = ox.graph_from_address(address, dist=radius, network_type="all")
    edges = ox.graph_to_gdfs(G, nodes=False).to_crs(utm_crs)
    edges = gpd.clip(edges, aoi_box)
    edges["lw"] = edges.apply(_road_weight, axis=1)

    print("  Polygonizing street network into city blocks...")
    all_lines = unary_union(edges.geometry)
    block_polys = list(polygonize(all_lines))
    blocks = gpd.GeoDataFrame(geometry=block_polys, crs=utm_crs)
    blocks = gpd.clip(blocks, aoi_box)
    # Random palette color per block
    blocks["color"] = [random.choice(palette) for _ in range(len(blocks))]
    print(f"  {len(blocks)} city blocks generated")

    # 3. Fetch landuse/natural/leisure features (NO water)
    print("  Fetching landuse features...")
    try:
        features = ox.features_from_address(address, FEATURE_TAGS, dist=radius)
        features = features[
            features.geometry.type.isin(["Polygon", "MultiPolygon"])
        ].copy()
        features = features.to_crs(utm_crs)
        features = gpd.clip(features, aoi_box)
        # Random color per polygon — same as blocks
        features["color"] = [random.choice(palette) for _ in range(len(features))]
        print(f"  {len(features)} landuse features")
    except Exception as e:
        print(f"  Warning: could not fetch landuse: {e}")
        features = gpd.GeoDataFrame(columns=["geometry", "color"], crs=utm_crs)

    # 4. Fetch water separately
    print("  Fetching water...")
    try:
        water = ox.features_from_address(address, WATER_TAGS, dist=radius)
        water = water[water.geometry.type.isin(["Polygon", "MultiPolygon"])].copy()
        water = water.to_crs(utm_crs)
        water = gpd.clip(water, aoi_box)
        has_water = len(water) > 0
        print(f"  {len(water)} water features")
    except Exception:
        has_water = False
        print("  No water found")

    # 5. Render — layer order is critical
    print("  Rendering...")
    fig, ax = plt.subplots(1, 1, figsize=(fig_width, fig_height))
    # Background = dominant palette color so no gaps show through
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)
    ax.set_aspect("equal")
    ax.axis("off")

    # Layer 1 (bottom): City block mosaic — random palette colors
    blocks.plot(ax=ax, color=blocks["color"], edgecolor="none", linewidth=0, zorder=1)

    # Layer 2 (middle): Landuse/parks/forests — semantic colors override blocks
    if not features.empty:
        features.plot(ax=ax, color=features["color"], edgecolor="none", linewidth=0, zorder=2)

    # Layer 3: Water — neutral/cream, sits on top of everything except streets
    if has_water:
        water.plot(ax=ax, color=water_color, edgecolor="none", linewidth=0, zorder=3)

    # Layer 4 (top): Streets as thin white lines
    for lw_val, group in edges.groupby("lw"):
        group.plot(ax=ax, color=street_color, linewidth=lw_val, alpha=0.9, zorder=4)

    bounds = [
        center_proj.x - radius, center_proj.y - radius,
        center_proj.x + radius, center_proj.y + radius,
    ]
    ax.set_xlim(bounds[0], bounds[2])
    ax.set_ylim(bounds[1], bounds[3])

    # 6. Save
    if output_path is None:
        slug = address.lower().replace(",", "").replace(" ", "_").strip("_")
        output_path = f"glcollective/output/florence/{slug}_{palette_name}.png"

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        str(out), dpi=dpi, bbox_inches="tight", pad_inches=0,
        facecolor=bg_color,
    )
    size_mb = out.stat().st_size / 1024 / 1024
    print(f"  Saved: {out} ({size_mb:.1f} MB)")

    plt.close(fig)
    gc.collect()
    return out
