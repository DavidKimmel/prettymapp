"""Pre-processing steps for OSM data before rendering.

Fixes known gaps in prettymapp's default data fetching:
1. Railway lines are too thick — filter them out or reclassify
2. Waterway rivers/canals are missing — fetch and inject them
"""

import osmnx
from geopandas import GeoDataFrame
from shapely.geometry import Polygon
import pandas as pd

from prettymapp.geo import explode_multigeometries


# Additional water tags that prettymapp misses
WATERWAY_TAGS = {
    "waterway": ["river", "canal", "stream", "riverbank"],
    "natural": ["coastline"],
    "water": True,
}


def remove_railways(df: GeoDataFrame) -> GeoDataFrame:
    """Remove railway geometries from the streets layer.

    Railways are included in prettymapp's streets class via 'railway': True
    but they render as thick dark lines that dominate at city scale.
    """
    if "railway" not in df.columns:
        return df
    mask = df["railway"].isna() | (df["railway"] == False)  # noqa: E712
    return df[mask].copy()


def thin_railways(df: GeoDataFrame, max_width: float = 0.5) -> GeoDataFrame:
    """Keep railways but mark them for thinner rendering.

    Sets highway column to 'footway' for railway features so they
    get the thinnest street width (0.7 in STREETS_WIDTH).
    """
    if "railway" not in df.columns:
        return df
    df = df.copy()
    rail_mask = df["railway"].notna() & (df["railway"] != False)  # noqa: E712
    df.loc[rail_mask, "highway"] = "footway"
    return df


def fetch_waterways(aoi: Polygon) -> GeoDataFrame:
    """Fetch waterway polygons and lines that prettymapp misses.

    For rivers that only exist as LineStrings in OSM (no polygon geometry),
    buffers them into polygons so they render as filled water areas.

    Returns polygons classified as 'water' landcover_class.
    """
    try:
        df = osmnx.features_from_polygon(aoi, tags=WATERWAY_TAGS)
    except Exception:
        return GeoDataFrame(columns=["geometry", "landcover_class"], crs="EPSG:4326")

    if df.empty:
        return GeoDataFrame(columns=["geometry", "landcover_class"], crs="EPSG:4326")

    results = []

    # Keep existing polygons (riverbanks, large water bodies)
    poly_mask = df.geom_type.isin(["Polygon", "MultiPolygon"])
    df_polys = df[poly_mask].copy()
    if not df_polys.empty:
        df_polys = explode_multigeometries(df_polys)
        results.append(df_polys)

    # Buffer LineString rivers into polygons
    line_mask = df.geom_type == "LineString"
    df_lines = df[line_mask].copy()
    if not df_lines.empty:
        # Only buffer rivers and canals (not tiny streams)
        river_mask = df_lines.get("waterway", pd.Series(dtype=str)).isin(
            ["river", "canal", "riverbank"]
        )
        df_rivers = df_lines[river_mask].copy()
        if not df_rivers.empty:
            # Project to UTM for meter-based buffering
            utm_crs = df_rivers.estimate_utm_crs()
            df_rivers_proj = df_rivers.to_crs(utm_crs)
            # Buffer by 40m on each side (80m total river width)
            df_rivers_proj["geometry"] = df_rivers_proj.geometry.buffer(40)
            df_rivers = df_rivers_proj.to_crs("EPSG:4326")
            df_rivers = explode_multigeometries(df_rivers)
            results.append(df_rivers)

    if not results:
        return GeoDataFrame(columns=["geometry", "landcover_class"], crs="EPSG:4326")

    combined = GeoDataFrame(pd.concat(results, ignore_index=True), crs="EPSG:4326")
    combined["landcover_class"] = "water"
    combined = combined[["geometry", "landcover_class"]].copy()
    return combined.reset_index(drop=True)


def inject_waterways(df: GeoDataFrame, aoi: Polygon) -> GeoDataFrame:
    """Fetch missing waterways and merge into the main dataframe."""
    waterways = fetch_waterways(aoi)
    if waterways.empty:
        return df
    print(f"    Injected {len(waterways)} waterway polygons")
    return GeoDataFrame(
        pd.concat([waterways, df], ignore_index=True),
        crs="EPSG:4326",
    )


def preprocess(df: GeoDataFrame, aoi: Polygon, keep_railways: bool = False) -> GeoDataFrame:
    """Run all preprocessing steps.

    Args:
        df: Raw GeoDataFrame from get_osm_geometries()
        aoi: Area of interest polygon
        keep_railways: If True, thin railways instead of removing them

    Returns:
        Cleaned GeoDataFrame ready for rendering
    """
    if keep_railways:
        df = thin_railways(df)
    else:
        df = remove_railways(df)

    df = inject_waterways(df, aoi)
    return df
