"""Zoom-dependent scaling for prettymapp features.

Applies road width and line width scaling based on map radius so that
maps look consistent across zoom levels (1000m to 9000m+).

Uses a context manager to temporarily swap STREETS_WIDTH in the
prettymapp.plotting module namespace — zero modifications to source files.
"""

import copy
from contextlib import contextmanager
from typing import Generator

import prettymapp.plotting as _plotting_module
from prettymapp.settings import STREETS_WIDTH

REFERENCE_DISTANCE_M: int = 1500  # prettymapp's original "sweet spot" radius


def compute_zoom_scale(radius_m: int, fig_scale: float = 1.0) -> float:
    """Compute a multiplier for line widths based on radius and print size.

    At radius=1500m (prettymapp default), returns ~1.0.
    At radius=8000m, returns ~0.19 — much thinner lines.
    """
    raw = REFERENCE_DISTANCE_M / radius_m
    clamped = min(1.5, max(0.15, raw))
    return clamped * fig_scale


def scale_draw_settings(draw_settings: dict, zoom_scale: float) -> dict:
    """Return a deep copy of draw_settings with lw values scaled."""
    scaled = copy.deepcopy(draw_settings)
    for settings in scaled.values():
        if "lw" in settings:
            settings["lw"] = settings["lw"] * zoom_scale
    return scaled


@contextmanager
def scaled_street_widths(
    radius_m: int, fig_scale: float = 1.0
) -> Generator[float, None, None]:
    """Context manager: temporarily replace STREETS_WIDTH with scaled values.

    Yields the computed zoom_scale so callers can also scale draw_settings.
    Restores the original STREETS_WIDTH on exit.
    """
    zoom = compute_zoom_scale(radius_m, fig_scale)
    scaled = {k: v * zoom for k, v in STREETS_WIDTH.items()}
    original = _plotting_module.STREETS_WIDTH
    _plotting_module.STREETS_WIDTH = scaled
    try:
        yield zoom
    finally:
        _plotting_module.STREETS_WIDTH = original
