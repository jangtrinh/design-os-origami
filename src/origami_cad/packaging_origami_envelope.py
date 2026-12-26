"""Clean-room zero-glue interlocking origami folded envelope / card carrier."""
import math
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.packaging_constraints import size_label
from origami_cad.packaging_fefco_helpers import assemble_blank, rect


def _validate_envelope_inputs(width: float, height: float, thickness: float) -> None:
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number in mm")
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite positive size in mm")
    if isinstance(thickness, bool) or not isinstance(thickness, (int, float)):
        raise TypeError("thickness must be a number in mm")
    if not math.isfinite(thickness) or thickness < 0:
        raise ValueError("thickness must be a finite caliper >= 0 mm")
    if min(width, height) <= 4.0 * max(thickness, 0.25):
        raise ValueError("width and height must leave room for interlocking flaps and slot")


def generate_origami_envelope(
    width: float = 110.0,
    height: float = 75.0,
    thickness: float = 0.35,
) -> OrigamiCreasePattern:
    """Generate a zero-glue interlocking folded card carrier envelope.

    A central pocket bed carries four 180-degree folded enclosing wings: left and right
    side wings fold inward first, the bottom wing folds up with a die-cut locking slot,
    and the top flap tucks its tapered tongue into the slot without adhesive.
    """
    validate_inputs = _validate_envelope_inputs
    validate_inputs(width, height, thickness)

    cp = OrigamiCreasePattern(
        f"OrigamiEnvelope_{size_label(width)}x{size_label(height)}",
        thickness,
    )
    allow = cp.compute_crease_allowance(180.0)
    w = float(width) + allow
    h = float(height) + allow

    wing_x = w * 0.54
    bevel_x = min(wing_x * 0.2, h * 0.14)
    bot_h = h * 0.64
    bevel_b = min(bot_h * 0.22, w * 0.12)
    top_h = h * 0.48
    tongue_h = h * 0.60
    bevel_t = min(top_h * 0.25, w * 0.14)
    tongue_w = w * 0.32
    cx = w * 0.5
    shoulder_w = tongue_w + bevel_t * 0.8

    pieces = {
        "PocketBed": rect(0.0, 0.0, w, h),
        "LeftWing": [(0.0, 0.0), (0.0, h), (-wing_x, h - bevel_x), (-wing_x, bevel_x)],
        "RightWing": [(w, 0.0), (w + wing_x, bevel_x), (w + wing_x, h - bevel_x), (w, h)],
        "BottomWing": [(0.0, h), (w, h), (w - bevel_b, h + bot_h), (bevel_b, h + bot_h)],
        "TopWing": [
            (0.0, 0.0),
            (bevel_t, -top_h),
            (cx - shoulder_w * 0.5, -top_h),
            (cx - tongue_w * 0.5, -tongue_h),
            (cx + tongue_w * 0.5, -tongue_h),
            (cx + shoulder_w * 0.5, -top_h),
            (w - bevel_t, -top_h),
            (w, 0.0),
        ],
    }
    hinges = [
        ("LeftWing_Hinge", (0.0, 0.0), (0.0, h)),
        ("RightWing_Hinge", (w, 0.0), (w, h)),
        ("BottomWing_Hinge", (0.0, h), (w, h)),
        ("TopWing_Hinge", (0.0, 0.0), (w, 0.0)),
    ]

    assemble_blank(
        cp,
        pieces,
        hinges,
        "Zero-glue wing separation slit.",
    )
    for crease in cp.creases:
        if crease.label.endswith("_Hinge"):
            crease.target_angle_deg = 180.0

    slot_h = min(max(1.5, 2.0 * float(thickness) + 0.8), bot_h * 0.15)
    slot_w = min(tongue_w + 2.0 * max(0.5, float(thickness)) + 1.0, (w - 2.0 * bevel_b) * 0.85)
    sy0 = h + h * 0.46 - slot_h * 0.5
    sy1 = sy0 + slot_h
    sx0 = cx - slot_w * 0.5
    sx1 = cx + slot_w * 0.5
    slot_ring = [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)]
    for a, b in zip(slot_ring, slot_ring[1:] + slot_ring[:1]):
        cp.add_crease(Point2D(*a), Point2D(*b), CreaseType.CUT, 0.0, "InterlockSlot")

    cp.substrate = "uncoated-cotton-cover-300gsm"
    cp.lock_slot_width = slot_w
    cp.lock_slot_height = slot_h
    cp.tongue_width = tongue_w
    return cp
