"""Clean-room parametric 4-panel tuck-top carton with 1-2-3 snap-lock bottom."""
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.packaging_constraints import size_label, validate_glue_flap
from origami_cad.packaging_fefco_helpers import assemble_blank, rect, validate_box_inputs


def generate_tuck_123_bottom(
    width: float = 80.0,
    depth: float = 60.0,
    height: float = 110.0,
    thickness: float = 0.5,
) -> OrigamiCreasePattern:
    """Generate a tuck-top folding carton with true geometric 1-2-3 snap-lock bottom.

    Body panels along X: SideTab -> LeftPanel -> FrontPanel -> RightPanel -> BackPanel.
    Top features a tuck lid with chamfered tab on FrontPanel plus dust flaps on side
    walls; bottom combines a primary anchor flap (BackPanel), twin side-retainer ears
    (LeftPanel and RightPanel), and a wedge locking flap (FrontPanel).
    """
    validate_box_inputs(width, depth, height, thickness)
    cp = OrigamiCreasePattern(
        f"Tuck123Bottom_{size_label(width)}x{size_label(depth)}x{size_label(height)}",
        thickness,
    )
    allow = cp.compute_crease_allowance(90.0)
    w = float(width) + allow
    d = float(depth) + allow
    h = float(height)

    glue_w = min(15.0, round(w * 0.35, 4))
    validate_glue_flap(glue_w, w)
    slot = min(2.0 * float(thickness) + 1.0, min(w, d) * 0.15)
    caliper_relief = min(max(0.5, 2.0 * float(thickness)), min(w, d) * 0.1)

    x0 = 0.0
    x_glue = glue_w
    x_left = x_glue + d
    x_front = x_left + w
    x_right = x_front + d
    x_back = x_right + w

    chamfer = min(glue_w * 0.4, h * 0.15)
    pieces = {
        "SideTab": [(x_glue, 0.0), (x0, chamfer), (x0, h - chamfer), (x_glue, h)],
        "LeftPanel": rect(x_glue, 0.0, x_left, h),
        "FrontPanel": rect(x_left, 0.0, x_front, h),
        "RightPanel": rect(x_front, 0.0, x_right, h),
        "BackPanel": rect(x_right, 0.0, x_back, h),
    }
    hinges = [
        ("Hinge_SideTab", (x_glue, 0.0), (x_glue, h)),
        ("Hinge_LeftFront", (x_left, 0.0), (x_left, h)),
        ("Hinge_FrontRight", (x_front, 0.0), (x_front, h)),
        ("Hinge_RightBack", (x_right, 0.0), (x_right, h)),
    ]

    # Top closure: dust flaps on side panels, tuck lid + tuck tab on FrontPanel
    dust_h = min(d * 0.65, w * 0.45)
    for name, xa, xb in (("Left", x_glue, x_left), ("Right", x_front, x_right)):
        fx0, fx1 = xa + slot * 0.5, xb - slot * 0.5
        bev = min(dust_h * 0.25, (fx1 - fx0) * 0.2)
        pieces[f"TopDust_{name}"] = [(fx0, 0.0), (fx0 + bev, -dust_h), (fx1 - bev, -dust_h), (fx1, 0.0)]
        hinges.append((f"TopDustHinge_{name}", (fx0, 0.0), (fx1, 0.0)))

    lx0, lx1 = x_left + slot * 0.5, x_front - slot * 0.5
    tuck_h = max(min(18.0, d * 0.4), min(8.0, d * 0.3))
    t_bev = min(tuck_h * 0.35, (lx1 - lx0) * 0.15)
    pieces["TopLid"] = rect(lx0, -d, lx1, 0.0)
    pieces["TopTuck"] = [(lx0, -d), (lx0 + t_bev, -d - tuck_h), (lx1 - t_bev, -d - tuck_h), (lx1, -d)]
    hinges.append(("TopLid_Hinge", (lx0, 0.0), (lx1, 0.0)))
    hinges.append(("TopTuck_Hinge", (lx0, -d), (lx1, -d)))

    # 1-2-3 Bottom Step 1: Primary anchor flap on BackPanel
    ax0, ax1 = x_right + slot * 0.5, x_back - slot * 0.5
    a_span = ax1 - ax0
    a_cx = (ax0 + ax1) * 0.5
    anchor_d = d * 0.68
    sh_d = d * 0.44
    neck_half = a_span * 0.20
    head_half = neck_half + min(4.0, a_span * 0.08)
    a_bev = min(sh_d * 0.25, (a_span - 2.0 * head_half) * 0.3)
    pieces["BottomAnchor"] = [
        (ax0, h),
        (ax1, h),
        (ax1 - a_bev, h + sh_d),
        (a_cx + neck_half, h + sh_d),
        (a_cx + head_half, h + anchor_d),
        (a_cx - head_half, h + anchor_d),
        (a_cx - neck_half, h + sh_d),
        (ax0 + a_bev, h + sh_d),
    ]
    hinges.append(("BottomAnchor_Hinge", (ax0, h), (ax1, h)))

    # 1-2-3 Bottom Step 2: Twin side-retainer ear panels on LeftPanel and RightPanel
    ear_deep = min(w * 0.46, d * 0.85)
    ear_short = ear_deep * 0.56
    for side, xa, xb, anchor_on_left in (
        ("Left", x_glue, x_left, True),
        ("Right", x_front, x_right, False),
    ):
        ex0, ex1 = xa + slot * 0.5, xb - slot * 0.5
        e_span = ex1 - ex0
        e_bev = min(ear_short * 0.25, e_span * 0.15)
        hook_x = ex0 + e_span * 0.54 if anchor_on_left else ex1 - e_span * 0.54
        if anchor_on_left:
            poly = [
                (ex0, h),
                (ex1, h),
                (ex1 - e_bev, h + ear_short),
                (hook_x + caliper_relief, h + ear_short),
                (hook_x, h + ear_deep),
                (ex0 + e_bev, h + ear_deep),
            ]
        else:
            poly = [
                (ex0, h),
                (ex1, h),
                (ex1 - e_bev, h + ear_deep),
                (hook_x, h + ear_deep),
                (hook_x - caliper_relief, h + ear_short),
                (ex0 + e_bev, h + ear_short),
            ]
        pieces[f"BottomEar_{side}"] = poly
        hinges.append((f"BottomEarHinge_{side}", (ex0, h), (ex1, h)))

    # 1-2-3 Bottom Step 3: Wedge locking bottom panel on FrontPanel
    wx0, wx1 = x_left + slot * 0.5, x_front - slot * 0.5
    w_span = wx1 - wx0
    w_cx = (wx0 + wx1) * 0.5
    wedge_d = d * 0.72
    w_sh_d = d * 0.42
    tip_half = w_span * 0.16
    base_half = tip_half + min(6.0, w_span * 0.12) + caliper_relief * 0.5
    w_bev = min(w_sh_d * 0.25, (w_span - 2.0 * base_half) * 0.3)
    pieces["BottomWedge"] = [
        (wx0, h),
        (wx1, h),
        (wx1 - w_bev, h + w_sh_d),
        (w_cx + base_half, h + w_sh_d),
        (w_cx + tip_half, h + wedge_d),
        (w_cx - tip_half, h + wedge_d),
        (w_cx - base_half, h + w_sh_d),
        (wx0 + w_bev, h + w_sh_d),
    ]
    hinges.append(("BottomWedge_Hinge", (wx0, h), (wx1, h)))

    assemble_blank(
        cp,
        pieces,
        hinges,
        "Relief slit separating adjacent top or 1-2-3 bottom flaps.",
    )

    glue_inset = max(0.05, min(2.0, (h - 2.0 * chamfer) * 0.2))
    cp.add_crease(
        Point2D(glue_w * 0.5, chamfer + glue_inset),
        Point2D(glue_w * 0.5, h - chamfer - glue_inset),
        CreaseType.GLUE,
        0.0,
        "SideTab_Glue",
    )

    cp.substrate = "folding-boxboard-fbb"
    cp.glue_flap_width = glue_w
    cp.caliper_relief_mm = caliper_relief
    return cp
