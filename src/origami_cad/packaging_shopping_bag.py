"""Clean-room parametric Euro shopping bag (gusseted retail tote) dieline generator."""
import math
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.packaging_constraints import size_label, validate_glue_flap
from origami_cad.packaging_fefco_helpers import assemble_blank, rect, validate_box_inputs


def _validate_positive(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number in mm")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite positive size in mm")
    return float(value)


def generate_euro_shopping_bag(
    width: float = 220.0,
    depth: float = 100.0,
    height: float = 280.0,
    thickness: float = 0.45,
    turn_top: float = 35.0,
) -> OrigamiCreasePattern:
    """Generate a gusseted Euro-tote shopping bag blank with turn-top cuff and base flaps.

    Panel sequence along X: GlueFlap -> Front -> LeftGusset (2 half-panels) -> Back
    -> RightGusset (2 half-panels). Each wall carries a 180-degree folded turn-top
    reinforcement cuff and 90-degree fold-under base flaps separated by corner relief slots.
    """
    validate_box_inputs(width, depth, height, thickness)
    turn_mm = _validate_positive("turn_top", turn_top)
    if turn_mm >= height:
        raise ValueError("turn_top must be smaller than height")

    cp = OrigamiCreasePattern(
        f"EuroShoppingBag_{size_label(width)}x{size_label(depth)}x{size_label(height)}",
        thickness,
    )
    allowance = cp.compute_crease_allowance(90.0)
    w = float(width) + allowance
    d = float(depth) + allowance
    h = float(height)
    half_d = d / 2.0

    glue_w = min(20.0, round(min(w * 0.25, half_d * 0.45), 4))
    validate_glue_flap(glue_w, half_d)
    slot = min(2.0 * thickness + 1.0, min(w, half_d) * 0.2)
    base_flap = min(d * 0.55, h * 0.5)
    side_base = min(d * 0.48, w * 0.35, h * 0.5)

    x_glue = glue_w
    x_front = x_glue + w
    x_lg_mid = x_front + half_d
    x_back = x_lg_mid + half_d
    x_right = x_back + w
    x_rg_mid = x_right + half_d
    x_end = x_rg_mid + half_d

    chamfer = min(glue_w * 0.4, h * 0.15)
    pieces = {
        "GlueFlap": [(x_glue, 0.0), (0.0, chamfer), (0.0, h - chamfer), (x_glue, h)],
        "Front": rect(x_glue, 0.0, x_front, h),
        "LeftGussetL": rect(x_front, 0.0, x_lg_mid, h),
        "LeftGussetR": rect(x_lg_mid, 0.0, x_back, h),
        "Back": rect(x_back, 0.0, x_right, h),
        "RightGussetL": rect(x_right, 0.0, x_rg_mid, h),
        "RightGussetR": rect(x_rg_mid, 0.0, x_end, h),
    }
    hinges = [
        ("Hinge_Glue", (x_glue, 0.0), (x_glue, h)),
        ("Hinge_Front_LG", (x_front, 0.0), (x_front, h)),
        ("Hinge_LG_Gusset", (x_lg_mid, 0.0), (x_lg_mid, h)),
        ("Hinge_LG_Back", (x_back, 0.0), (x_back, h)),
        ("Hinge_Back_RG", (x_right, 0.0), (x_right, h)),
        ("Hinge_RG_Gusset", (x_rg_mid, 0.0), (x_rg_mid, h)),
    ]

    panels = (
        ("Front", x_glue, x_front, base_flap),
        ("LeftGussetL", x_f := x_front, x_lg_mid, side_base),
        ("LeftGussetR", x_lg_mid, x_back, side_base),
        ("Back", x_back, x_right, base_flap),
        ("RightGussetL", x_right, x_rg_mid, side_base),
        ("RightGussetR", x_rg_mid, x_end, side_base),
    )
    del x_f

    pleat_deg = 10.0
    tan_pleat = math.tan(math.radians(pleat_deg))
    for name, xa, xb, b_depth in panels:
        fx0, fx1 = xa + slot / 2.0, xb - slot / 2.0
        span = fx1 - fx0
        t_bev = min(turn_mm * 0.25, span * 0.15)
        pieces[f"TurnTop_{name}"] = [
            (fx0, 0.0),
            (fx0 + t_bev, -turn_mm),
            (fx1 - t_bev, -turn_mm),
            (fx1, 0.0),
        ]
        hinges.append((f"TurnTopHinge_{name}", (fx0, 0.0), (fx1, 0.0)))

        b_bev = min(span * 0.32, max(b_depth * 0.22, b_depth * tan_pleat + 1.0))
        pieces[f"Base_{name}"] = [
            (fx0, h),
            (fx1, h),
            (fx1 - b_bev, h + b_depth),
            (fx0 + b_bev, h + b_depth),
        ]
        hinges.append((f"BaseHinge_{name}", (fx0, h), (fx1, h)))

    assemble_blank(
        cp,
        pieces,
        hinges,
        "Relief slit separating adjacent top cuff or base flaps.",
    )

    gusset_outer = {"Hinge_Glue", "Hinge_Front_LG", "Hinge_LG_Back", "Hinge_Back_RG"}
    gusset_center = {"Hinge_LG_Gusset", "Hinge_RG_Gusset"}
    for crease in cp.creases:
        if crease.label in gusset_outer:
            crease.target_angle_deg = 90.0 + pleat_deg
        elif crease.label in gusset_center:
            crease.crease_type = CreaseType.MOUNTAIN
            crease.target_angle_deg = 2.0 * pleat_deg
        elif crease.label.startswith("TurnTopHinge_"):
            crease.target_angle_deg = 180.0

    glue_inset = max(0.05, min(2.0, (h - 2.0 * chamfer) * 0.2))
    cp.add_crease(
        Point2D(glue_w * 0.5, chamfer + glue_inset),
        Point2D(glue_w * 0.5, h - chamfer - glue_inset),
        CreaseType.GLUE,
        0.0,
        "SideSeam_Glue",
    )

    cp.substrate = "fbb-250gsm-coated"
    cp.turn_top_mm = turn_mm
    cp.base_flap_mm = base_flap
    cp.glue_flap_width = glue_w
    cp.gusset_pleat_deg = pleat_deg
    return cp
