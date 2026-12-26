"""Nine clean-room gift card carrier specimens (Series I & Series II) built on stdlib CAD primitives."""
import math
from typing import List, Optional, Tuple
from origami_cad.geometry import CreaseType, OrigamiCreasePattern
from origami_cad.geometry_allowance import panel_allowance
from origami_cad.packaging_origami_envelope import generate_origami_envelope
from origami_cad.specimen_primitives import (
    _clean_poly, _num, _resolve_cutout, _step_poly, arch_cap, build_assembled, hole_rect, poly_regular, rect, trap,
)

Point = Tuple[float, float]
CARD_STYLES = {"trifold", "aframe", "wave", "tiered", "popup", "popup-env", "simplex", "interlock", "origami"}


def _tri_metrics(ws):
    a, b, c = ws
    if a + b <= c + 1e-6 or b + c <= a + 1e-6 or c + a <= b + 1e-6: return None
    ia = lambda u, v, o: math.degrees(math.acos(max(-1.0, min(1.0, (u * u + v * v - o * o) / (2.0 * u * v)))))
    i01, i12, i20 = ia(a, b, c), ia(b, c, a), ia(c, a, b); s = 0.5 * (a + b + c)
    ar = math.sqrt(max(1e-9, s * (s - a) * (s - b) * (s - c)))
    return [180.0 - i01, 180.0 - i12, 180.0 - i20], [2.0 * ar / w for w in ws], [(i20, i01), (i01, i12), (i12, i20)]


def _split_y(poly, ym: float):
    hi, lo, cuts = [], [], []
    for p, q in zip(poly, [*poly[1:], poly[0]]):
        if p[1] >= ym - 1e-9: hi.append(p)
        if p[1] <= ym + 1e-9: lo.append(p)
        if (p[1] > ym + 1e-9 and q[1] < ym - 1e-9) or (p[1] < ym - 1e-9 and q[1] > ym + 1e-9):
            ip = (p[0] + (ym - p[1]) * (q[0] - p[0]) / (q[1] - p[1]), ym); hi.append(ip); lo.append(ip); cuts.append(ip)
        elif abs(p[1] - ym) <= 1e-9: cuts.append(p)
    pts = sorted({(round(x, 6), round(y, 6)): (x, y) for x, y in cuts}.values(), key=lambda p: p[0])
    return _clean_poly(hi), _clean_poly(lo), pts[0], pts[-1]


def make_card_carrier(
    name: str, card_w: float = 95.0, card_h: float = 65.0, *, thickness: float = 0.35, substrate: str = "uncoated-cotton-cover-300gsm",
    style: str = "trifold", wings: int = 4, pocket_h: float = 24.0, popup: bool = False, cutouts=(), geometry_note: Optional[str] = None,
) -> OrigamiCreasePattern:
    """Build a parametric card carrier, folder, pop-up stage, or origami envelope."""
    if style not in CARD_STYLES or isinstance(wings, bool) or not isinstance(wings, int) or wings < 1: raise ValueError("Invalid card style or wings")
    cw, ch, cal, ph = _num("card_w", card_w, pos=True), _num("card_h", card_h, pos=True), _num("thickness", thickness, nonneg=True), _num("pocket_h", pocket_h, pos=True)
    w, h = cw + panel_allowance(cal), ch + panel_allowance(cal); p_h = min(ph, h * 0.85)
    slot, bev, pop_d, px0, px1, pop_on = min(2.0 * cal + 1.0, min(w, h) * 0.12), min(p_h * 0.25, w * 0.12), min(14.0, h * 0.24), 0.28 * w, 0.72 * w, popup or style in ("popup", "popup-env")
    bed = [(0, 0), (px0, 0), (px0, pop_d), (px1, pop_d), (px1, 0), (w, 0), (w, h), (0, h)] if (pop_on and style not in ("wave", "tiered", "aframe", "origami")) else rect(0.0, 0.0, w, h)
    pieces, hinges, angles, creases, cuts = {}, [], {}, {}, []
    if style in ("trifold", "simplex", "popup"):
        pieces["CenterBed"] = bed; lw, rw = w * (0.55 if style == "popup" else 0.94), w * (0.55 if style == "popup" else 0.90)
        pieces["LeftWing"] = rect(-lw, 0.0, 0.0, h); hinges.append(("LeftWing_Hinge", (0.0, 0.0), (0.0, h))); angles["LeftWing_Hinge"] = 120.0 if style == "popup" else 180.0
        if style != "simplex" or wings >= 3: pieces["RightWing"] = rect(w, 0.0, w + rw, h); hinges.append(("RightWing_Hinge", (w, 0.0), (w, h))); angles["RightWing_Hinge"] = 120.0 if style == "popup" else 175.0
        pieces["Pocket"] = trap(slot * 0.5, h, w - slot * 0.5, h + p_h, bot_l=bev, bot_r=bev); hinges.append(("Pocket_Hinge", (slot * 0.5, h), (w - slot * 0.5, h))); angles["Pocket_Hinge"] = 180.0
        if style == "trifold" and wings >= 4 and not pop_on: pieces["TopWing"] = trap(slot * 0.5, -p_h * 0.9, w - slot * 0.5, 0.0, top_l=bev, top_r=bev); hinges.append(("TopWing_Hinge", (slot * 0.5, 0.0), (w - slot * 0.5, 0.0))); angles["TopWing_Hinge"] = 180.0
    elif style == "aframe":
        pieces["FrontFace"], pieces["BackFace"], pieces["BaseStrut"] = rect(0, 0, w, h), rect(0, -h, w, 0), rect(0, h, w, h + 2.0 * h * math.sin(math.radians((180.0 - 140.0) / 2.0)))
        hinges.extend([("Apex_Hinge", (0, 0), (w, 0)), ("Base_Hinge", (0, h), (w, h))]); angles["Apex_Hinge"], angles["Base_Hinge"] = 140.0, 110.0
    elif style in ("wave", "tiered"):
        k, pw = max(3, min(wings, 6)), max(24.0, w * 0.55) if style == "wave" else w * 0.72
        for i in range(k):
            x0, x1, y_t = i * pw, (i + 1) * pw, (0.0 if style == "wave" else h * 0.12 * i)
            pieces[f"Sec_{i}"] = arch_cap(x0, x1, h, 0.0, bulge=(-1.0 if i % 2 == 0 else 1.0) * min(9.0, h * 0.14), segs=6) if style == "wave" else rect(x0, y_t, x1, h)
            if i > 0: hinges.append((f"Fold_{i}", (x0, y_t), (x0, h))); creases[f"Fold_{i}"], angles[f"Fold_{i}"] = (CreaseType.MOUNTAIN if i % 2 else CreaseType.VALLEY), (120.0 if style == "wave" else 135.0)
        pieces["Pocket"] = trap(slot * 0.5, h, pw - slot * 0.5, h + p_h, bot_l=bev, bot_r=bev); hinges.append(("Pocket_Hinge", (slot * 0.5, h), (pw - slot * 0.5, h))); angles["Pocket_Hinge"] = 180.0
    elif style in ("interlock", "popup-env"):
        wx, bx, bh, th, tnh, tw, cx = w * 0.54, min(w * 0.11, h * 0.14), h * 0.64, h * 0.48, h * 0.60, w * 0.32, w * 0.5
        pieces.update({"PocketBed": bed, "LeftWing": [(0, 0), (0, h), (-wx, h - bx), (-wx, bx)], "RightWing": [(w, 0), (w + wx, bx), (w + wx, h - bx), (w, h)], "BottomWing": trap(0, h, w, h + bh, bot_l=bx, bot_r=bx)})
        hinges.extend([("Left_Hinge", (0, 0), (0, h)), ("Right_Hinge", (w, 0), (w, h)), ("Bot_Hinge", (0, h), (w, h))])
        if not pop_on: pieces["TopWing"] = _step_poly(0, w, 0, -th, -tnh, tw * 0.5 + min(h * 0.06, w * 0.05), tw * 0.5, bx); hinges.append(("Top_Hinge", (0, 0), (w, 0)))
        else: pieces["TopWingL"], pieces["TopWingR"] = [(0, 0), (bx, -th), (px0, -th), (px0, 0)], [(px1, 0), (px1, -th), (w - bx, -th), (w, 0)]; hinges.extend([("TopL_Hinge", (0, 0), (px0, 0)), ("TopR_Hinge", (px1, 0), (w, 0))])
        for hl in ("Left_Hinge", "Right_Hinge", "Bot_Hinge", "Top_Hinge", "TopL_Hinge", "TopR_Hinge"): angles[hl] = 180.0
        cuts.append(hole_rect(cx, h + h * 0.46, min(tw + 2.0, (w - 2.0 * bx) * 0.85), max(1.8, 2.0 * cal + 0.8)))
    else:
        bp = poly_regular(0.5 * w, 0.5 * h, max(w, h) * 0.52, wings, start_deg=-90.0) if wings >= 5 else rect(0, 0, w, h); pieces["OrigamiBed"] = bp
        for i in range(min(wings, len(bp))):
            a, b = bp[i], bp[(i + 1) % len(bp)]; dx, dy = b[0] - a[0], b[1] - a[1]; el = math.hypot(dx, dy); ins = min(1.5, el * 0.08)
            pa, pb = (a[0] + dx / el * ins, a[1] + dy / el * ins), (b[0] - dx / el * ins, b[1] - dy / el * ins)
            pieces[f"Petal_{i}"] = [(pa[0], pa[1]), (pb[0], pb[1]), (0.5 * (pa[0] + pb[0]) + dx * 0.18 + dy / el * min(el * 0.65, p_h * 1.4), 0.5 * (pa[1] + pb[1]) + dy * 0.18 - dx / el * min(el * 0.65, p_h * 1.4))]
            hinges.append((f"Petal_Hinge_{i}", pa, pb)); angles[f"Petal_Hinge_{i}"] = 180.0
    if pop_on and style not in ("wave", "tiered", "aframe", "origami"):
        pieces["PopupRiser"] = rect(px0 + slot, 1.5, px1 - slot, pop_d); hinges.append(("Popup_Hinge", (px0 + slot, pop_d), (px1 - slot, pop_d))); creases["Popup_Hinge"], angles["Popup_Hinge"] = CreaseType.MOUNTAIN, 90.0
    pw_cut = max(24.0, w * 0.55) if style == "wave" else (w * 0.72 if style == "tiered" else w)
    cuts.extend(_resolve_cutout(sp, 0.5 * pw_cut, 0.5 * h, pw_cut, h) for sp in cutouts)
    return build_assembled(name, pieces, hinges, thickness=cal, substrate=substrate, angle_overrides=angles, crease_overrides=creases, cutouts=cuts, geometry_note=geometry_note)


def _diag_slot(cx: float, cy: float, half_len: float, half_w: float, deg: float) -> List[Point]:
    r = math.radians(deg); ux, uy, vx, vy = math.cos(r) * half_len, math.sin(r) * half_len, -math.sin(r) * half_w, math.cos(r) * half_w
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy), (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def _carrier(prefix: str, style: str, card_w: float, card_h: float, thickness: float, substrate: str, *, wings: int = 4, pocket_h: float = 24.0, popup: bool = False, cutouts=(), geometry_note: str = "") -> OrigamiCreasePattern:
    return make_card_carrier(f"{prefix}_{int(round(card_w))}x{int(round(card_h))}", card_w=card_w, card_h=card_h, thickness=thickness, substrate=substrate, style=style, wings=wings, pocket_h=pocket_h, popup=popup, cutouts=cutouts, geometry_note=geometry_note)


def generate_tri_fold_gift_card_carrier(card_w: float = 95.0, card_h: float = 65.0, thickness: float = 0.35, substrate: str = "uncoated-cotton-cover-300gsm", pocket_h: float = 24.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    return _carrier("TriFoldGiftCardCarrier", "trifold", card_w, card_h, thickness, substrate, wings=4, pocket_h=pocket_h, geometry_note=geometry_note or "Triple-panel volumetric gift card folder with 180-deg zero-clearance upper flap, side covers, and pocket on 300gsm cotton cover.")

def generate_a_frame_gift_card_carrier(card_w: float = 92.0, card_h: float = 68.0, thickness: float = 0.45, substrate: str = "folding-boxboard-fbb", pocket_h: float = 38.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    return _carrier("AFrameGiftCardCarrier", "aframe", card_w, card_h, thickness, substrate, wings=3, pocket_h=pocket_h, geometry_note=geometry_note or "Standing cashwrap A-frame triangular tent card easel with 140-deg apex fold and 110-deg base strut (70-deg interior angle) on 0.45mm FBB.")

def generate_wave_gift_card_carrier(card_w: float = 98.0, card_h: float = 64.0, thickness: float = 0.38, substrate: str = "spot-uv-coated", pocket_h: float = 22.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    w, h = float(card_w) + panel_allowance(float(thickness)), float(card_h) + panel_allowance(float(thickness)); pw = max(24.0, w * 0.55)
    cutouts = ({"kind": "oval", "w": min(28.0, pw * 0.52), "h": min(7.0, h * 0.14), "dy": min(4.0, h * 0.08)},)
    return _carrier("WaveGiftCardCarrier", "wave", card_w, card_h, thickness, substrate, wings=4, pocket_h=pocket_h, cutouts=cutouts, geometry_note=geometry_note or "Curved-slit accordion card carrier with 120-deg chordal wave arcs (rigid-hinge approximation), oval card slot, and 180-deg pocket.")

def generate_tiered_gift_card_carrier(card_w: float = 104.0, card_h: float = 72.0, thickness: float = 0.42, substrate: str = "folding-boxboard-fbb", pocket_h: float = 24.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    w, h = float(card_w) + panel_allowance(float(thickness)), float(card_h) + panel_allowance(float(thickness)); pw, slot_h = w * 0.72, min(5.0, h * 0.10)
    cutouts = ({"kind": "rect", "w": min(42.0, pw * 0.58), "h": slot_h, "dy": -min(10.0, h * 0.14), "chamfer": min(1.5, slot_h * 0.3)},)
    return _carrier("TieredCascadeCardCarrier", "tiered", card_w, card_h, thickness, substrate, wings=4, pocket_h=pocket_h, cutouts=cutouts, geometry_note=geometry_note or "Stepped staggered cascade card carrier with 135-deg alternating folds, chamfered shelf slot, and 180-deg front pocket on FBB.")

def generate_pop_up_gift_card_carrier(card_w: float = 100.0, card_h: float = 68.0, thickness: float = 0.38, substrate: str = "spot-uv-coated", pocket_h: float = 24.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    return _carrier("PopUpDisplayCardCarrier", "popup", card_w, card_h, thickness, substrate, wings=4, pocket_h=pocket_h, popup=True, geometry_note=geometry_note or "Pop-up display card carrier with 90-deg rising stage, 120-deg cover wings, and 180-deg zero-clearance pocket on spot-UV board.")

def generate_pop_up_envelope(card_w: float = 106.0, card_h: float = 74.0, thickness: float = 0.35, substrate: str = "uncoated-cotton-cover-300gsm", pocket_h: float = 24.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    return _carrier("PopUpRevealEnvelope", "popup-env", card_w, card_h, thickness, substrate, wings=4, pocket_h=pocket_h, popup=True, geometry_note=geometry_note or "Pop-up reveal card envelope combining 180-deg zero-clearance interlocking pocket flaps with split top cover and 90-deg rising stage.")

def generate_simplex_gift_card_carrier(card_w: float = 102.0, card_h: float = 70.0, thickness: float = 0.4, substrate: str = "fbb-250gsm-coated", pocket_h: float = 22.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    w, h = float(card_w) + panel_allowance(float(thickness)), float(card_h) + panel_allowance(float(thickness))
    cradle = [(0.24 * w, 0.42 * h), (0.74 * w, 0.28 * h), (0.76 * w, 0.38 * h), (0.26 * w, 0.52 * h)]
    return _carrier("SimplexAngledCardBox", "simplex", card_w, card_h, thickness, substrate, wings=3, pocket_h=pocket_h, cutouts=(cradle,), geometry_note=geometry_note or "Shallow simplex card frame box with angled built-in card cradle slot and three 180-deg zero-clearance flaps on 0.4mm coated FBB.")

def generate_interlocking_envelope(card_w: float = 104.0, card_h: float = 70.0, thickness: float = 0.35, substrate: str = "uncoated-cotton-cover-300gsm", pocket_h: float = 24.0, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    w, h = float(card_w) + panel_allowance(float(thickness)), float(card_h) + panel_allowance(float(thickness)); hl, hw = min(8.0, 0.10 * w), min(1.2, 0.04 * h)
    cutouts = (_diag_slot(0.20 * w, 0.28 * h, hl, hw, -32.0), _diag_slot(0.80 * w, 0.28 * h, hl, hw, 32.0))
    return _carrier("InterlockingAngledEnvelope", "interlock", card_w, card_h, thickness, substrate, wings=4, pocket_h=pocket_h, cutouts=cutouts, geometry_note=geometry_note or "Zero-glue interlocking angled envelope with 180-deg zero-clearance locking wings, corner card slots, and bottom tongue-lock slot.")

def generate_origami_envelope_carrier(width: float = 116.0, height: float = 80.0, thickness: float = 0.35, geometry_note: Optional[str] = None) -> OrigamiCreasePattern:
    cp = generate_origami_envelope(width=width, height=height, thickness=thickness)
    cp.geometry_note = geometry_note or "Origami folded pocket gift card envelope (116x80mm, 0.35mm cotton cover) with 180-deg zero-clearance locking tongue and slot."
    return cp


SPECIMEN_CARRIERS = (
    ("tri-fold-gift-card-carrier", "Tri-Fold Gift Card Carrier", "carriers", "Series I", generate_tri_fold_gift_card_carrier),
    ("a-frame-gift-card-carrier", "Cashwrap A-Frame Card Carrier", "carriers", "Series I", generate_a_frame_gift_card_carrier),
    ("wave-gift-card-carrier", "Curved-Slit Experience Carrier", "carriers", "Series I", generate_wave_gift_card_carrier),
    ("tiered-gift-card-carrier", "Tiered Cascade Card Carrier", "carriers", "Series II", generate_tiered_gift_card_carrier),
    ("pop-up-gift-card-carrier", "Pop-Up Display Card Carrier", "carriers", "Series II", generate_pop_up_gift_card_carrier),
    ("pop-up-envelope", "Pop-Up Reveal Card Envelope", "carriers", "Series II", generate_pop_up_envelope),
    ("simplex-gift-card-carrier", "Simplex Angled Card Box", "carriers", "Series II", generate_simplex_gift_card_carrier),
    ("interlocking-envelope", "Zero-Glue Interlocking Angled Envelope", "carriers", "Series II", generate_interlocking_envelope),
    ("origami-envelope-carrier", "Origami Folded Pocket Envelope", "carriers", "Series II", generate_origami_envelope_carrier),
)
