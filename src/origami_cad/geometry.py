"""Mathematical origami geometry, theorems, and fold structures."""

from dataclasses import dataclass
from enum import Enum
import math
from typing import List, Tuple, Optional

from origami_cad.geometry_allowance import (
    ALLOWANCE_MODES,
    calculate_score_allowance as _calc_score_allowance,
    current_allowance_mode,
    is_on_cut_boundary as _cut_boundary,
    point_strictly_inside_segment as _inside_segment,
    validate_kawasaki_at_vertex as _kawasaki_at_vertex,
    validate_low_degree_interior_vertex as _low_degree_vertex,
)


class CreaseType(str, Enum):
    CUT = "CUT"              # Red #FF0000
    MOUNTAIN = "MOUNTAIN"    # Green #00FF00
    VALLEY = "VALLEY"        # Green #00FF00 dashed/dotted
    CREASE = "CREASE"        # Generic score line
    PERFORATE = "PERFORATE"  # Blue #0000FF
    GLUE = "GLUE"            # Magenta #FF00FF


@dataclass(frozen=True)
class Point2D:
    x: float
    y: float

    def distance_to(self, other: "Point2D") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)

    def angle_to(self, other: "Point2D") -> float:
        """Angle in radians [-pi, pi] from self to other."""
        return math.atan2(other.y - self.y, other.x - self.x)


@dataclass
class Point3D:
    x: float
    y: float
    z: float = 0.0

    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.x, self.y, self.z)


@dataclass
class CreaseLine:
    p1: Point2D
    p2: Point2D
    crease_type: CreaseType
    target_angle_deg: float = 90.0  # target folding angle (0 = flat, 90 = right angle, 180 = flat folded)
    label: str = ""

    @property
    def length(self) -> float:
        return self.p1.distance_to(self.p2)


@dataclass
class Facet2D:
    name: str
    vertices: List[Point2D]
    hinge_crease_index: Optional[int] = None  # index of parent crease line
    fold_angle_deg: float = 0.0               # target angle relative to base


class OrigamiCreasePattern:
    """Represents a 2D crease pattern with packaging and origami validation."""

    def __init__(self, name: str, thickness_mm: float = 0.5, *,
                 substrate: str = "folding-boxboard-fbb",
                 allowance_mode: Optional[str] = None,
                 grain_direction: str = "cross-crease"):
        allowance_mode = current_allowance_mode() if allowance_mode is None else allowance_mode
        if allowance_mode not in ALLOWANCE_MODES:
            raise ValueError(f"Unknown allowance_mode: {allowance_mode!r}")
        self.name, self.thickness_mm = name, thickness_mm
        self.substrate, self.allowance_mode, self.grain_direction = substrate, allowance_mode, grain_direction
        self.creases: List[CreaseLine] = []
        self.facets: List[Facet2D] = []

    def add_crease(self, p1: Point2D, p2: Point2D, crease_type: CreaseType, target_angle_deg: float = 90.0, label: str = "") -> int:
        idx = len(self.creases)
        self.creases.append(CreaseLine(p1, p2, crease_type, target_angle_deg, label))
        return idx

    def add_facet(self, name: str, vertices: List[Point2D], hinge_crease_index: Optional[int] = None, fold_angle_deg: float = 0.0):
        self.facets.append(Facet2D(name, vertices, hinge_crease_index, fold_angle_deg))

    def calculate_score_allowance(self, angle_deg: float = 90.0, k_factor: float = 0.45,
                                  allowance_mode: str = "heuristic_045t", bend_radius_mm: float = 0.0) -> float:
        """Paperboard bend allowance: ``heuristic_045t`` (0.45*t at 90 deg) or ``neutral_axis_arc`` (rad*(R+K*t), ~57.1% larger)."""
        return _calc_score_allowance(self.thickness_mm, angle_deg, k_factor, allowance_mode, bend_radius_mm)

    def compute_crease_allowance(self, angle_deg: float = 90.0, k_factor: float = 0.45, bend_radius_mm: float = 0.0) -> float:
        """Calculate bend allowance using this pattern's configured ``allowance_mode``."""
        return _calc_score_allowance(self.thickness_mm, angle_deg, k_factor, self.allowance_mode, bend_radius_mm)

    def validate_kawasaki_at_vertex(self, vertex: Point2D, tolerance_deg: float = 0.5) -> Tuple[bool, str]:
        """Validates Kawasaki's theorem at a single vertex: sum of alternating sector angles must equal 180 degrees."""
        return _kawasaki_at_vertex(self.creases, vertex, tolerance_deg)

    @staticmethod
    def _point_strictly_inside_segment(point: Point2D, c: "CreaseLine", tol: float = 1e-4) -> bool:
        return _inside_segment(point, c, tol)

    def _is_on_cut_boundary(self, vertex: Point2D, tol: float = 1e-4) -> bool:
        return _cut_boundary(self.creases, vertex, tol)

    @staticmethod
    def _validate_low_degree_interior_vertex(angles_rad: List[float], tolerance_deg: float = 0.5) -> Tuple[bool, str]:
        return _low_degree_vertex(angles_rad, tolerance_deg)

    @staticmethod
    def _reject_overlapping_collinear(folds: List["CreaseLine"], tol: float) -> None:
        for i, a in enumerate(folds):
            d = (a.p2.x - a.p1.x, a.p2.y - a.p1.y)
            for b in folds[i + 1:]:
                e = (b.p2.x - b.p1.x, b.p2.y - b.p1.y)
                if abs(d[0] * e[1] - d[1] * e[0]) > 1e-9 * max(a.length * b.length, 1.0):
                    continue
                w = (b.p1.x - a.p1.x, b.p1.y - a.p1.y)
                if abs(d[0] * w[1] - d[1] * w[0]) > tol * max(a.length, 1.0):
                    continue  # parallel but not on the same line
                u0 = (w[0] * d[0] + w[1] * d[1]) / (a.length ** 2)
                u1 = u0 + (e[0] * d[0] + e[1] * d[1]) / (a.length ** 2)
                lo, hi = min(u0, u1), max(u0, u1)
                if min(hi, 1.0) - max(lo, 0.0) > tol / max(a.length, tol):
                    raise ValueError("overlapping collinear fold creases: %r and %r" % (a.label, b.label))

    def split_at_intersections(self, tol: float = 1e-6) -> None:
        """
        Splits every fold crease (non-CUT) at each point where another fold crease crosses it or
        ends on it (X and T junctions), so vertex incidence by endpoints is complete.
        CUT, GLUE and PERFORATE creases are left untouched (and a fold crossing them is not split).
        Type, angle and label are kept on every piece. Pieces shorter than tol are dropped.
        Side effect: self.creases is rebuilt with non-fold creases first, so crease indices returned
        earlier by add_crease and Facet2D.hinge_crease_index are NOT remapped.
        Raises ValueError when two fold creases overlap along a common line.
        """
        fold_types = (CreaseType.MOUNTAIN, CreaseType.VALLEY, CreaseType.CREASE)
        folds = [c for c in self.creases if c.crease_type in fold_types]
        others = [c for c in self.creases if c.crease_type not in fold_types]
        self._reject_overlapping_collinear(folds, tol)

        def cut_points(c: "CreaseLine") -> List[float]:
            ts = []
            d = (c.p2.x - c.p1.x, c.p2.y - c.p1.y)
            for o in folds:
                if o is c:
                    continue
                e = (o.p2.x - o.p1.x, o.p2.y - o.p1.y)
                den = d[0] * e[1] - d[1] * e[0]
                if abs(den) < 1e-12:
                    continue  # parallel or collinear: no single crossing point
                w = (o.p1.x - c.p1.x, o.p1.y - c.p1.y)
                t = (w[0] * e[1] - w[1] * e[0]) / den
                u = (w[0] * d[1] - w[1] * d[0]) / den
                eps_t, eps_u = tol / max(c.length, tol), tol / max(o.length, tol)
                if -eps_u <= u <= 1 + eps_u and eps_t < t < 1 - eps_t:
                    ts.append(t)
            return sorted(ts)

        pieces: List["CreaseLine"] = []
        for c in folds:
            ts = [0.0] + cut_points(c) + [1.0]
            dedup = [ts[0]]
            for t in ts[1:]:
                if (t - dedup[-1]) * c.length > tol:
                    dedup.append(t)
            if dedup[-1] != 1.0:
                dedup[-1] = 1.0
            for a, b in zip(dedup, dedup[1:]):
                p1 = Point2D(c.p1.x + a * (c.p2.x - c.p1.x), c.p1.y + a * (c.p2.y - c.p1.y))
                p2 = Point2D(c.p1.x + b * (c.p2.x - c.p1.x), c.p1.y + b * (c.p2.y - c.p1.y))
                pieces.append(CreaseLine(p1, p2, c.crease_type, c.target_angle_deg, c.label))
        self.creases = others + pieces

    def bounding_box(self) -> Tuple[float, float, float, float]:
        """Returns (min_x, min_y, max_x, max_y)."""
        xs = []
        ys = []
        for c in self.creases:
            xs.extend([c.p1.x, c.p2.x])
            ys.extend([c.p1.y, c.p2.y])
        for f in self.facets:
            for v in f.vertices:
                xs.append(v.x)
                ys.append(v.y)
        if not xs:
            return (0.0, 0.0, 0.0, 0.0)
        return (min(xs), min(ys), max(xs), max(ys))
