"""Clean-room 2D polygon primitives and blank assembly helper for structural dielines."""
import math
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.packaging_fefco_helpers import assemble_blank
from origami_cad.studio_export import SUBSTRATE_MATERIALS

Point = Tuple[float, float]
FOLD_TYPES = (CreaseType.MOUNTAIN, CreaseType.VALLEY, CreaseType.CREASE)


def _num(name: str, value: float, *, pos: bool = False, nonneg: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    val = float(value)
    if (pos and val <= 0.0) or (nonneg and val < 0.0):
        raise ValueError(f"{name} out of valid range: {value!r}")
    return val

def _clean_poly(pts: Iterable[Sequence[float]]) -> List[Point]:
    out: List[Point] = []
    for p in pts:
        q = (_num("x", p[0]), _num("y", p[1]))
        if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-9: out.append(q)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= 1e-9: out.pop()
    area = 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(out, [*out[1:], out[0]])) if len(out) >= 3 else 0.0
    if len(out) < 3 or abs(area) <= 1e-9: raise ValueError("Polygon must be non-degenerate with >= 3 vertices")
    return out if area > 0.0 else list(reversed(out))


def rect(x0: float, y0: float, x1: float, y1: float) -> List[Point]:
    """Return a CCW non-degenerate axis-aligned rectangle."""
    ax, bx, ay, by = _num("x0", x0), _num("x1", x1), _num("y0", y0), _num("y1", y1)
    return _clean_poly([(ax, ay), (bx, ay), (bx, by), (ax, by)])


def trap(x0: float, y0: float, x1: float, y1: float,
         top_l: float = 0.0, top_r: float = 0.0, bot_l: float = 0.0, bot_r: float = 0.0) -> List[Point]:
    """Return a CCW tapered panel with edge insets at y0 (top) and y1 (bottom)."""
    ax, bx, ay, by = _num("x0", x0), _num("x1", x1), _num("y0", y0), _num("y1", y1)
    tl, tr, bl, br = _num("top_l", top_l), _num("top_r", top_r), _num("bot_l", bot_l), _num("bot_r", bot_r)
    if (bx - tr) - (ax + tl) < -1e-9 or (bx - br) - (ax + bl) < -1e-9: raise ValueError("Trapezoid edge insets invert span")
    return _clean_poly([(ax + tl, ay), (bx - tr, ay), (bx - br, by), (ax + bl, by)])


def tri_iso(x0: float, x1: float, y0: float, y1: float, apex_shift: float = 0.0) -> List[Point]:
    """Return a CCW triangular facet (x0, y0) -> (x1, y0) -> (apex_x, y1)."""
    ax, bx, ay, by = _num("x0", x0), _num("x1", x1), _num("y0", y0), _num("y1", y1)
    return _clean_poly([(ax, ay), (bx, ay), (0.5 * (ax + bx) + _num("apex_shift", apex_shift), by)])


def arch_cap(x0: float, x1: float, y0: float, y1: float, bulge: float = 0.0, segs: int = 6) -> List[Point]:
    """Return a CCW chordal curved flap or wall between (x0, y0) and (x1, y0)."""
    ax, bx, ay, by, bg = _num("x0", x0), _num("x1", x1), _num("y0", y0), _num("y1", y1), _num("bulge", bulge)
    if isinstance(segs, bool) or not isinstance(segs, int) or segs < 2: raise ValueError("segs must be >= 2")
    pts: List[Point] = [(ax, ay), (bx, ay)]
    if abs(bg) > 1e-9 and abs(by - ay) > 1e-9:
        pts.extend([(bx, by), *((ax + (k / segs) * (bx - ax), by + bg * 4.0 * (k / segs) * (1.0 - k / segs)) for k in range(segs - 1, 0, -1)), (ax, by)])
    else:
        amp = bg if abs(bg) > 1e-9 else (by - ay)
        pts.extend((ax + (k / segs) * (bx - ax), ay + amp * 4.0 * (k / segs) * (1.0 - k / segs)) for k in range(segs - 1, 0, -1))
    return _clean_poly(pts)


def poly_regular(cx: float, cy: float, radius: float, sides: int, start_deg: float = 0.0) -> List[Point]:
    """Return a CCW regular polygon of >= 3 sides."""
    if isinstance(sides, bool) or not isinstance(sides, int) or sides < 3: raise ValueError("sides must be >= 3")
    ox, oy, rad, base = _num("cx", cx), _num("cy", cy), _num("radius", radius, pos=True), _num("start_deg", start_deg)
    return [(ox + rad * math.cos(math.radians(base + 360.0 * i / sides)), oy + rad * math.sin(math.radians(base + 360.0 * i / sides))) for i in range(sides)]


def hole_rect(cx: float, cy: float, w: float, h: float, radius_chamfer: float = 0.0) -> List[Point]:
    """Return a CCW rectangular or corner-chamfered interior CUT ring."""
    ox, oy, pw, ph, ch = _num("cx", cx), _num("cy", cy), _num("w", w, pos=True), _num("h", h, pos=True), _num("radius_chamfer", radius_chamfer, nonneg=True)
    x0, x1, y0, y1 = ox - 0.5 * pw, ox + 0.5 * pw, oy - 0.5 * ph, oy + 0.5 * ph
    if ch <= 1e-9: return rect(x0, y0, x1, y1)
    c = min(ch, 0.499 * min(pw, ph))
    return _clean_poly([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])


def hole_oval(cx: float, cy: float, w: float, h: float, segs: int = 12) -> List[Point]:
    """Return a CCW elliptical interior CUT ring."""
    if isinstance(segs, bool) or not isinstance(segs, int) or segs < 4: raise ValueError("segs must be >= 4")
    ox, oy, rx, ry = _num("cx", cx), _num("cy", cy), 0.5 * _num("w", w, pos=True), 0.5 * _num("h", h, pos=True)
    return [(ox + rx * math.cos(2.0 * math.pi * i / segs), oy + ry * math.sin(2.0 * math.pi * i / segs)) for i in range(segs)]


def slit_seg(x0: float, y0: float, x1: float, y1: float, label: str) -> Tuple[Point, Point, str]:
    """Create a validated declared slit segment entry for build_assembled."""
    if not isinstance(label, str) or not label: raise ValueError("slit label must be non-empty")
    p, q = (_num("x0", x0), _num("y0", y0)), (_num("x1", x1), _num("y1", y1))
    if math.hypot(q[0] - p[0], q[1] - p[1]) <= 1e-7: raise ValueError("slit must have positive length")
    return (p, q, label)


def _tr(pt: Point, fr: Tuple[float, float, float, float]) -> Point:
    return (fr[0] + fr[2] * pt[0] - fr[3] * pt[1], fr[1] + fr[3] * pt[0] + fr[2] * pt[1])

def _tf(pts: Iterable[Sequence[float]], fr: Tuple[float, float, float, float]) -> List[Point]:
    return _clean_poly(_tr((p[0], p[1]), fr) for p in pts)

def _frames(ws: Sequence[float], h: float, tp: float) -> List[Tuple[float, float, float, float]]:
    if abs(tp) <= 1e-9:
        xs = [0.0]
        for w in ws[:-1]:
            xs.append(xs[-1] + w)
        return [(x, 0.0, 1.0, 0.0) for x in xs]
    el, out = math.hypot(tp, h), [(0.0, 0.0, 1.0, 0.0)]
    lx, ly = tp / el, -h / el
    for w in ws[:-1]:
        br, tr = _tr((w, h), out[-1]), _tr((w - tp, 0.0), out[-1])
        ex, ey = (tr[0] - br[0]) / el, (tr[1] - br[1]) / el
        c, s = ex * lx + ey * ly, ey * lx - ex * ly
        out.append((br[0] + s * h, br[1] - c * h, c, s))
    return out


def _step_poly(x0: float, x1: float, y0: float, y_sh: float, y_tip: float, neck_h: float, tip_h: float, bev: float = 0.0) -> List[Point]:
    cx = 0.5 * (x0 + x1)
    return [(x0, y0), (x1, y0), (x1 - bev, y_sh), (cx + neck_h, y_sh), (cx + tip_h, y_tip), (cx - tip_h, y_tip), (cx - neck_h, y_sh), (x0 + bev, y_sh)]

def _resolve_cutout(sp, cx: float, cy: float, pw: float, ph: float, fr=None) -> List[Point]:
    if isinstance(sp, dict):
        k, cw, ch, dx, dy = sp.get("kind", "rect"), sp["w"], sp["h"], sp.get("dx", 0.0), sp.get("dy", 0.0)
        ring = hole_oval(cx + dx, cy + dy, cw, ch) if k == "oval" else hole_rect(cx + dx, cy + dy, cw, ch, sp.get("chamfer", 0.0))
    elif isinstance(sp, (tuple, list)) and sp and isinstance(sp[0], str):
        ring = hole_oval(cx, cy, sp[1], sp[2]) if sp[0] == "oval" else hole_rect(cx, cy, sp[1], sp[2], sp[3] if len(sp) > 3 else 0.0)
    else:
        pts = _clean_poly(sp)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        ring = pts if (min(xs) > 0.5 and max(xs) < pw - 0.5 and min(ys) > 0.5 and max(ys) < ph - 0.5) else [(cx + p[0], cy + p[1]) for p in pts]
    return _tf(ring, fr) if fr else _clean_poly(ring)


def _match_override(label: str, table: Dict[str, object]):
    if label in table: return table[label]
    keys = [k for k in table if k and label.startswith(k)] or [k for k in table if k and k in label]
    return table[max(keys, key=len)] if keys else None

def _ext(pieces, hinges, angles, tag, a, b, nx, ny, dist, ang=None):
    ao, bo = (a[0] + nx * dist, a[1] + ny * dist), (b[0] + nx * dist, b[1] + ny * dist)
    pieces[tag] = _clean_poly([a, b, bo, ao]); hinges.append((f"{tag}_Hinge", a, b))
    if ang is not None: angles[f"{tag}_Hinge"] = ang
    return ao, bo

def _add_glue_flap(pieces, hinges, angles, glues, fr0, h: float, tp: float, gw: float, turn: float, yt0: float = 0.0) -> None:
    el = math.hypot(tp, h - yt0); nx, ny, tx, ty = -(h - yt0) / el, -tp / el, -tp / el, (h - yt0) / el
    tl, bl, ch = (tp + (yt0 / h) * tp if abs(tp) > 1e-9 else 0.0, yt0), (0.0, h), min(gw * 0.4, el * 0.15)
    pieces["GlueFlap"] = _tf([tl, (tl[0] + nx * gw + tx * ch, tl[1] + ny * gw + ty * ch),
                              (bl[0] + nx * gw - tx * ch, bl[1] + ny * gw - ty * ch), bl], fr0)
    hinges.append(("Hinge_Glue", _tr(tl, fr0), _tr(bl, fr0))); angles["Hinge_Glue"] = turn
    glues.append((_tr((tl[0] + nx * gw * 0.5, tl[1] + ny * gw * 0.5 + ch), fr0),
                  _tr((bl[0] + nx * gw * 0.5, bl[1] + ny * gw * 0.5 - ch), fr0), "Side_Glue"))


def build_assembled(
    name: str, pieces: Dict[str, Sequence[Point]], hinges: Sequence[Tuple[str, Point, Point]], *,
    thickness: float = 0.45, substrate: str = "folding-boxboard-fbb",
    angle_overrides: Optional[Dict[str, float]] = None, crease_overrides: Optional[Dict[str, CreaseType]] = None,
    cutouts: Sequence[Sequence[Point]] = (), glue_lines: Sequence[Tuple] = (), slits: Sequence[Tuple] = (),
    slit_reason: str = "clean-room structural relief", geometry_note: Optional[str] = None,
) -> OrigamiCreasePattern:
    """Assemble pieces and hinges into a validated OrigamiCreasePattern."""
    if not isinstance(name, str) or not name or substrate not in SUBSTRATE_MATERIALS:
        raise ValueError(f"Invalid name or substrate: {name!r}, {substrate!r}")
    cp = OrigamiCreasePattern(name, _num("thickness", thickness, nonneg=True), substrate=substrate)
    assemble_blank(cp, pieces, hinges, slit_reason)
    cp.substrate, cp.geometry_note = substrate, geometry_note
    for c in cp.creases:
        if c.crease_type in FOLD_TYPES:
            if angle_overrides and (val := _match_override(c.label, angle_overrides)) is not None:
                c.target_angle_deg = _num("angle_override", val)
            if crease_overrides and (ct := _match_override(c.label, crease_overrides)) is not None:
                kind = ct if isinstance(ct, CreaseType) else CreaseType(ct)
                if kind not in FOLD_TYPES: raise ValueError(f"Invalid crease override: {ct!r}")
                c.crease_type = kind
    for idx, ring in enumerate(cutouts):
        pts = _clean_poly(ring)
        for a, b in zip(pts, [*pts[1:], pts[0]]):
            cp.add_crease(Point2D(*a), Point2D(*b), CreaseType.CUT, 0.0, f"Cutout_{idx}")
    for idx, it in enumerate(glue_lines):
        p, q, lbl = (it[0], it[1], it[2] if len(it) > 2 else f"Glue_{idx}") if len(it) in (2, 3) else ((it[0], it[1]), (it[2], it[3]), it[4] if len(it) > 4 else f"Glue_{idx}")
        cp.add_crease(Point2D(*p), Point2D(*q), CreaseType.GLUE, 0.0, lbl)
    for it in slits:
        p, q, lbl = (it[0], it[1], it[2]) if len(it) in (3, 4) else ((it[0], it[1]), (it[2], it[3]), it[4])
        reason = it[3] if len(it) == 4 else slit_reason
        if lbl in cp.cut_slits or not reason: raise ValueError(f"Invalid or duplicate slit: {lbl!r}")
        cp.cut_slits[lbl] = reason; cp.add_crease(Point2D(*p), Point2D(*q), CreaseType.CUT, 0.0, lbl)
    return cp


def __getattr__(name: str):
    if name in ("make_prism_strip", "make_tray_shell", "make_card_carrier"):
        from origami_cad import specimen_builders
        return getattr(specimen_builders, name)
    raise AttributeError(name)
