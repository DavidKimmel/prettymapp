"""Fetch large landuse/zoning polygons from OSM for abstract colored blocks.

These are the big neighborhood-scale polygons (residential, commercial,
industrial, retail, etc.) that give the map an abstract painted look
when rendered as solid color fills underneath individual buildings.
"""

from typing import List

import osmnx
from geopandas import GeoDataFrame
from shapely.geometry import Polygon
import numpy as np

from prettymapp.geo import explode_multigeometries


# OSM landuse tags that produce large zoning polygons
LANDUSE_TAGS = {
    "landuse": [
        "residential",
        "commercial",
        "industrial",
        "retail",
        "institutional",
        "education",
        "military",
        "cemetery",
        "farmland",
        "meadow",
        "recreation_ground",
    ],
}


def get_landuse_blocks(aoi: Polygon) -> GeoDataFrame:
    """Fetch large landuse zoning polygons within the AOI.

    Returns a GeoDataFrame with 'geometry' and 'landcover_class' columns,
    where landcover_class is set to 'landuse_block' for all features.
    """
    try:
        df = osmnx.features_from_polygon(aoi, tags=LANDUSE_TAGS)
    except Exception:
        # No features found — return empty
        return GeoDataFrame(columns=["geometry", "landcover_class"], crs="EPSG:4326")

    # Keep only polygons (drop points, lines)
    df = df[df.geom_type.isin(["Polygon", "MultiPolygon"])].copy()
    if df.empty:
        return GeoDataFrame(columns=["geometry", "landcover_class"], crs="EPSG:4326")

    df = explode_multigeometries(df)

    # Assign random color index for variety
    df["landcover_class"] = "landuse_block"

    # Keep only geometry and class columns
    df = df[["geometry", "landcover_class"]].copy()
    df = df.reset_index(drop=True)

    return df


def inject_landuse_blocks(
    df: GeoDataFrame, aoi: Polygon, color_list: List[str]
) -> tuple[GeoDataFrame, dict]:
    """Fetch landuse blocks, merge into existing GeoDataFrame, and return
    updated draw settings for the landuse_block class.

    Args:
        df: Existing GeoDataFrame from get_osm_geometries()
        aoi: The area of interest polygon
        color_list: List of 3+ colors for the landuse blocks

    Returns:
        (merged_df, landuse_draw_settings) — the draw settings dict
        should be added to the theme's draw_settings before rendering.
    """
    import pandas as pd

    landuse_df = get_landuse_blocks(aoi)

    if landuse_df.empty:
        return df, {}

    # Merge landuse blocks into the main dataframe
    merged = GeoDataFrame(
        pd.concat([landuse_df, df], ignore_index=True),
        crs="EPSG:4326",
    )

    draw_settings = {
        "cmap": color_list[:3],
        "ec": "none",
        "lw": 0,
        "zorder": 0,  # Render BELOW everything else
    }

    return merged, draw_settings
