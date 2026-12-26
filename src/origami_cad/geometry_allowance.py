"""Bend allowance formulas and Kawasaki/low-degree vertex angle validation math."""

from contextlib import contextmanager
from contextvars import ContextVar
import math
from typing import Iterable, List, Tuple

ALLOWANCE_MODES = ("heuristic_045t", "neutral_axis_arc")
_REQUESTED_MODE = ContextVar("requested_allowance_mode", default=ALLOWANCE_MODES[0])
_FOLD_TYPES = ("MOUNTAIN", "VALLEY", "CREASE")


def calculate_score_allowance(
    thickness_mm: float,
    angle_deg: float = 90.0,
    k_factor: float = 0.45,
    allowance_mode: str = "heuristic_045t",
    bend_radius_mm: float = 0.0,
) -> float:
    """Paperboard bend allowance: ``heuristic_045t`` (0.45*t at 90 deg) or ``neutral_axis_arc`` (rad*(R+K*t), ~57.1% larger)."""
    if allowance_mode == "heuristic_045t":
        return (angle_deg / 180.0) * (k_factor * 2.0 * thickness_mm)
    if allowance_mode == "neutral_axis_arc":
        return math.radians(angle_deg) * (bend_radius_mm + k_factor * thickness_mm)
    raise ValueError(f"Unknown allowance_mode: {allowance_mode!r}")


@contextmanager
def requested_allowance_mode(mode: str):
    """Nets drawn inside this block use ``mode``; it must be set before drawing, a finished net cannot change."""
    if mode not in ALLOWANCE_MODES:
        raise ValueError(f"Unknown allowance_mode: {mode!r}")
    token = _REQUESTED_MODE.set(mode)
    try:
        yield
    finally:
        _REQUESTED_MODE.reset(token)


def current_allowance_mode() -> str:
    """Mode of the innermost ``requested_allowance_mode`` block, else the default."""
    return _REQUESTED_MODE.get()


def panel_allowance(thickness_mm: float, turn_deg: float = 180.0) -> float:
    """Width added to a panel whose neighbour folds by ``turn_deg``, in the current mode."""
    return calculate_score_allowance(thickness_mm, turn_deg, allowance_mode=current_allowance_mode())


def point_strictly_inside_segment(point, c, tol: float = 1e-4) -> bool:
    """True when point lies on the crease segment away from both endpoints."""
    if c.length < tol:
        return False
    t = ((point.x - c.p1.x) * (c.p2.x - c.p1.x) + (point.y - c.p1.y) * (c.p2.y - c.p1.y)) / (c.length ** 2)
    if t <= 0.0 or t >= 1.0:
        return False
    foot_x = c.p1.x + t * (c.p2.x - c.p1.x)
    foot_y = c.p1.y + t * (c.p2.y - c.p1.y)
    return math.hypot(foot_x - point.x, foot_y - point.y) < tol


def is_on_cut_boundary(creases: Iterable, vertex, tol: float = 1e-4) -> bool:
    """True when the vertex touches a CUT segment (sheet edge or slit), so it is not interior paper."""
    for c in creases:
        if c.crease_type != "CUT" or c.length < tol:
            continue
        t = ((vertex.x - c.p1.x) * (c.p2.x - c.p1.x) + (vertex.y - c.p1.y) * (c.p2.y - c.p1.y)) / (c.length ** 2)
        t = max(0.0, min(1.0, t))
        near_x = c.p1.x + t * (c.p2.x - c.p1.x)
        near_y = c.p1.y + t * (c.p2.y - c.p1.y)
        if math.hypot(near_x - vertex.x, near_y - vertex.y) < tol:
            return True
    return False


def validate_low_degree_interior_vertex(angles_rad: List[float], tolerance_deg: float = 0.5) -> Tuple[bool, str]:
    """Interior vertices of degree 0-3: only an empty vertex or a straight line (degree 2, 180 deg apart) can fold flat."""
    degree = len(angles_rad)
    if degree == 0:
        return True, "Empty vertex"
    if degree == 2:
        gap = abs((angles_rad[0] - angles_rad[1]) % (2 * math.pi) - math.pi)
        if math.degrees(gap) <= tolerance_deg:
            return True, "Interior degree 2: straight crease line"
        return False, "Interior degree 2 with a kink: cannot fold flat"
    return False, f"Interior vertex of degree {degree} cannot fold flat (Maekawa needs even degree >= 4)"


def validate_kawasaki_at_vertex(creases: Iterable, vertex, tolerance_deg: float = 0.5) -> Tuple[bool, str]:
    """Validate Kawasaki's theorem at a single vertex: alternating sector angles sum to 180 deg."""
    creases = list(creases)
    incident = []
    for c in creases:
        if c.crease_type in _FOLD_TYPES:
            if c.p1.distance_to(vertex) < 1e-4:
                incident.append(c.p1.angle_to(c.p2))
            elif c.p2.distance_to(vertex) < 1e-4:
                incident.append(c.p2.angle_to(c.p1))
            elif point_strictly_inside_segment(vertex, c):
                incident.append(vertex.angle_to(c.p1))
                incident.append(vertex.angle_to(c.p2))

    if is_on_cut_boundary(creases, vertex):
        if len(incident) < 4:
            return True, f"Boundary vertex with degree {len(incident)} (no interior Kawasaki condition)"
    elif len(incident) < 4:
        return validate_low_degree_interior_vertex(incident, tolerance_deg)

    if len(incident) % 2 != 0:
        return False, f"Maekawa violation: degree {len(incident)} is odd; cannot fold flat"

    angles_sorted = sorted([(a % (2 * math.pi)) for a in incident])
    n = len(angles_sorted)
    sectors = []
    for i in range(n):
        diff = angles_sorted[(i + 1) % n] - angles_sorted[i]
        if diff < 0:
            diff += 2 * math.pi
        sectors.append(math.degrees(diff))

    odd_sum = sum(sectors[i] for i in range(0, n, 2))
    even_sum = sum(sectors[i] for i in range(1, n, 2))

    if abs(odd_sum - 180.0) <= tolerance_deg and abs(even_sum - 180.0) <= tolerance_deg:
        return True, f"Kawasaki PASSED: odd sum = {odd_sum:.2f}°, even sum = {even_sum:.2f}°"
    return False, f"Kawasaki FAILED: odd sum = {odd_sum:.2f}°, even sum = {even_sum:.2f}° (target 180°)"
