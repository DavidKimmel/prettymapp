"""CLI for generating print-ready maps with prettymapp + GLcollective scaling."""

import argparse
import sys

from prettymapp.settings import STYLES

from glcollective.print_sizes import PRINT_SIZES
from glcollective.render import render_map


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate print-ready maps using prettymapp with zoom scaling.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m glcollective.cli -a "Richmond, Virginia" -t Peach --size 16x20
  python -m glcollective.cli -a "Portland, Oregon" -t Citrus --size 11x14 -r 4000
  python -m glcollective.cli -a "Savannah, Georgia" -t Auburn --size 24x36 --name "SAVANNAH"
  python -m glcollective.cli --list-themes
  python -m glcollective.cli --list-sizes
        """,
    )
    parser.add_argument("-a", "--address", type=str, help="Location (e.g. 'Richmond, Virginia')")
    parser.add_argument(
        "-t", "--theme", type=str, default="Peach",
        choices=list(STYLES.keys()),
        help="Prettymapp theme (default: Peach)",
    )
    parser.add_argument(
        "--size", type=str, default="16x20",
        choices=list(PRINT_SIZES.keys()),
        help="Print size (default: 16x20)",
    )
    parser.add_argument("-r", "--radius", type=int, default=None, help="Map radius in meters (default: auto from size)")
    parser.add_argument(
        "-s", "--shape", type=str, default="rectangle",
        choices=["rectangle", "circle"],
        help="Map crop shape (default: rectangle)",
    )
    parser.add_argument("--dpi", type=int, default=300, help="Output DPI (default: 300)")
    parser.add_argument("--name", type=str, default="", help="Text to overlay on map")
    parser.add_argument("--font-size", type=int, default=25, help="Font size for name text")
    parser.add_argument("--bg-color", type=str, default="#FFFFFF", help="Background color (default: white)")
    parser.add_argument("-o", "--output", type=str, default=None, help="Output file path (auto if omitted)")
    parser.add_argument("--list-themes", action="store_true", help="List available themes and exit")
    parser.add_argument("--list-sizes", action="store_true", help="List available print sizes and exit")

    args = parser.parse_args()

    if args.list_themes:
        print("Available themes:")
        for name in STYLES:
            print(f"  {name}")
        sys.exit(0)

    if args.list_sizes:
        print("Available print sizes:")
        for name, ps in PRINT_SIZES.items():
            print(f"  {name}: {ps['width_in']}x{ps['height_in']}\" @ {ps['distance_m']}m default radius")
        sys.exit(0)

    if not args.address:
        parser.error("--address / -a is required (or use --list-themes / --list-sizes)")

    render_map(
        address=args.address,
        theme=args.theme,
        size=args.size,
        radius=args.radius,
        shape=args.shape,
        dpi=args.dpi,
        name_on=bool(args.name),
        name=args.name,
        font_size=args.font_size,
        bg_color=args.bg_color,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()
