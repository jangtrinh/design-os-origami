"""Clean-room two-piece rigid set-up box (V-grooved greyboard base and telescoping lid)."""
import math
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.packaging_constraints import size_label
from origami_cad.packaging_fefco_helpers import assemble_blank, rect, validate_box_inputs


def _validate_nonneg(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number in mm")
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and >= 0 mm")
    return float(value)


def _validate_pos(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number in mm")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive size in mm")
    return float(value)


def _build_vgroove_tray(
    name: str,
    inner_w: float,
    inner_d: float,
    inner_h: float,
    thickness: float,
    turn_in: float,
    clearance_mm: float,
) -> OrigamiCreasePattern:
    """Build a 5-panel V-grooved rigid greyboard tray blank (floor + 4 walls)."""
    cp = OrigamiCreasePattern(name, thickness)
    w, d, h = float(inner_w), float(inner_d), float(inner_h)
    pieces = {
        "Floor": rect(0.0, 0.0, w, d),
        "WallBack": rect(0.0, -h, w, 0.0),
        "WallFront": rect(0.0, d, w, d + h),
        "WallLeft": rect(-h, 0.0, 0.0, d),
        "WallRight": rect(w, 0.0, w + h, d),
    }
    hinges = [
        ("VGroove_Back", (0.0, 0.0), (w, 0.0)),
        ("VGroove_Front", (0.0, d), (w, d)),
        ("VGroove_Left", (0.0, 0.0), (0.0, d)),
        ("VGroove_Right", (w, 0.0), (w, d)),
    ]
    assemble_blank(
        cp,
        pieces,
        hinges,
        "V-grooved rigid greyboard open corner.",
    )

    inset_w = min(4.0, w * 0.2)
    inset_d = min(4.0, d * 0.2)
    inset_h = min(4.0, h * 0.2)
    cp.add_crease(
        Point2D(inset_w, -h + inset_h),
        Point2D(w - inset_w, -h + inset_h),
        CreaseType.GLUE,
        0.0,
        "Overwrap_Back",
    )
    cp.add_crease(
        Point2D(inset_w, d + h - inset_h),
        Point2D(w - inset_w, d + h - inset_h),
        CreaseType.GLUE,
        0.0,
        "Overwrap_Front",
    )
    cp.add_crease(
        Point2D(-h + inset_h, inset_d),
        Point2D(-h + inset_h, d - inset_d),
        CreaseType.GLUE,
        0.0,
        "Overwrap_Left",
    )
    cp.add_crease(
        Point2D(w + h - inset_h, inset_d),
        Point2D(w + h - inset_h, d - inset_d),
        CreaseType.GLUE,
        0.0,
        "Overwrap_Right",
    )

    cp.substrate = "rigid-greyboard-plus-wrap"
    cp.overwrap_turn_in_mm = turn_in
    cp.inner_width_mm = w
    cp.inner_depth_mm = d
    cp.inner_height_mm = h
    cp.clearance_mm = clearance_mm
    cp.v_groove_deg = 90.0
    return cp


def generate_rigid_2piece_box(
    width: float = 100.0,
    depth: float = 80.0,
    height: float = 50.0,
    thickness: float = 1.5,
    lid_height: float | None = None,
    clearance_mm: float = 1.0,
) -> tuple[OrigamiCreasePattern, OrigamiCreasePattern]:
    """Generate (base_cp, lid_cp) for a 2-piece telescoping rigid greyboard set-up box.

    The lid inner cavity expands by 2 * thickness + clearance_mm on both horizontal axes
    to fit over the rigid base walls and outer wrap plies.
    """
    validate_box_inputs(width, depth, height, thickness)
    clr = _validate_nonneg("clearance_mm", clearance_mm)
    lid_h = (
        max(18.0, round(float(height) * 0.45, 2))
        if lid_height is None
        else _validate_pos("lid_height", lid_height)
    )
    turn_in = max(12.0, round(float(thickness) * 10.0, 1))
    lid_inner_w = float(width) + 2.0 * float(thickness) + clr
    lid_inner_d = float(depth) + 2.0 * float(thickness) + clr

    stem = f"{size_label(width)}x{size_label(depth)}x{size_label(height)}"
    base_cp = _build_vgroove_tray(
        f"RigidBoxBase_{stem}",
        float(width),
        float(depth),
        float(height),
        float(thickness),
        turn_in,
        clr,
    )
    lid_cp = _build_vgroove_tray(
        f"RigidBoxLid_{stem}",
        lid_inner_w,
        lid_inner_d,
        lid_h,
        float(thickness),
        turn_in,
        clr,
    )
    return base_cp, lid_cp
