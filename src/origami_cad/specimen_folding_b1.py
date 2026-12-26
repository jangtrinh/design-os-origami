"""Series II Folding Box specimens (items 1-14): clean-room parametric dielines."""
import math
from origami_cad.geometry import CreaseType, OrigamiCreasePattern, Point2D
from origami_cad.geometry_allowance import panel_allowance
from origami_cad.packaging_hex_petal import generate_hexagonal_petal_box
from origami_cad.specimen_builders import make_prism_strip, make_tray_shell
from origami_cad.specimen_primitives import _add_glue_flap, _frames, _num, _tf, _tr, build_assembled, hole_oval, tri_iso


def generate_curved_corner_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """8-panel chamfered-corner prism approximating curved corners at 45-degree folds."""
    return make_prism_strip(
        "CurvedCornerCarton_64x48x110", [64, 16, 48, 16, 64, 16, 48, 16], 110.0, thickness=thickness,
        corner_angle=45.0, top_style="tuck", bot_style="snap-123", top_h=24.0, bot_h=22.0,
        geometry_note="8-panel chamfered octagonal prism; planar 45-deg rigid-hinge facets approximate curved corners.",
    )


def generate_curve_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Hybrid pillow-tuck curve box using chordal 6-segment arch end profiles."""
    return make_prism_strip(
        "CurveBox_88x52x120", [52, 88, 52, 88], 120.0, thickness=thickness,
        top_style="arch", bot_style="arch", top_h=22.0, bot_h=22.0,
        geometry_note="Chordal 6-segment arch end profiles; rigid-hinge preview approximates curved pillow-tuck ends.",
    )


def generate_purse_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """3-panel tapered triangular purse with beveled handle flaps and oval grip cutouts."""
    cal = _num("thickness", thickness, nonneg=True)
    w, h, tp, gw = 85.0, 125.0, 20.0, 12.0
    st = (tp / h) / math.tan(math.pi / 3.0)
    turn = math.degrees(math.acos(max(-1.0, min(1.0, (1.0 - st * st) * math.cos(2.0 * math.pi / 3.0) + st * st))))
    alpha = math.degrees(math.asin(max(-0.95, min(0.95, st))))
    ws = [w + panel_allowance(cal, turn)] * 3
    frs, slot = _frames(ws, h, tp), min(2.0 * cal + 1.0, min(ws) * 0.14)
    pieces, hinges, angles, creases, cuts, glues = {}, [], {}, {}, [], []
    _add_glue_flap(pieces, hinges, angles, glues, frs[0], h, tp, gw, turn)
    rh, rgh, bh, b1, b2 = 26.0, 20.0, 24.0, 13.0, 1.5
    pit = 16.0
    for i, (pw, fr) in enumerate(zip(ws, frs)):
        tlx, trx = tp, pw - tp
        pieces[f"Panel_{i}"] = _tf([(tlx, 0.0), (trx, 0.0), (pw, h), (0.0, h)], fr)
        if i > 0:
            hinges.append((f"WallHinge_{i}", _tr((tlx, 0.0), fr), _tr((0.0, h), fr))); angles[f"WallHinge_{i}"] = turn
        fx0, fx1 = tlx + slot * 0.5, trx - slot * 0.5
        if i in (0, 1):
            ri = rgh - (0.0 if i == 0 else 1.5)
            pieces[f"Top_{i}_Roof"] = _tf([(fx0, 0.0), (fx1, 0.0), (fx1 - b1, -rh), (fx0 + b1, -rh)], fr)
            hinges.append((f"Top_{i}Roof_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr)))
            angles[f"Top_{i}Roof_Hinge"] = max(5.0, pit - alpha - (0.6 if i == 0 else 0.9))
            pieces[f"Top_{i}_Ridge"] = _tf([(fx0 + b1, -rh), (fx1 - b1, -rh), (fx1 - b1 - b2, -rh - ri), (fx0 + b1 + b2, -rh - ri)], fr)
            hinges.append((f"Top_{i}Ridge_Hinge", _tr((fx0 + b1, -rh), fr), _tr((fx1 - b1, -rh), fr)))
            creases[f"Top_{i}Ridge_Hinge"], angles[f"Top_{i}Ridge_Hinge"] = CreaseType.MOUNTAIN, pit + (1.2 if i == 0 else 1.5)
            cuts.append(_tf(hole_oval(0.5 * (fx0 + fx1), -rh - ri * 0.5, min((fx1 - fx0) - 2.0 * (b1 + b2) - 2.5, 20.0), ri * 0.45, segs=12), fr))
        else:
            gh = min(rh * 0.65, (pw - 2.0 * tp) * 0.42)
            pieces["Top_2_Gus"] = _tf(tri_iso(fx0, fx1, 0.0, -gh), fr)
            hinges.append(("Top_2Gus_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr))); angles["Top_2Gus_Hinge"] = 90.0 - alpha + 2.5
        bx0, bx1 = slot * 0.5, pw - slot * 0.5
        bev = min((bx1 - bx0) * 0.43, max(bh * 0.22, bh / math.sqrt(3.0) + 2.0))
        pieces[f"Bot_{i}_Flap"] = _tf([(bx0, h), (bx1, h), (bx1 - bev, h + bh), (bx0 + bev, h + bh)], fr)
        hinges.append((f"Bot_{i}_Flap_Hinge", _tr((bx0, h), fr), _tr((bx1, h), fr)))
        angles[f"Bot_{i}_Flap_Hinge"] = 90.0 + alpha + (-2.0 if i == 0 else (0.0 if i == 1 else 2.5))
        if i == 0: glues.append((_tr((bx0 + bev, h + bh * 0.55), fr), _tr((bx1 - bev, h + bh * 0.55), fr), "Bot_0_Glue"))
    return build_assembled(
        "PurseBox_85x125", pieces, hinges, thickness=cal, angle_overrides=angles, crease_overrides=creases,
        cutouts=cuts, glue_lines=glues,
        geometry_note="3-panel tapered triangular purse with frustum-compensated seams, staggered handle ridges, oval grip cutouts, and sealed base.",
    )


def generate_cat_ear_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """4-panel hinged wing-ear carton with tuck base."""
    return make_prism_strip("CatEarBox_84x64x96", [64, 84, 64, 84], 96.0, thickness=thickness,
                            top_style="cat-ear", bot_style="tuck", top_h=24.0, bot_h=24.0,
                            geometry_note="4-panel carton with chordal 6-segment cat-ear crown flaps, wing ears, and bottom tuck closure.")


def generate_cat_ear_tuck_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Tall 4-panel cat-ear carton with 1-2-3 snap-lock base."""
    return make_prism_strip("CatEarTuckBox_72x56x125", [56, 72, 56, 72], 125.0, thickness=thickness,
                            top_style="cat-ear", bot_style="snap-123", top_h=24.0, bot_h=22.0,
                            geometry_note="Tall 4-panel carton with chordal cat-ear crown closure and 1-2-3 snap-lock base.")


def generate_simplex_hexagonal_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Simplex hexagonal petal-twist box delegating to the core petal generator."""
    cp = generate_hexagonal_petal_box(radius=48.0, height=78.0, thickness=thickness)
    cp.geometry_note = "Zero-glue interlocking 6-petal spiral closure on hexagonal prism walls."
    return cp


def generate_blooming_box(thickness: float = 0.5) -> OrigamiCreasePattern:
    """Hexagonal pedestal box with 65-degree splaying flower walls."""
    cp = make_tray_shell("BloomingBox_95x95x68", 95.0, 95.0, 68.0, shape="hexagon", lid_mode="none",
                         thickness=thickness, substrate="spot-uv-coated",
                         geometry_note="6-panel hexagonal pedestal tray with splaying flower walls folded at 65 degrees.")
    for c in cp.creases:
        if c.label.startswith("Wall_") and c.label.endswith("_Hinge"): c.target_angle_deg = 65.0
    return cp


def generate_three_pocket_cone(thickness: float = 0.45) -> OrigamiCreasePattern:
    """3-panel inverted-taper conical sampler with open top and pyramid base."""
    return make_prism_strip("ThreePocketCone_74x115", [74, 74, 74], 115.0, thickness=thickness,
                            taper=-18.0, top_style="open", bot_style="pyramid", bot_h=30.0,
                            geometry_note="Inverted-taper 3-panel conical sampler (taper=-18 mm) with frustum-compensated seams, open top, and pyramid base.")


def generate_triangle_frame_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Equilateral triangular prism box with twin framed display window cutouts."""
    return make_prism_strip(
        "TriangleFrameBox_95x120", [95, 95, 95], 120.0, thickness=thickness, corner_angle=120.0,
        top_style="tuck", bot_style="sealed", top_h=24.0, bot_h=28.0,
        panel_cutouts={"Panel_0": dict(kind="rect", w=54.0, h=64.0, chamfer=4.0), "Panel_1": dict(kind="rect", w=54.0, h=64.0, chamfer=4.0)},
        geometry_note="Equilateral 3-panel 120-deg prism frame box with twin window cutouts, tuck top, and sealed base.",
    )


def generate_zig_zag_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """6-panel asymmetric faceted prism with tuck top and 1-2-3 snap base."""
    return make_prism_strip("ZigZagBox_38_28x115", [38, 28, 38, 28, 38, 28], 115.0, thickness=thickness,
                            corner_angle=60.0, top_style="tuck", bot_style="snap-123", top_h=22.0, bot_h=22.0,
                            geometry_note="6-panel asymmetric faceted hexagonal prism with tuck lid and 1-2-3 snap-lock base.")


def generate_double_pocket_ornament_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """4-panel gable ornament box with pyramid base and ridge hang cutouts."""
    cp = make_prism_strip(
        "DoublePocketOrnament_56x56x110", [56, 56, 56, 56], 110.0,
        thickness=thickness, top_style="gable", bot_style="pyramid", top_h=28.0, bot_h=34.0,
        geometry_note="Gable ornament carton with pyramid base, staggered ridge panels, and dual ridge hang cutouts.",
    )
    for facet in cp.facets:
        if facet.name in ("Top_1_Ridge", "Top_3_Ridge"):
            n = len(facet.vertices)
            ring = hole_oval(sum(v.x for v in facet.vertices) / n, sum(v.y for v in facet.vertices) / n, 12.0, 6.0, segs=12)
            for a, b in zip(ring, [*ring[1:], ring[0]]):
                cp.add_crease(Point2D(*a), Point2D(*b), CreaseType.CUT, 0.0, f"Cutout_{facet.name}")
    return cp


def generate_square_ornament_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Four-chamber square ornament tray with 3 divider slots and flip-hinged lid."""
    return make_tray_shell("SquareOrnamentBox_88x88x42", 88.0, 88.0, 42.0, divider=3,
                           lid_mode="flip-hinged", thickness=thickness, substrate="spot-uv-coated",
                           geometry_note="Four-chamber square ornament tray with 3 integral floor divider slots and flip-hinged lid.")


def generate_triangle_ornament_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Tapered triangular hanging ornament carton with cap lid, sealed base, and eyelet."""
    return make_prism_strip("TriangleOrnamentBox_62x110", [62, 62, 62], 110.0, thickness=thickness,
                            taper=20.0, top_style="cap", bot_style="sealed",
                            top_h=22.0, bot_h=24.0, panel_cutouts={"Panel_0": dict(kind="oval", w=8.0, h=8.0, dy=-28.0)},
                            geometry_note="Tapered 3-panel hanging ornament (taper=20 mm) with frustum-compensated seams, cap lid, sealed base, and eyelet.")


def generate_diamond_ornament_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Tapered 4-panel hanging diamond ornament with dual pyramid closures and eyelet."""
    return make_prism_strip("DiamondOrnamentBox_52x100", [52, 52, 52, 52], 100.0, thickness=thickness,
                            taper=16.0, top_style="pyramid", bot_style="pyramid", top_h=24.0, bot_h=30.0,
                            panel_cutouts={"Panel_1": dict(kind="oval", w=7.0, h=7.0, dy=-22.0)},
                            geometry_note="Tapered 4-panel diamond ornament (taper=16 mm) with dual tilt-compensated pyramid closures and eyelet.")


SPECIMEN_FOLDING_B1 = (
    ("curved-corner-box", "Curved Corner Carton", "folding", "Series II", generate_curved_corner_box),
    ("curve-box", "Hybrid Pillow-Tuck Curve Box", "folding", "Series II", generate_curve_box),
    ("purse-box", "Triangular Handle Purse Box", "folding", "Series II", generate_purse_box),
    ("cat-ear-box", "Hinged Wing-Ear Box", "folding", "Series II", generate_cat_ear_box),
    ("cat-ear-tuck-box", "Cat-Ear Tuck Carton", "folding", "Series II", generate_cat_ear_tuck_box),
    ("simplex-hexagonal-box", "Simplex Hexagonal Box", "folding", "Series II", generate_simplex_hexagonal_box),
    ("blooming-box", "Blooming Pedestal Box", "folding", "Series II", generate_blooming_box),
    ("3-pocket-cone", "3-Pocket Conical Sampler", "folding", "Series II", generate_three_pocket_cone),
    ("triangle-frame-box", "Triangle Window Frame Box", "folding", "Series II", generate_triangle_frame_box),
    ("zig-zag-box", "Faceted Zig-Zag Facade Box", "folding", "Series II", generate_zig_zag_box),
    ("double-pocket-ornament-box", "Double-Pocket Ornament Box", "folding", "Series II", generate_double_pocket_ornament_box),
    ("square-ornament-box", "Four-Chamber Square Ornament", "folding", "Series II", generate_square_ornament_box),
    ("triangle-ornament-box", "Hanging Triangle Ornament", "folding", "Series II", generate_triangle_ornament_box),
    ("diamond-ornament-box", "Hanging Diamond Ornament", "folding", "Series II", generate_diamond_ornament_box),
)
