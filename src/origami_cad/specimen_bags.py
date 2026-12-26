"""Clean-room parametric shopping bag specimens (Series I & II) on specimen_primitives."""
import math
from typing import Optional, Sequence, Tuple
from origami_cad.fold_kinematics import identity, multiply, rotation_about_axis, transform_point
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.geometry_allowance import panel_allowance
from origami_cad.packaging_shopping_bag import generate_euro_shopping_bag
from origami_cad.specimen_builders import make_prism_strip
from origami_cad.specimen_primitives import _add_glue_flap, _frames, _num, _resolve_cutout, _tf, _tr, arch_cap, build_assembled


def _euro_variant(name: str, w: float, d: float, h: float, t: float, turn: float, sub: str, note: str) -> OrigamiCreasePattern:
    cp = generate_euro_shopping_bag(width=w, depth=d, height=h, thickness=t, turn_top=turn)
    cp.name, cp.substrate, cp.geometry_note = name, sub, note
    return cp


def _solve_gusset_ao(ws, h: float, tp: float, frs, pleat_deg: float) -> float:
    axes = [(_tr((tp, 0.0), frs[i]), _tr((0.0, h), frs[i])) for i in range(6)]
    p5t, p5b = _tr((ws[5] - tp, 0.0), frs[5]), _tr((ws[5], h), frs[5])
    p0t, p0b = (*_tr((tp, 0.0), frs[0]), 0.0), (*_tr((0.0, h), frs[0]), 0.0)
    ao, am = 90.0 + pleat_deg, 2.0 * pleat_deg
    def err(a: float) -> float:
        m = identity()
        for k in range(1, 6): m = multiply(m, rotation_about_axis(axes[k], -am if k in (2, 5) else a))
        t, b = transform_point(m, p5t), transform_point(m, p5b)
        return sum((t[j] - p0t[j]) ** 2 + (b[j] - p0b[j]) ** 2 for j in range(3))
    for _ in range(12):
        e0, e1, e_1 = err(ao), err(ao + 1e-4), err(ao - 1e-4)
        h2 = (e1 - 2.0 * e0 + e_1) / 1e-8
        if abs(h2) <= 1e-12: break
        ao -= ((e1 - e_1) / 2e-4) / h2
    return ao


def _bag_blank(
    name: str, widths: Sequence[float], height: float, *, thickness: float = 0.45,
    substrate: str = "fbb-250gsm-coated", taper: float = 0.0, pleat_deg: float = 0.0,
    top_mode: str = "turn-top", top_h: float = 28.0, bot_h: float = 44.0, glue_w: float = 14.0,
    cutouts: Sequence[Tuple[int, object]] = (), flap_cutouts: Sequence[object] = (),
    stitch: bool = False, geometry_note: Optional[str] = None,
) -> OrigamiCreasePattern:
    n, h, cal, tp = len(widths), _num("height", height, pos=True), _num("thickness", thickness, nonneg=True), _num("taper", taper)
    th, bh, gw = _num("top_h", top_h, pos=True), _num("bot_h", bot_h, pos=True), _num("glue_w", glue_w, pos=True)
    fi, bi = (0, 3) if n == 6 else (0, 2)
    gusset = n == 6 and pleat_deg > 0.0
    turn = 90.0 + pleat_deg if gusset else 360.0 / n
    if not gusset and abs(tp) > 1e-9 and abs(tp / h) < math.tan(math.pi / n) - 1e-4:
        st = (tp / h) / math.tan(math.pi / n); turn = math.degrees(math.acos(max(-1.0, min(1.0, (1.0 - st * st) * math.cos(2.0 * math.pi / n) + st * st))))
    ws = [_num("w", w, pos=True) + panel_allowance(cal, min(turn, 180.0)) for w in widths]
    frs, slot, bevx = _frames(ws, h, tp), min(2.0 * cal + 1.0, min(ws) * 0.14), max(0.0, -tp / h) + 0.05
    if gusset and abs(tp) > 1e-9: turn = _solve_gusset_ao(ws, h, tp, frs, pleat_deg)
    alpha = math.degrees(math.asin(max(-0.95, min(0.95, ((2.0 * tp * math.cos(math.radians(pleat_deg))) if gusset else tp) / h)))) if abs(tp) > 1e-9 else 0.0
    pieces, hinges, angles, creases, cuts, glues, perfs = {}, [], {}, {}, [], [], []
    _add_glue_flap(pieces, hinges, angles, glues, frs[0], h, tp, gw, turn)
    if gusset: creases["Hinge_Glue"] = CreaseType.VALLEY
    for i, (w, fr) in enumerate(zip(ws, frs)):
        tlx, trx = (tp, w - tp) if abs(tp) > 1e-9 else (0.0, w)
        pieces[f"Panel_{i}"] = _tf([(tlx, 0.0), (trx, 0.0), (w, h), (0.0, h)], fr)
        if i > 0:
            hinges.append((f"WallHinge_{i}", _tr((tlx, 0.0), fr), _tr((0.0, h), fr)))
            if gusset:
                creases[f"WallHinge_{i}"] = CreaseType.MOUNTAIN if i in (2, 5) else CreaseType.VALLEY
                angles[f"WallHinge_{i}"] = 2.0 * pleat_deg if i in (2, 5) else turn
            else: angles[f"WallHinge_{i}"] = turn
        fx0, fx1, bx0, bx1 = tlx + slot * 0.5, trx - slot * 0.5, slot * 0.5, w - slot * 0.5
        sp, bsp = fx1 - fx0, bx1 - bx0; bev = min(sp * 0.28, max(th * 0.22, th * bevx + 1.5))
        if top_mode == "turn-top" or (top_mode == "wing-collar" and i != fi):
            pieces[f"Top_{i}_Cuff"] = _tf([(fx0, 0.0), (fx1, 0.0), (fx1 - bev, -th), (fx0 + bev, -th)], fr)
            hinges.append((f"Top_{i}Cuff_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr))); angles[f"Top_{i}Cuff_Hinge"] = 180.0
            if stitch: perfs.append((_tr((fx0 + bev + 2.0, -th * 0.72), fr), _tr((fx1 - bev - 2.0, -th * 0.72), fr), f"Stitch_{i}"))
        elif top_mode == "wing-collar" and i == fi:
            xm = 0.5 * (fx0 + fx1); bxL, bxR, tip = xm - 4.0, xm + 4.0, min(38.0, (xm - 4.0 - fx0) * 0.42)
            pieces["Collar_L"], pieces["Wing_L"] = _tf([(fx0, 0.0), (bxL, 0.0), (fx0 + tip, -th), (fx0, -th)], fr), _tf([(bxL, 0.0), (bxL, -th), (fx0 + tip, -th)], fr)
            pieces["Collar_R"], pieces["Wing_R"] = _tf([(bxR, 0.0), (fx1, 0.0), (fx1, -th), (fx1 - tip, -th)], fr), _tf([(bxR, 0.0), (fx1 - tip, -th), (bxR, -th)], fr)
            for tag, p, q, ct, ang in (("CollarL_Hinge", (fx0, 0.0), (bxL, 0.0), CreaseType.MOUNTAIN, 172.0), ("WingL_Hinge", (bxL, 0.0), (fx0 + tip, -th), CreaseType.VALLEY, 160.0),
                                       ("CollarR_Hinge", (bxR, 0.0), (fx1, 0.0), CreaseType.MOUNTAIN, 172.0), ("WingR_Hinge", (bxR, 0.0), (fx1 - tip, -th), CreaseType.VALLEY, 160.0)):
                hinges.append((tag, _tr(p, fr), _tr(q, fr))); creases[tag], angles[tag] = ct, ang
        elif top_mode == "back-flap" and i == bi:
            pieces["Top_BackFlap"] = _tf([(fx0, 0.0), (fx1, 0.0), (fx1 - bev * 0.55, -th), (fx0 + bev * 0.55, -th)], fr)
            hinges.append(("TopBackFlap_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr))); angles["TopBackFlap_Hinge"] = 88.0 - alpha
            cuts.extend(_resolve_cutout(fc, 0.5 * (fx0 + fx1), -0.5 * th, sp, th, fr) for fc in flap_cutouts)
        elif top_mode == "satchel-flap" and i == bi:
            br = min(th * 0.58, ws[1] - 2.0 * tp + 2.0); lp = th - br
            pieces["Top_Cover"] = _tf([(fx0, 0.0), (fx1, 0.0), (fx1 - bev * 0.4, -br), (fx0 + bev * 0.4, -br)], fr)
            hinges.append(("TopCover_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr))); angles["TopCover_Hinge"] = 89.0 - alpha
            pieces["Top_Tuck"] = _tf([(fx0 + bev * 0.4, -br), (fx1 - bev * 0.4, -br), (fx1 - bev * 1.1, -th), (fx0 + bev * 1.1, -th)], fr)
            hinges.append(("TopTuck_Hinge", _tr((fx0 + bev * 0.4, -br), fr), _tr((fx1 - bev * 0.4, -br), fr))); angles["TopTuck_Hinge"] = 88.0
            cuts.extend(_resolve_cutout(fc, 0.5 * (fx0 + fx1), -br - 0.5 * lp, sp, lp, fr) for fc in flap_cutouts)
        elif top_mode == "ergo-flap" and i == bi:
            pieces["Top_CurvedFlap"] = _tf(arch_cap(fx0, fx1, 0.0, -th, bulge=-0.32 * th, segs=8), fr)
            hinges.append(("TopCurvedFlap_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr))); angles["TopCurvedFlap_Hinge"] = 86.0 - alpha
        b_dp = bh if i in (fi, bi) else min(bh * 0.62, bsp * 0.85)
        b_bev = min(bsp * 0.42 if gusset else bsp * 0.28, max(b_dp * 0.22, b_dp * (bevx + (math.tan(math.radians(pleat_deg)) if gusset else 0.0)) + 2.0))
        pieces[f"Bot_{i}"] = _tf([(bx0, h), (bx1, h), (bx1 - b_bev, h + b_dp), (bx0 + b_bev, h + b_dp)], fr)
        hinges.append((f"Bot_{i}_Hinge", _tr((bx0, h), fr), _tr((bx1, h), fr)))
        angles[f"Bot_{i}_Hinge"] = 90.0 + alpha + ((-3.0 if i == fi else (-1.0 if i == bi else (3.0 if i in (1, 4) else 4.5))) if gusset else (-2.5 if i == fi else (0.0 if i == bi else 2.5)))
        if i == fi: glues.append((_tr((bx0 + b_bev, h + b_dp * 0.55), fr), _tr((bx1 - b_bev, h + b_dp * 0.55), fr), "Base_Glue"))
    for idx, spec in cutouts: cuts.append(_resolve_cutout(spec, 0.5 * ws[idx], 0.5 * h, ws[idx], h, frs[idx]))
    cp = build_assembled(name, pieces, hinges, thickness=cal, substrate=substrate, angle_overrides=angles,
                         crease_overrides=creases, cutouts=cuts, glue_lines=glues, geometry_note=geometry_note)
    for p, q, lbl in perfs: cp.add_crease(Point2D(*p), Point2D(*q), CreaseType.PERFORATE, 0.0, lbl)
    return cp


_ERGO_GRIP = [(48.0, -96.0), (40.0, -105.0), (18.0, -108.0), (0.0, -109.0), (-18.0, -108.0), (-40.0, -105.0),
              (-48.0, -96.0), (-38.0, -85.0), (-18.0, -83.0), (0.0, -89.0), (18.0, -83.0), (38.0, -85.0)]
_ANGLED_GRIP = lambda s: [(42.0, -86.0 - 8.5 * s), (34.0, -97.0 - 8.5 * s), (-34.0, -97.0 + 8.5 * s),
                          (-42.0, -86.0 + 8.5 * s), (-34.0, -75.0 + 8.5 * s), (34.0, -75.0 - 8.5 * s)]

def euro_style_shopping_bag() -> OrigamiCreasePattern:
    return _euro_variant("EuroShoppingBag_220x100x280", 220.0, 100.0, 280.0, 0.45, 35.0, "fbb-250gsm-coated",
                         "Planar gusseted Euro tote blank with 180-deg zero-clearance turned cuff; cord handles and bottom board omitted.")

def triangle_bag() -> OrigamiCreasePattern:
    return make_prism_strip("TriangleShoppingBag_115x320", [115.0, 115.0, 115.0], 320.0, thickness=0.45, substrate="folding-boxboard-fbb",
                            top_style="turn-top", bot_style="sealed", corner_angle=120.0, top_h=28.0, bot_h=52.0,
                            notch_slots=[("top", 0, 42.0, 12.0), ("top", 1, 42.0, 12.0), ("top", 2, 42.0, 12.0)],
                            geometry_note="3-panel 120-deg triangular carrier with 180-deg zero-clearance cuff; planar base flaps approximate folded triangular bottom.")

def pleated_shopping_bag() -> OrigamiCreasePattern:
    return _bag_blank("PleatedShoppingBag_170x104x240", [170.0, 52.0, 52.0, 170.0, 52.0, 52.0], 240.0, thickness=0.40,
                      substrate="spot-uv-coated", pleat_deg=18.0, top_mode="turn-top", top_h=30.0, bot_h=46.0,
                      geometry_note="6-facet pleated tote with 18-deg gussets and 180-deg zero-clearance turned cuff; cords omitted.")

def gift_wrap_bag() -> OrigamiCreasePattern:
    return _bag_blank("GiftWrapBag_240x56x180", [240.0, 28.0, 28.0, 240.0, 28.0, 28.0], 180.0, thickness=0.35,
                      substrate="uncoated-cotton-cover-300gsm", pleat_deg=14.0, top_mode="back-flap", top_h=56.0, bot_h=34.0,
                      geometry_note="Wide shallow gusseted envelope bag with 88-deg rear cover flap; rigid-hinge preview approximates soft crease.")

def diecut_handle_bag() -> OrigamiCreasePattern:
    h = {"kind": "rect", "w": 84.0, "h": 22.0, "dy": -92.0, "chamfer": 8.0}
    return _bag_blank("DiecutHandleBag_210x80x270", [210.0, 40.0, 40.0, 210.0, 40.0, 40.0], 270.0, thickness=0.45,
                      substrate="fbb-250gsm-coated", pleat_deg=10.0, top_mode="turn-top", top_h=22.0, bot_h=44.0,
                      cutouts=[(0, h), (3, h)], geometry_note="Gusseted diecut carrier with oblong handle cutouts and 180-deg zero-clearance turned cuff.")

def diecut_handle_bag_flap() -> OrigamiCreasePattern:
    h = {"kind": "oval", "w": 80.0, "h": 22.0, "dy": -88.0}
    return _bag_blank("DiecutHandleBagFlap_195x68x250", [195.0, 34.0, 34.0, 195.0, 34.0, 34.0], 250.0, thickness=0.45,
                      substrate="fbb-250gsm-coated", pleat_deg=10.0, top_mode="back-flap", top_h=68.0, bot_h=40.0,
                      cutouts=[(0, h), (3, h)], flap_cutouts=[{"kind": "oval", "w": 80.0, "h": 20.0}],
                      geometry_note="Diecut handle bag with rear sealing cover flap (88-deg preview clearance) and aligned handle aperture.")

def nwpp_tote_bag() -> OrigamiCreasePattern:
    return _bag_blank("ReusableGussetTote_310x130x325", [310.0, 65.0, 65.0, 310.0, 65.0, 65.0], 325.0, thickness=0.55,
                      substrate="kraft-unbleached", pleat_deg=10.0, top_mode="turn-top", top_h=42.0, bot_h=72.0,
                      stitch=True, geometry_note="Reusable tote blank with perforation stitch cue, 180-deg zero-clearance cuff, and reinforced base; straps omitted.")

def hourglass_shopping_bag() -> OrigamiCreasePattern:
    return _bag_blank("HourglassShoppingBag_185x84x265", [185.0, 42.0, 42.0, 185.0, 42.0, 42.0], 265.0, thickness=0.45,
                      substrate="fbb-250gsm-coated", taper=-12.0, pleat_deg=12.0, top_mode="turn-top", top_h=28.0, bot_h=44.0,
                      geometry_note="Tapered hourglass gusset bag (taper=-12 mm, 180-deg cuff); planar facets and solved gusset dihedral approximate curved waist.")

def satchel_bag() -> OrigamiCreasePattern:
    s = [{"kind": "rect", "w": 16.0, "h": 5.5, "dx": dx, "dy": -76.0, "chamfer": 1.5} for dx in (-28.0, 28.0)]
    ts = [{"kind": "rect", "w": 16.0, "h": 5.5, "dx": dx, "dy": 0.0, "chamfer": 1.5} for dx in (-28.0, 28.0)]
    return _bag_blank("SatchelShoppingBag_220x86x220", [220.0, 86.0, 220.0, 86.0], 220.0, thickness=0.45,
                      substrate="spot-uv-coated", taper=22.0, top_mode="satchel-flap", top_h=78.0, bot_h=44.0,
                      cutouts=[(0, s[0]), (0, s[1])], flap_cutouts=ts,
                      geometry_note="A-frame satchel (taper=22 mm) with tilt-compensated wrap-over flap and twin ribbon punch slots.")

def tux_bag() -> OrigamiCreasePattern:
    return _bag_blank("WingCollarToteBag_210x85x275", [210.0, 42.5, 42.5, 210.0, 42.5, 42.5], 275.0, thickness=0.35,
                      substrate="uncoated-cotton-cover-300gsm", pleat_deg=10.0, top_mode="wing-collar", top_h=34.0, bot_h=44.0,
                      geometry_note="Split V-collar cuff with diagonal winged lapel creases and 180-deg zero-clearance back cuffs.")

def wine_bag() -> OrigamiCreasePattern:
    return _bag_blank("SingleBottleWineBag_95x95x340", [95.0, 47.5, 47.5, 95.0, 47.5, 47.5], 340.0, thickness=0.50,
                      substrate="kraft-unbleached", pleat_deg=10.0, top_mode="back-flap", top_h=64.0, bot_h=44.0,
                      cutouts=[(0, {"kind": "oval", "w": 52.0, "h": 135.0, "dy": -10.0})],
                      geometry_note="95x95x340 mm gusseted bottle carrier with front oval viewing window and folded rear lock flap; cords omitted.")

def diecut_handle_shopping_bag() -> OrigamiCreasePattern:
    return _bag_blank("ErgonomicDiecutBag_245x90x285", [245.0, 45.0, 45.0, 245.0, 45.0, 45.0], 285.0, thickness=0.45,
                      substrate="fbb-250gsm-coated", pleat_deg=10.0, top_mode="ergo-flap", top_h=54.0, bot_h=46.0,
                      cutouts=[(0, _ERGO_GRIP), (3, _ERGO_GRIP)],
                      geometry_note="Ergonomic contoured grip cutouts and chordal arch pocket flap; rigid-hinge preview approximates curved flap.")

def angled_diecut_handle_bag() -> OrigamiCreasePattern:
    return _bag_blank("AngledDiecutBag_205x82x260", [205.0, 82.0, 205.0, 82.0], 260.0, thickness=0.50,
                      substrate="kraft-unbleached", taper=-18.0, top_mode="turn-top", top_h=24.0, bot_h=46.0,
                      cutouts=[(0, _ANGLED_GRIP(1.0)), (2, _ANGLED_GRIP(-1.0))],
                      geometry_note="Reverse-trapezoidal widening body (taper=-18 mm) with 180-deg zero-clearance cuff and angled diecut grip.")


SPECIMEN_BAGS = (
    ("euro-style-shopping-bag", "Euro-Style Shopping Bag", "bags", "Series I", euro_style_shopping_bag),
    ("triangle-bag", "Triangle Shopping Bag", "bags", "Series I", triangle_bag),
    ("pleated-shopping-bag", "Pleated Shopping Bag", "bags", "Series I", pleated_shopping_bag),
    ("gift-wrap-bag", "Gift Wrap Bag", "bags", "Series I", gift_wrap_bag),
    ("diecut-handle-bag", "Diecut Handle Bag", "bags", "Series I", diecut_handle_bag),
    ("diecut-handle-bag-flap", "Diecut Handle Bag with Flap", "bags", "Series I", diecut_handle_bag_flap),
    ("nwpp-tote-bag", "Reusable Gusset Tote", "bags", "Series I", nwpp_tote_bag),
    ("hourglass-shopping-bag", "Hourglass Shopping Bag", "bags", "Series II", hourglass_shopping_bag),
    ("satchel-bag", "Satchel Shopping Bag", "bags", "Series II", satchel_bag),
    ("tux-bag", "Wing-Collar Tote Bag", "bags", "Series II", tux_bag),
    ("wine-bag", "Single-Bottle Wine Bag", "bags", "Series II", wine_bag),
    ("diecut-handle-shopping-bag", "Ergonomic Diecut Handle Bag", "bags", "Series II", diecut_handle_shopping_bag),
    ("angled-diecut-handle-bag", "Angled Diecut Handle Bag", "bags", "Series II", angled_diecut_handle_bag),
)
