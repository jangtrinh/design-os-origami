"""Series I (12) clean-room rigid greyboard and wrap box specimens."""
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.packaging_rigid_box import generate_rigid_2piece_box
from origami_cad.specimen_builders import make_tray_shell
from origami_cad.specimen_primitives import hole_oval, hole_rect

SERIES, _CORE, _WRAP = "Series I", "rigid-greyboard-plus-wrap", "greyboard-wrap"
_DISC = "Single-blank tray/core net; companion lid/sleeve/insert pieces are specified by dimension and omitted from this single-blank export."


def _add_ring(cp: OrigamiCreasePattern, pts, label: str) -> None:
    for a, b in zip(pts, [*pts[1:], pts[0]]):
        cp.add_crease(Point2D(*a), Point2D(*b), CreaseType.CUT, 0.0, label)


def _add_slots(cp: OrigamiCreasePattern, w: float, d: float, t: float, count: int) -> None:
    """Add stepped floor divider slots so adjacent holes stay non-collinear for manifold export."""
    iw, idp, st = w * 0.72, d * 0.6, max(1.2, 2.0 * t + 0.4)
    for k in range(count):
        _add_ring(cp, hole_rect(0.5 * w - 0.5 * iw + iw * (k + 1) / (count + 1), 0.5 * d, st, idp - 4.0 * (count - 1 - k)), f"Cutout_Div_{k}")


def build_2_piece_rigid_box(width: float = 100.0, depth: float = 80.0, height: float = 50.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build the V-grooved rigid set-up base tray with telescoping lid pairing note."""
    base_cp, lid_cp = generate_rigid_2piece_box(width=width, depth=depth, height=height, thickness=thickness)
    base_cp.geometry_note = (
        f"V-grooved greyboard base tray ({width:.0f}x{depth:.0f}x{height:.0f} mm, {thickness:.1f} mm board, "
        f"{base_cp.overwrap_turn_in_mm:.0f} mm turn-in); telescoping lid spec {lid_cp.inner_width_mm:.1f}x"
        f"{lid_cp.inner_depth_mm:.1f}x{lid_cp.inner_height_mm:.1f} mm (+{lid_cp.clearance_mm:.1f} mm clearance). {_DISC}"
    )
    return base_cp


def build_collapsible_rigid_triangle_box(width: float = 120.0, depth: float = 104.0, wall_h: float = 55.0, thickness: float = 1.6) -> OrigamiCreasePattern:
    """Build a fold-flat collapsible triangular rigid greyboard shell."""
    return make_tray_shell(
        "CollapsibleRigidTriangleBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="triangle", corner_flaps=True,
        geometry_note=f"Fold-flat collapsible triangular greyboard shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {thickness:.1f} mm core) with articulated corner tabs; lid spec {width + 5:.0f}x{depth + 5:.0f}x22 mm. {_DISC}",
    )


def build_rigid_flip_top_box(width: float = 130.0, depth: float = 95.0, wall_h: float = 45.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build a V-grooved rigid flip-top box with rear-hinged lid and front tuck."""
    return make_tray_shell(
        "RigidFlipTopBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="flip-hinged", corner_flaps=False,
        geometry_note=f"Fixed-corner V-grooved rigid flip-top box ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {thickness:.1f} mm core) with rear-hinged lid and 22 mm tuck; inner liner spec 126x91x42 mm. {_DISC}",
    )


def build_wide_triangular_flip_top_box(width: float = 165.0, depth: float = 120.0, wall_h: float = 38.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build a wide shallow triangular rigid tray with hinged triangular flip lid."""
    return make_tray_shell(
        "WideTriangularFlipTopBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="triangle", lid_mode="flip-hinged",
        geometry_note=f"Wide shallow triangular rigid shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with rear-hinged triangular wrap lid and corner tabs. {_DISC}",
    )


def build_drawer_box(width: float = 115.0, depth: float = 85.0, wall_h: float = 34.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build an open inner rigid drawer core with 10 mm folded top cuff and thumb-pull eyelet."""
    cp = make_tray_shell(
        "RigidDrawerSleeveBox", width, depth, wall_h, thickness=thickness, substrate=_WRAP,
        shape="rect", lid_mode="cuff", cuff_h=10.0,
        geometry_note=f"Open inner rigid drawer core ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with 10 mm 180-deg zero-clearance top cuff and front thumb-pull eyelet; outer slipcase spec {width + 5:.0f}x{depth + 4:.0f}x{wall_h + 4:.0f} mm. {_DISC}",
    )
    _add_ring(cp, hole_oval(0.5 * width, depth + 0.5 * wall_h, min(24.0, width * 0.28), min(10.0, wall_h * 0.42), segs=12), "Cutout_Thumb")
    return cp


def build_buckle_box(width: float = 140.0, depth: float = 100.0, wall_h: float = 42.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build a segmented-flip rigid presentation box paired with front clasp hardware."""
    return make_tray_shell(
        "BuckleClosureRigidBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="segmented-flip",
        geometry_note=f"Rigid presentation shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with dual-panel segmented flip cover (50 mm + 50 mm leaves) for front clasp hardware. {_DISC}",
    )


def build_angled_cuff_ring_box(width: float = 64.0, depth: float = 64.0, wall_h: float = 38.0, thickness: float = 1.4, cuff_h: float = 16.0) -> OrigamiCreasePattern:
    """Build a compact chamfered ring box base with stepped shoulder cuff and center ring slot."""
    return make_tray_shell(
        "AngledCuffRingBox", width, depth, wall_h, thickness=thickness, substrate=_WRAP,
        shape="chamfered", lid_mode="cuff", cuff_h=cuff_h, divider=1,
        geometry_note=f"Chamfered rigid ring-box core ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with {cuff_h:.0f} mm 180-deg zero-clearance shoulder cuff and center ring slot; lid spec 68x68x24 mm. {_DISC}",
    )


def build_pedestal_box(width: float = 96.0, depth: float = 96.0, wall_h: float = 62.0, thickness: float = 1.6, cuff_h: float = 18.0) -> OrigamiCreasePattern:
    """Build a square pedestal rigid base with four-sided flanged ledge and skirt."""
    return make_tray_shell(
        "PedestalRigidBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="pedestal", cuff_h=cuff_h,
        geometry_note=f"Stepped pedestal display base ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with 4-sided {cuff_h:.0f} mm Ledge and Skirt collar; showcase lid spec 100x100x66 mm. {_DISC}",
    )


def build_drawbridge_box(width: float = 120.0, depth: float = 90.0, wall_h: float = 54.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build a drop-front drawbridge rigid tray with 55-deg hinged access wall."""
    return make_tray_shell(
        "DrawbridgeDropFrontBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="drawbridge",
        geometry_note=f"Drop-front drawbridge rigid tray ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with 55-deg hinged front access wall; top lid spec 124x94x26 mm. {_DISC}",
    )


def build_rigid_collapsible_box(width: float = 180.0, depth: float = 140.0, wall_h: float = 72.0, thickness: float = 1.8) -> OrigamiCreasePattern:
    """Build a large flat-pack collapsible rigid shell with locking corner flaps."""
    return make_tray_shell(
        "RigidCollapsibleBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="flip-hinged", corner_flaps=True,
        geometry_note=f"Large flat-pack collapsible rigid shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {thickness:.1f} mm board) with locking corner flaps, flip lid, and 22 mm tuck. {_DISC}",
    )


def build_cuff_box(width: float = 110.0, depth: float = 110.0, wall_h: float = 52.0, thickness: float = 1.5, cuff_h: float = 22.0) -> OrigamiCreasePattern:
    """Build a square rigid box with deep 22 mm folded perimeter shoulder cuff."""
    return make_tray_shell(
        "SteppedCuffRigidBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="cuff", cuff_h=cuff_h,
        geometry_note=f"Square neck-cuff rigid base ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with {cuff_h:.0f} mm 180-deg zero-clearance shoulder rim; lid spec 114x114x32 mm. {_DISC}",
    )


def build_2_tier_box(width: float = 150.0, depth: float = 110.0, wall_h: float = 64.0, thickness: float = 1.6, cuff_h: float = 14.0) -> OrigamiCreasePattern:
    """Build a 2-tier layered rigid tray with shoulder cuff and twin floor divider slots."""
    cp = make_tray_shell(
        "TwoTierLayeredRigidBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="cuff", divider=0, cuff_h=cuff_h,
        geometry_note=f"Two-tier rigid shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {cuff_h:.0f} mm 180-deg cuff, 2 floor slots); upper tray spec 145x105x26 mm and lid spec 154x114x30 mm. {_DISC}",
    )
    _add_slots(cp, width, depth, thickness, 2)
    return cp


SPECIMEN_RIGID_A = (
    ("2-piece-rigid-box", "2-Piece Rigid Set-Up Box", "rigid", SERIES, build_2_piece_rigid_box),
    ("collapsible-rigid-triangle-box", "Collapsible Rigid Triangle Box", "rigid", SERIES, build_collapsible_rigid_triangle_box),
    ("rigid-flip-top-box", "Rigid Flip-Top Box", "rigid", SERIES, build_rigid_flip_top_box),
    ("wide-triangular-flip-top-box", "Wide Triangular Flip-Top Box", "rigid", SERIES, build_wide_triangular_flip_top_box),
    ("drawer-box", "Rigid Drawer Sleeve Box", "rigid", SERIES, build_drawer_box),
    ("buckle-box", "Buckle Closure Rigid Box", "rigid", SERIES, build_buckle_box),
    ("angled-cuff-ring-box", "Angled Cuff Ring Box", "rigid", SERIES, build_angled_cuff_ring_box),
    ("pedestal-box", "Pedestal Rigid Box", "rigid", SERIES, build_pedestal_box),
    ("drawbridge-box", "Drawbridge Drop-Front Box", "rigid", SERIES, build_drawbridge_box),
    ("rigid-collapsible-box", "Rigid Collapsible Box", "rigid", SERIES, build_rigid_collapsible_box),
    ("cuff-box", "Stepped Cuff Rigid Box", "rigid", SERIES, build_cuff_box),
    ("2-tier-box", "2-Tier Layered Rigid Box", "rigid", SERIES, build_2_tier_box),
)
