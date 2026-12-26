"""Series I Folding Box specimens 15-28 (clean-room parametric cartons)."""
import math
from typing import Any, Dict, Tuple

from origami_cad.geometry import CreaseType, OrigamiCreasePattern
from origami_cad.geometry_allowance import panel_allowance
from origami_cad.packaging_diamond import generate_diamond_faceted_box
from origami_cad.specimen_builders import _prism_flap, make_prism_strip
from origami_cad.specimen_folding_a1 import build_from_rows
from origami_cad.specimen_primitives import _add_glue_flap, _frames, _tf, _tr, arch_cap, build_assembled, hole_rect


def _build_tapered_display() -> OrigamiCreasePattern:
    """Build tapered countertop display carton with stepped front and snap-123 bottom."""
    widths, h, taper, cal = (70.0, 96.0, 70.0, 96.0), 112.0, 12.0, 0.45
    top_h, bot_h, gw = 30.0, 26.0, 12.0
    st = (taper / h) / math.tan(math.pi / 4.0)
    turn, alpha = math.degrees(math.acos(max(-1.0, min(1.0, st * st)))), math.degrees(math.asin(st))
    ws = [w + panel_allowance(cal, turn) for w in widths]
    frs, slot, drop = _frames(ws, h, taper), min(2.0 * cal + 1.0, min(ws) * 0.14), min(top_h, h * 0.38)
    yt = (0.0, drop, drop, 0.0, 0.0)
    pieces, hinges, angles, creases, cuts, glues = {}, [], {}, {}, [], []
    _add_glue_flap(pieces, hinges, angles, glues, frs[0], h, taper, gw, turn, yt[0])
    for i, (w, fr) in enumerate(zip(ws, frs)):
        tlx, trx = taper * (1.0 - yt[i] / h), w - taper * (1.0 - yt[i + 1] / h)
        pieces[f"Panel_{i}"] = _tf([(tlx, yt[i]), (trx, yt[i + 1]), (w, h), (0.0, h)], fr)
        if i > 0:
            hinges.append((f"WallHinge_{i}", _tr((tlx, yt[i]), fr), _tr((0.0, h), fr)))
            angles[f"WallHinge_{i}"] = turn
        if i == 3:
            fx0, fx1 = tlx + slot * 0.5, trx - slot * 0.5
            pieces["TopHeader"] = _tf(arch_cap(fx0, fx1, 0.0, -top_h, segs=6), fr)
            hinges.append(("TopHeader_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr)))
            creases["TopHeader_Hinge"], angles["TopHeader_Hinge"] = CreaseType.MOUNTAIN, 5.0
        _prism_flap(pieces, hinges, angles, creases, cuts, glues, f"Bot_{i}", fr, 0.0, w, h, 1.0,
                    bot_h, "snap-123", slot, ws[(i + 1) % 4], 4, i == 1, i == 3, 0.05, cal, alpha, i)
    cuts.append(_tf(hole_rect(0.5 * ws[1], 0.5 * (drop + h), 46.0, 34.0, 4.0), frs[1]))
    return build_assembled(
        "DisplayBox_96x70x112", pieces, hinges, thickness=cal, angle_overrides=angles,
        crease_overrides=creases, cutouts=cuts, glue_lines=glues,
        geometry_note="Tapered countertop display box (taper=12 mm) with stepped front rim, arch header, window cutout, and 1-2-3 snap base.",
    )


def _build_accordion_bellows() -> OrigamiCreasePattern:
    """Build 6-panel accordion bellows folding carton with twin inward side pleats."""
    cp = make_prism_strip(
        "ThreadedAccordionBox_48x110", (48.0,) * 6, 110.0, corner_angle=60.0,
        top_style="open", bot_style="sealed", bot_h=22.0,
        geometry_note="Bellows crease ratios (105 deg valley / -30 deg mountain pleats) form twin inward side bellows; rigid-hinge preview approximates elastic flex.",
    )
    for c in cp.creases:
        if c.label in ("Hinge_Glue", "WallHinge_1", "WallHinge_3", "WallHinge_4"):
            c.target_angle_deg = 105.0
        elif c.label in ("WallHinge_2", "WallHinge_5"):
            c.crease_type, c.target_angle_deg = CreaseType.MOUNTAIN, 30.0
    return cp


def _build_diamond() -> OrigamiCreasePattern:
    cp = generate_diamond_faceted_box(width=56.0, height=92.0, thickness=0.5)
    cp.substrate = "folding-boxboard-fbb"
    cp.geometry_note = "locked-seams-partial · 8 oblique diamond facet seams frozen for rigid-tree preview."
    return cp


_A2_ROWS: Tuple[Tuple[str, str, str, Dict[str, Any]], ...] = (
    ("pointed-cap-box", "Pointed Cap Billboard Box", "prism", {
        "name": "PointedCapBox_90x62x135", "widths": (62.0, 90.0, 62.0, 90.0), "height": 135.0,
        "kw": dict(taper=10.0, top_style="cap", bot_style="tuck", top_h=28.0, bot_h=22.0,
                   geometry_note="Tapered 4-panel billboard cap carton (taper=10 mm) with tilt-compensated cap lid and tuck base."),
    }),
    ("polygonal-box", "Hexagonal Pop-Open Box", "prism", {
        "name": "PolygonalHexBox_42x95", "widths": (42.0,) * 6, "height": 95.0,
        "kw": dict(corner_angle=60.0, top_style="tuck", bot_style="sealed", top_h=24.0, bot_h=22.0,
                   geometry_note="Hexagonal 6-panel pop-open carton with tuck lid and staggered sealed bottom flaps."),
    }),
    ("pyramid-box", "Elastic-Closure Pyramid Box", "prism", {
        "name": "PyramidBox_84x115", "widths": (84.0,) * 4, "height": 115.0,
        "kw": dict(taper=22.0, top_style="pyramid", bot_style="open", top_h=38.0, substrate="spot-uv-coated",
                   geometry_note="Tapered 4-panel pyramid carton (taper=22 mm) with open base and 4-facet apex closure."),
    }),
    ("pyramid-top-box", "Vertical Pyramid-Top Carton", "prism", {
        "name": "PyramidTopBox_76x130", "widths": (76.0,) * 4, "height": 130.0,
        "kw": dict(top_style="pyramid", bot_style="snap-123", top_h=54.0, bot_h=26.0,
                   geometry_note="Vertical 4-panel carton with 4-facet pyramid apex top and 1-2-3 snap-lock base."),
    }),
    ("long-box", "Drawbridge Long Presentation Box", "tray", {
        "name": "LongDrawbridgeBox_210x62x42", "w": 210.0, "d": 62.0, "h": 42.0,
        "kw": dict(thickness=0.55, substrate="spot-uv-coated", lid_mode="drawbridge",
                   geometry_note="Long presentation folding tray (210x62x42 mm) with 55-deg drop-front drawbridge wall."),
    }),
    ("triangular-box", "Inverted Triangular Lock Box", "prism", {
        "name": "TriangularLockBox_82x105", "widths": (82.0, 82.0, 82.0), "height": 105.0,
        "kw": dict(taper=14.0, top_style="lock", bot_style="sealed", top_h=30.0, bot_h=24.0,
                   geometry_note="Tapered 3-panel triangular lock carton (taper=14 mm) with frustum-compensated seams, lock top, and sealed base."),
    }),
    ("threaded-2piece-folding-box", "Accordion Threaded Folding Box", "fn", {"fn": _build_accordion_bellows}),
    ("faceted-diamond-box", "Faceted Diamond Carton", "fn", {"fn": _build_diamond}),
    ("twist-top-gift-box", "Twist-Top Wine Gift Box", "prism", {
        "name": "TwistTopGiftBox_46x260", "widths": (46.0,) * 6, "height": 260.0,
        "kw": dict(corner_angle=60.0, top_style="twist", bot_style="sealed", top_h=44.0, bot_h=24.0, substrate="spot-uv-coated",
                   geometry_note="Slender hexagonal bottle carton with 6-facet twisted apex crown (84-deg rigid-hinge preview) and sealed base."),
    }),
    ("bottle-carrier", "Micro-Flute Bottle Carrier", "prism", {
        "name": "BottleCarrier_92x190", "widths": (92.0,) * 4, "height": 190.0,
        "kw": dict(thickness=0.55, top_style="handle", bot_style="snap-123", top_h=52.0, bot_h=28.0, substrate="kraft-unbleached",
                   geometry_note="Tall micro-flute gable bottle carrier with oval handle grip, staggered ridges, and 1-2-3 snap base."),
    }),
    ("display-box", "Tapered Countertop Display Box", "fn", {"fn": _build_tapered_display}),
    ("pin-wheel-take-out-box", "Pin-Wheel Take-Out Pail", "prism", {
        "name": "PinWheelTakeOut_78x98", "widths": (78.0,) * 4, "height": 98.0,
        "kw": dict(thickness=0.45, taper=-18.0, top_style="lock", bot_style="sealed", top_h=30.0, bot_h=24.0,
                   geometry_note="Outward-flaring take-out pail (taper=-18 mm) with tilt-compensated pin-wheel lock top and sealed base."),
    }),
    ("hanging-faceted-window-box", "Hanging Faceted Window Box", "prism", {
        "name": "HangingFacetedBox_44x115", "widths": (44.0,) * 5, "height": 115.0,
        "kw": dict(corner_angle=72.0, top_style="display", bot_style="tuck", top_h=30.0, bot_h=24.0,
                   panel_cutouts={0: {"kind": "rect", "w": 24.0, "h": 42.0, "chamfer": 3.0, "dy": 10.0}},
                   geometry_note="Pentagonal 5-panel hanging display carton with window cutout, arch header, hang slot, and tuck base."),
        "slot": (18.0, 6.0, 12.0),
    }),
    ("slanted-tuck-box", "Slanted Low-Shelf Tuck Box", "prism", {
        "name": "SlantedTuckBox_90x65x115", "widths": (65.0, 90.0, 65.0, 90.0), "height": 115.0,
        "kw": dict(top_style="slant", bot_style="tuck", top_h=36.0, bot_h=22.0,
                   geometry_note="Slanted low-shelf display carton with rear-hinged slant-matched lid/tuck closure and bottom tuck."),
    }),
)

SPECIMEN_FOLDING_A2 = build_from_rows(_A2_ROWS)
