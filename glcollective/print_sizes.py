"""Print size configurations matching standard Etsy print dimensions."""

from typing import TypedDict


class PrintSize(TypedDict):
    width_in: float
    height_in: float
    distance_m: int


PRINT_SIZES: dict[str, PrintSize] = {
    "8x10": {"width_in": 8, "height_in": 10, "distance_m": 2500},
    "11x14": {"width_in": 11, "height_in": 14, "distance_m": 3500},
    "16x20": {"width_in": 16, "height_in": 20, "distance_m": 5000},
    "18x24": {"width_in": 18, "height_in": 24, "distance_m": 6500},
    "24x36": {"width_in": 24, "height_in": 36, "distance_m": 9000},
}

REFERENCE_DIAGONAL_IN: float = 25.6  # 16x20 diagonal, used for fig_scale


def get_fig_scale(size_name: str) -> float:
    """Compute figure scale factor relative to 16x20 reference size."""
    ps = PRINT_SIZES[size_name]
    diagonal = (ps["width_in"] ** 2 + ps["height_in"] ** 2) ** 0.5
    return diagonal / REFERENCE_DIAGONAL_IN
