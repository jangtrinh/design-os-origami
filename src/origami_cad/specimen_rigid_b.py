"""Series II (12) clean-room rigid greyboard and wrap box specimens."""
from origami_cad.geometry import OrigamiCreasePattern
from origami_cad.specimen_builders import make_prism_strip, make_tray_shell
from origami_cad.specimen_primitives import hole_oval
from origami_cad.specimen_rigid_a import _DISC, _add_ring, _add_slots

SERIES, _CORE, _WRAP = "Series II", "rigid-greyboard-plus-wrap", "greyboard-wrap"


def build_ribbon_less_drawer_box(width: float = 125.0, depth: float = 78.0, wall_h: float = 32.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build a ribbon-less drawer tray with an oval thumb-pull cutout on the front wall."""
    cp = make_tray_shell(
        "ThumbNotchDrawerBox", width, depth, wall_h, thickness=thickness, substrate=_WRAP,
        shape="rect", lid_mode="drawer-sleeve",
        geometry_note=f"Ribbon-less rigid drawer tray ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with die-cut oval thumb grip on front wall; outer sleeve spec {width + 5:.0f}x{depth + 4:.0f}x{wall_h + 4:.0f} mm. {_DISC}",
    )
    _add_ring(cp, hole_oval(0.5 * width, depth + 0.5 * wall_h, min(26.0, width * 0.3), min(11.0, wall_h * 0.45), segs=12), "Cutout_Thumb")
    return cp


def build_pop_up_drawer_box(width: float = 135.0, depth: float = 88.0, wall_h: float = 40.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build a drop-front pop-up reveal drawer core with central divider slot."""
    return make_tray_shell(
        "PopUpRevealDrawerBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="drawbridge", divider=1,
        geometry_note=f"Pop-up reveal drawer core ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with 55-deg drop-front wall and center floor slot; outer sleeve spec {width + 5:.0f}x{depth + 4:.0f}x{wall_h + 4:.0f} mm. {_DISC}",
    )


def build_3_drawer_box(width: float = 120.0, depth: float = 95.0, wall_h: float = 96.0, thickness: float = 1.8) -> OrigamiCreasePattern:
    """Build a tall 3-tier cabinet rigid shell with segmented cover and 3 divider bays."""
    cp = make_tray_shell(
        "ThreeTierCabinetDrawerBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="segmented-flip", divider=0,
        geometry_note=f"Tall 3-tier cabinet rigid housing ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {thickness:.1f} mm board, 3 floor partition slots, segmented hinged cover); stacked inner drawer spec 114x89x28 mm. {_DISC}",
    )
    _add_slots(cp, width, depth, thickness, 3)
    return cp


def build_zig_zag_cuff_box(width: float = 120.0, depth: float = 104.0, wall_h: float = 48.0, thickness: float = 1.5, cuff_h: float = 15.0) -> OrigamiCreasePattern:
    """Build a hexagonal rigid tray with 15 mm stepped perimeter cuff flanges."""
    return make_tray_shell(
        "ZigZagSteppedCuffBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="hexagon", lid_mode="cuff", cuff_h=cuff_h,
        geometry_note=f"Hexagonal stepped-cuff rigid base ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {cuff_h:.0f} mm 180-deg zero-clearance cuff flanges); hexagonal lid spec {width + 4:.0f}x{depth + 4:.0f}x26 mm. {_DISC}",
    )


def build_obelisk_box(width: float = 84.0, depth: float = 84.0, wall_h: float = 135.0, thickness: float = 1.8) -> OrigamiCreasePattern:
    """Build a tapered 4-panel pyramid-crowned obelisk pillar rigid box."""
    return make_prism_strip(
        "ObeliskPillarRigidBox", [width, depth, width, depth], wall_h, thickness=thickness, substrate=_WRAP,
        taper=10.0, top_style="pyramid", bot_style="sealed", top_h=48.0, bot_h=28.0,
        geometry_note=f"Tapered 4-panel obelisk pillar ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, taper=10 mm) with pyramid crown and sealed base; outer hood spec 88x88x140 mm. {_DISC}",
    )


def build_rotating_ring_box(width: float = 76.0, depth: float = 68.0, wall_h: float = 36.0, thickness: float = 1.4) -> OrigamiCreasePattern:
    """Build a compact hexagonal presentation box with matched split hexagonal cover."""
    return make_tray_shell(
        "InteractiveRingPresentationBox", width, depth, wall_h, thickness=thickness, substrate=_WRAP,
        shape="hexagon", lid_mode="segmented-flip",
        geometry_note=f"Hexagonal ring presentation shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with matched dual-leaf split hexagonal cover; cam cradle spec 44x44x22 mm. {_DISC}",
    )


def build_chamfered_box(width: float = 130.0, depth: float = 130.0, wall_h: float = 50.0, thickness: float = 1.6, chamfer: float = 18.0) -> OrigamiCreasePattern:
    """Build a faceted 8-sided chamfered rigid box with matched flip-hinged lid."""
    return make_tray_shell(
        "FacetedChamferedRigidBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="chamfered", lid_mode="flip-hinged", chamfer=chamfer,
        geometry_note=f"Faceted chamfered rigid box ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {chamfer:.0f} mm 45-deg facets) with matched octagonal rear-hinged lid and corner relief tabs. {_DISC}",
    )


def build_trifold_box(width: float = 110.0, depth: float = 95.0, wall_h: float = 44.0, thickness: float = 1.5) -> OrigamiCreasePattern:
    """Build a trifold wing wrap-around rigid box shell."""
    return make_tray_shell(
        "TrifoldWingRigidBox", width, depth, wall_h, thickness=thickness, substrate=_WRAP,
        shape="rect", lid_mode="trifold",
        geometry_note=f"Trifold wing rigid tray ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with continuous hinged cover wrap, front drop wall, and 20 mm under-lip return. {_DISC}",
    )


def build_hinged_triangle_box(width: float = 110.0, depth: float = 96.0, wall_h: float = 62.0, thickness: float = 1.6) -> OrigamiCreasePattern:
    """Build a tall triangular fragrance rigid shell with matched split triangular cover."""
    return make_tray_shell(
        "HingedTriangularFragranceBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="triangle", lid_mode="segmented-flip",
        geometry_note=f"Tall triangular fragrance rigid shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm) with matched dual-leaf split triangular cover; bottle cradle spec omitted. {_DISC}",
    )


def build_box_ant_hill_insert(width: float = 126.0, depth: float = 104.0, wall_h: float = 46.0, thickness: float = 1.5, chamfer: float = 14.0) -> OrigamiCreasePattern:
    """Build a chamfered rigid tray with central floor slot for a conical pedestal insert."""
    return make_tray_shell(
        "RigidTrayConeInsert", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="chamfered", divider=1, chamfer=chamfer,
        geometry_note=f"Chamfered rigid presentation tray ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {chamfer:.0f} mm facets, central floor slot); cone insert spec 72x72x34 mm and lid spec 130x108x24 mm. {_DISC}",
    )


def build_box_chamfered_insert(width: float = 142.0, depth: float = 112.0, wall_h: float = 48.0, thickness: float = 1.6, cuff_h: float = 12.0, chamfer: float = 16.0) -> OrigamiCreasePattern:
    """Build a chamfered stepped-cuff rigid box paired with a chamfered frame insert."""
    return make_tray_shell(
        "RigidBoxChamferedFrameInsert", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="chamfered", lid_mode="cuff", cuff_h=cuff_h, chamfer=chamfer,
        geometry_note=f"Chamfered neck-cuff rigid shell ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {chamfer:.0f} mm facets, {cuff_h:.0f} mm 180-deg cuff); frame insert spec 138x108x18 mm and lid spec 146x116x26 mm. {_DISC}",
    )


def build_mug_box(width: float = 118.0, depth: float = 102.0, wall_h: float = 108.0, thickness: float = 1.8) -> OrigamiCreasePattern:
    """Build a deep protective rigid mug mailer with flip lid and twin retention slots."""
    cp = make_tray_shell(
        "ProtectedMugMailerRigidBox", width, depth, wall_h, thickness=thickness, substrate=_CORE,
        shape="rect", lid_mode="flip-hinged", divider=0,
        geometry_note=f"Deep protective rigid mug mailer ({width:.0f}x{depth:.0f}x{wall_h:.0f} mm, {thickness:.1f} mm board) with hinged flip lid, 22 mm tuck, and twin floor slots; cradle insert spec 114x98x96 mm. {_DISC}",
    )
    _add_slots(cp, width, depth, thickness, 2)
    return cp


SPECIMEN_RIGID_B = (
    ("ribbon-less-drawer-box", "Thumb-Notch Drawer Box", "rigid", SERIES, build_ribbon_less_drawer_box),
    ("pop-up-drawer-box", "Pop-Up Reveal Drawer Box", "rigid", SERIES, build_pop_up_drawer_box),
    ("3-drawer-box", "3-Tier Cabinet Drawer Box", "rigid", SERIES, build_3_drawer_box),
    ("zig-zag-cuff-box", "Zig-Zag Stepped Cuff Box", "rigid", SERIES, build_zig_zag_cuff_box),
    ("obelisk-box", "Obelisk Pillar Rigid Box", "rigid", SERIES, build_obelisk_box),
    ("rotating-ring-box", "Interactive Ring Presentation Box", "rigid", SERIES, build_rotating_ring_box),
    ("chamfered-box", "Faceted Chamfered Rigid Box", "rigid", SERIES, build_chamfered_box),
    ("trifold-box", "Trifold Wing Rigid Box", "rigid", SERIES, build_trifold_box),
    ("hinged-triangle-box", "Hinged Triangular Fragrance Box", "rigid", SERIES, build_hinged_triangle_box),
    ("box-ant-hill-insert", "Rigid Tray with Cone Insert", "rigid", SERIES, build_box_ant_hill_insert),
    ("box-chamfered-insert", "Rigid Box with Chamfered Frame Insert", "rigid", SERIES, build_box_chamfered_insert),
    ("mug-box", "Protected Mug Mailer Rigid Box", "rigid", SERIES, build_mug_box),
)
