"""Series I Folding Box specimens 1-14 (clean-room parametric cartons)."""
from typing import Any, Callable, Dict, Tuple

from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.packaging_crash_lock import generate_crash_lock_box
from origami_cad.packaging_pillow import generate_pillow_box
from origami_cad.specimen_builders import make_prism_strip, make_tray_shell
from origami_cad.specimen_primitives import hole_rect


def add_header_slot(cp: OrigamiCreasePattern, slot_w: float, slot_h: float, offset_y: float = 13.0) -> OrigamiCreasePattern:
    """Add a centered chamfered hang-slot cutout inside TopHeader."""
    hinge = next(c for c in cp.creases if c.label == "TopHeader_Hinge")
    cx = 0.5 * (hinge.p1.x + hinge.p2.x)
    cy = 0.5 * (hinge.p1.y + hinge.p2.y) - offset_y
    ring = hole_rect(cx, cy, slot_w, slot_h, min(slot_w, slot_h) * 0.35)
    for a, b in zip(ring, [*ring[1:], ring[0]]):
        cp.add_crease(Point2D(*a), Point2D(*b), CreaseType.CUT, 0.0, "HangSlot")
    return cp


def _build_prism(cfg: Dict[str, Any]) -> OrigamiCreasePattern:
    cp = make_prism_strip(cfg["name"], cfg["widths"], cfg["height"], **cfg["kw"])
    if "slot" in cfg:
        sw, sh, oy = cfg["slot"]
        add_header_slot(cp, sw, sh, oy)
    return cp


def _build_tray(cfg: Dict[str, Any]) -> OrigamiCreasePattern:
    return make_tray_shell(cfg["name"], cfg["w"], cfg["d"], cfg["h"], **cfg["kw"])


def _build_auto_lock() -> OrigamiCreasePattern:
    cp = generate_crash_lock_box(width=95.0, depth=70.0, height=130.0)
    cp.substrate = "folding-boxboard-fbb"
    cp.geometry_note = (
        "locked-seams-partial · 4 crash-lock bottom diagonal seams frozen for "
        "rigid-tree preview; physical auto-lock erection flexes bottom gussets."
    )
    return cp


def _build_pillow() -> OrigamiCreasePattern:
    cp = generate_pillow_box(width=115.0, depth=38.0, height=130.0)
    cp.substrate = "folding-boxboard-fbb"
    cp.geometry_note = (
        "chordal 6-segment end flaps and 12-segment gusset curves; "
        "rigid-hinge preview approximates coupled elastic paperboard curvature."
    )
    return cp


def _make_factory(slug: str, builder: Callable[[], OrigamiCreasePattern]) -> Callable[[], OrigamiCreasePattern]:
    def _fn() -> OrigamiCreasePattern:
        return builder()

    _fn.__name__ = f"build_{slug.replace('-', '_')}"
    return _fn


_A1_ROWS: Tuple[Tuple[str, str, str, Dict[str, Any]], ...] = (
    ("angled-side-box", "Angled Side Folding Box", "prism", {
        "name": "AngledSideBox_94x68x112", "widths": (68.0, 94.0, 68.0, 94.0), "height": 112.0,
        "kw": dict(taper=14.0, top_style="tuck", bot_style="snap-123", top_h=24.0, bot_h=24.0,
                   geometry_note="Tapered 4-panel folding carton (taper=14 mm) with tilt-compensated tuck lid and 1-2-3 snap base."),
    }),
    ("angled-side-box-handle", "Angled Side Box with Handle", "prism", {
        "name": "AngledSideHandleBox_102x74x150", "widths": (74.0, 102.0, 74.0, 102.0), "height": 150.0,
        "kw": dict(taper=16.0, top_style="handle", bot_style="snap-123", top_h=38.0, bot_h=24.0,
                   geometry_note="Tapered 4-panel gable handle carrier (taper=16 mm) with ridge grip aperture and 1-2-3 snap base."),
    }),
    ("auto-lock-bottom-box", "Auto-Lock Bottom Box", "fn", {"fn": _build_auto_lock}),
    ("chamfered-cube", "Chamfered Cube Display", "prism", {
        "name": "ChamferedCube_65x22x96", "widths": (65.0, 22.0, 65.0, 22.0, 65.0, 22.0, 65.0, 22.0),
        "height": 96.0, "kw": dict(top_style="tuck", bot_style="sealed", top_h=26.0, bot_h=22.0,
                                   panel_cutouts={0: ("rect", 38.0, 48.0, 4.0)},
                                   geometry_note="8-panel chamfered display column with front window aperture, tuck top, and sealed base."),
    }),
    ("compound-simplex-box", "Compound Simplex Gift Box", "tray", {
        "name": "CompoundSimplexBox_125x90x36", "w": 125.0, "d": 90.0, "h": 36.0,
        "kw": dict(thickness=0.5, substrate="spot-uv-coated", lid_mode="flip-hinged", cuff_h=12.0,
                   geometry_note="Compound simplex tray with 12 mm 180-deg zero-clearance perimeter cuff, flip-hinged lid, and 22 mm tuck."),
    }),
    ("curved-side-box", "Curved Side Box", "prism", {
        "name": "CurvedSideBox_96x64x112", "widths": (64.0, 96.0, 64.0, 96.0), "height": 112.0,
        "kw": dict(taper=6.0, top_style="arch", bot_style="arch", top_h=28.0, bot_h=28.0,
                   geometry_note="chordal 6-segment parabolic arch closures; rigid-hinge preview approximates elastic curved ends."),
    }),
    ("curved-side-box-ii", "Cathedral Curved Side Box", "prism", {
        "name": "CathedralCurvedBox_92x58x145", "widths": (58.0, 92.0, 58.0, 92.0), "height": 145.0,
        "kw": dict(taper=8.0, top_style="arch", bot_style="tuck", top_h=44.0, bot_h=22.0,
                   geometry_note="cathedral chordal 6-segment tall arch crown; rigid-hinge preview approximates elastic curved closure."),
    }),
    ("double-folding-box", "Double-Folding Twin-Chamber Box", "tray", {
        "name": "DoubleFoldingBox_144x88x36", "w": 144.0, "d": 88.0, "h": 36.0,
        "kw": dict(thickness=0.5, substrate="folding-boxboard-fbb", lid_mode="trifold", divider=2,
                   geometry_note="Double-folding twin-chamber tray with dual floor divider slots and 3-panel trifold wrap cover."),
    }),
    ("house-box", "Gable House Carton", "prism", {
        "name": "HouseBox_108x78x105", "widths": (78.0, 108.0, 78.0, 108.0), "height": 105.0,
        "kw": dict(top_style="gable", bot_style="snap-123", top_h=46.0, bot_h=26.0,
                   panel_cutouts={1: ("rect", 48.0, 44.0, 5.0)},
                   geometry_note="4-panel gable house carton with front window cutout, staggered roof ridges, and 1-2-3 snap base."),
    }),
    ("hanging-smartphone-case-box", "Hanging Peg Case Carton", "prism", {
        "name": "HangingPhoneBox_78x18x155", "widths": (18.0, 78.0, 18.0, 78.0), "height": 155.0,
        "kw": dict(top_style="display", bot_style="tuck", top_h=34.0, bot_h=18.0,
                   panel_cutouts={1: {"kind": "rect", "w": 46.0, "h": 70.0, "chamfer": 4.0, "dy": 14.0}},
                   geometry_note="Slim peg-hook display sleeve carton with window aperture, arch header, chamfered hang slot, and tuck base."),
        "slot": (26.0, 7.0, 13.0),
    }),
    ("1-piece-double-wall-folding-box", "1-Piece Double-Wall Box", "prism", {
        "name": "OnePieceDoubleWall_140x100x65", "widths": (100.0, 140.0, 100.0, 140.0), "height": 65.0,
        "kw": dict(top_style="double-wall", bot_style="sealed", top_h=28.0, bot_h=24.0,
                   geometry_note="1-piece double-wall carton with 90-deg rim/drop rollover collar and sealed base."),
    }),
    ("1-piece-tuck-box-insert", "1-Piece Tuck Box with Insert", "tray", {
        "name": "OnePieceTuckInsert_118x82x36", "w": 118.0, "d": 82.0, "h": 36.0,
        "kw": dict(thickness=0.5, substrate="folding-boxboard-fbb", lid_mode="flip-hinged", divider=1,
                   geometry_note="1-piece folding tuck tray with integral central floor divider slot and rear flip-hinged lid."),
    }),
    ("1-piece-tuck-box-slotted-insert", "1-Piece Tuck Box with Slotted Insert", "tray", {
        "name": "OnePieceTuckSlotted_132x86x38", "w": 132.0, "d": 86.0, "h": 38.0,
        "kw": dict(thickness=0.5, substrate="folding-boxboard-fbb", lid_mode="segmented-flip", divider=2,
                   geometry_note="1-piece slotted tray with twin floor divider slots and dual-leaf segmented flip lid."),
    }),
    ("pillow-box", "Classic Pillow Box", "fn", {"fn": _build_pillow}),
)


def build_from_rows(
    rows: Tuple[Tuple[str, str, str, Dict[str, Any]], ...],
) -> Tuple[Tuple[str, str, str, str, Callable[[], OrigamiCreasePattern]], ...]:
    """Convert compact configuration rows into registry entries."""
    out = []
    for slug, label, kind, cfg in rows:
        if kind == "prism":
            builder = lambda c=cfg: _build_prism(c)
        elif kind == "tray":
            builder = lambda c=cfg: _build_tray(c)
        else:
            builder = cfg["fn"]
        out.append((slug, label, "folding", "Series I", _make_factory(slug, builder)))
    return tuple(out)


SPECIMEN_FOLDING_A1 = build_from_rows(_A1_ROWS)
