"""Main render function — wraps prettymapp's Plot with scaling and print sizing."""

from pathlib import Path
from typing import Optional

from matplotlib.figure import Figure

from prettymapp.geo import get_aoi
from prettymapp.osm import get_osm_geometries
from prettymapp.plotting import Plot
from prettymapp.settings import STYLES

from glcollective.print_sizes import PRINT_SIZES, get_fig_scale
from glcollective.scaling import scale_draw_settings, scaled_street_widths


OUTPUT_DIR = Path(__file__).parent / "output"


def slugify(text: str) -> str:
    """Convert text to safe filename slug."""
    return text.lower().replace(",", "").replace(" ", "_").strip("_")


def render_map(
    address: str,
    theme: str = "Peach",
    size: str = "16x20",
    radius: Optional[int] = None,
    shape: str = "rectangle",
    dpi: int = 300,
    name_on: bool = False,
    name: str = "",
    font_size: int = 25,
    font_color: str = "#2F3737",
    text_y: int = -42,
    text_rotation: int = 0,
    contour_width: int = 0,
    contour_color: str = "#2F3537",
    bg_shape: str = "rectangle",
    bg_buffer: int = 0,
    bg_color: str = "#FFFFFF",
    credits: bool = False,
    output_path: Optional[str] = None,
) -> Path:
    """Render a print-ready map using prettymapp with proper scaling.

    Args:
        address: Geocodable location string.
        theme: One of prettymapp's themes: Peach, Auburn, Citrus, Flannel.
        size: Print size key from PRINT_SIZES (e.g. "16x20").
        radius: Map radius in meters. If None, uses default for the print size.
        shape: "rectangle" or "circle" — the map crop shape.
        dpi: Output DPI. 300 for print.
        name_on: Whether to display location name on the map.
        name: Text to display on the map.
        font_size: Font size for the name.
        font_color: Hex color for the name.
        text_y: Vertical position of name (-100 to 100).
        text_rotation: Rotation of name in degrees.
        contour_width: Border width around map (0 = none).
        contour_color: Border color.
        bg_shape: Background shape — "rectangle", "circle", or None.
        bg_buffer: Background buffer percentage beyond map edges.
        bg_color: Background fill color.
        credits: Whether to show OSM credits.
        output_path: Where to save. Auto-generated if None.

    Returns:
        Path to the saved PNG.
    """
    if theme not in STYLES:
        raise ValueError(f"Unknown theme '{theme}'. Available: {list(STYLES.keys())}")
    if size not in PRINT_SIZES:
        raise ValueError(f"Unknown size '{size}'. Available: {list(PRINT_SIZES.keys())}")

    ps = PRINT_SIZES[size]
    if radius is None:
        radius = ps["distance_m"]

    fig_scale = get_fig_scale(size)
    rectangular = shape == "rectangle"

    # 1. Get area of interest
    print(f"Geocoding '{address}'...")
    aoi = get_aoi(address=address, radius=radius, rectangular=rectangular)
    aoi_bounds = list(aoi.bounds)

    # 2. Fetch OSM data
    print(f"Fetching OSM data (radius={radius}m)...")
    df = get_osm_geometries(aoi=aoi)
    print(f"  {len(df)} geometries fetched")

    # 3. Render with scaling
    draw_settings = STYLES[theme]

    with scaled_street_widths(radius, fig_scale) as zoom:
        scaled_settings = scale_draw_settings(draw_settings, zoom)

        plot = Plot(
            df=df,
            aoi_bounds=aoi_bounds,
            draw_settings=scaled_settings,
            shape=shape,
            name_on=name_on,
            name=name,
            font_size=font_size,
            font_color=font_color,
            text_x=0,
            text_y=text_y,
            text_rotation=text_rotation,
            contour_width=contour_width,
            contour_color=contour_color,
            bg_shape=bg_shape,
            bg_buffer=bg_buffer,
            bg_color=bg_color,
            credits=credits,
        )

        # Override figure size and DPI for print output
        plot.fig.set_dpi(dpi)
        plot.fig.set_size_inches(ps["width_in"], ps["height_in"])

        fig = plot.plot_all()

    # 4. Save
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        slug = slugify(address)
        filename = f"{slug}_{theme.lower()}_{size}_{radius}m.png"
        out = OUTPUT_DIR / filename
    else:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)

    print(f"Saving to {out}...")
    fig.savefig(
        str(out),
        dpi=dpi,
        bbox_inches="tight",
        pad_inches=0,
        facecolor=bg_color,
    )
    print(f"Done. {out.stat().st_size / 1024 / 1024:.1f} MB")

    return out
