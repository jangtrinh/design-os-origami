"""Three compositional parametric dieline families on specimen_primitives."""
import math
from typing import Optional, Sequence
from origami_cad.geometry import CreaseType, OrigamiCreasePattern
from origami_cad.geometry_allowance import panel_allowance
from origami_cad.specimen_carriers import CARD_STYLES, _split_y, _tri_metrics, make_card_carrier
from origami_cad.specimen_primitives import (
    _add_glue_flap, _clean_poly, _ext, _frames, _num, _resolve_cutout, _step_poly, _tf, _tr,
    arch_cap, build_assembled, hole_oval, hole_rect, rect, trap, tri_iso,
)

PRISM_TOPS = {"open", "tuck", "gable", "pyramid", "twist", "cap", "turn-top", "cat-ear", "arch", "slant", "lock", "double-wall", "display", "handle"}
PRISM_BOTS = {"open", "tuck", "snap-123", "auto-lock", "sealed", "arch", "pyramid"}
TRAY_SHAPES, TRAY_LIDS = {"rect", "triangle", "chamfered", "hexagon", "pedestal"}, {"none", "flip-hinged", "segmented-flip", "drawbridge", "drawer-sleeve", "cuff", "trifold", "book"}


def _prism_flap(pieces, hinges, angles, creases, cuts, glues, tag, fr, xa, xb, y0, sg, dp, sty, slot, opp, n, main, back, bevx, cal, alpha: float = 0.0, idx: int = 0, c_ang=(60.0, 60.0), dust_pad: float = 0.0):
    fx0, fx1 = xa + slot * 0.5 + (dust_pad if not (main or back) and n == 4 and sty not in ("turn-top", "double-wall", "pyramid", "twist", "cat-ear", "gable", "handle", "auto-lock") else 0.0), xb - slot * 0.5 - (dust_pad if not (main or back) and n == 4 and sty not in ("turn-top", "double-wall", "pyramid", "twist", "cat-ear", "gable", "handle", "auto-lock") else 0.0)
    sp, cx = fx1 - fx0, 0.5 * (xa + xb)
    if sp <= 1.0: raise ValueError("Panel span too narrow for relief slot")
    bev, vy = min(sp * 0.28, max(dp * 0.22, dp * bevx + 1.5)), lambda v: y0 + sg * v
    base_ang, off = (90.0 - alpha if sg < 0 else 90.0 + alpha), (-2.0 if main else (0.0 if back else (2.5 if idx % 2 == 0 else 1.2)))
    tri_dmax = lambda d: min(d, (sp * 0.78) / max(0.2, sum(1.0 / math.tan(math.radians(a)) if a < 89.0 else 0.1 for a in c_ang))) if n == 3 else d
    def c_bevs(d: float, min_b: float = bev):
        if n != 3: return min_b, min_b
        return max(min_b * 0.4, d / math.tan(math.radians(c_ang[0])) + 1.5 if c_ang[0] < 89.0 else min_b * 0.5), max(min_b * 0.4, d / math.tan(math.radians(c_ang[1])) + 1.5 if c_ang[1] < 89.0 else min_b * 0.5)
    tf = lambda a, b, va, vb, bl=0.0, br=0.0: [(a, vy(va)), (b, vy(va)), (b - br, vy(vb)), (a + bl, vy(vb))]
    def put(sf, pts, hv=0.0, ang=None, ct=None):
        pieces[f"{tag}_{sf}"] = _tf(pts, fr); hinges.append((f"{tag}{sf}_Hinge", _tr((fx0, vy(hv)), fr), _tr((fx1, vy(hv)), fr)))
        if ang is not None: angles[f"{tag}{sf}_Hinge"] = ang
        if ct is not None: creases[f"{tag}{sf}_Hinge"] = ct
    if sty in ("tuck", "cap") and main:
        ld = tri_dmax(min(max(dp, opp) if sty == "tuck" else opp, opp * (0.62 if n == 3 else (0.54 if n == 5 else (0.94 if n >= 6 else 0.96)))))
        th = min(dp, opp * (0.35 if n == 3 else 0.58), ld * 0.52 if n == 3 else 1e9)
        bl, br = c_bevs(ld) if n == 3 else ((min(sp * 0.22, ld * 0.25), min(sp * 0.22, ld * 0.25)) if n == 5 else ((min(sp * 0.18, 7.0), min(sp * 0.18, 7.0)) if n >= 6 else (0.0, 0.0)))
        put("Lid", tf(fx0, fx1, 0, ld, bl, br), 0, base_ang - (4.0 if n == 3 else 2.0))
        lx0, lx1 = fx0 + bl, fx1 - br; tw_b = max(0.2, min(th * 0.35, (lx1 - lx0) * 0.15))
        pieces[f"{tag}_Tuck"] = _tf(tf(lx0, lx1, ld, ld + th, tw_b, tw_b), fr)
        hinges.append((f"{tag}Tuck_Hinge", _tr((lx0, vy(ld)), fr), _tr((lx1, vy(ld)), fr))); angles[f"{tag}Tuck_Hinge"] = 178.0 if n == 3 else 92.0
    elif sty in ("pyramid", "twist"):
        rin = (sp * 0.5) / math.tan(math.pi / max(3, n)) if n >= 3 else 0.0
        ap = 84.0 if sty == "twist" else (math.degrees(math.asin(min(1.0, rin / dp))) if n >= 3 and dp > rin + 1e-3 else 90.0)
        put("Tip", tri_iso(fx0, fx1, y0, vy(dp), apex_shift=sp * 0.22 if sty == "twist" else 0.0), 0, max(2.0, ap - alpha if sg < 0 else ap + alpha))
    elif sty == "arch" and (main or back or n <= 3):
        put("Arch", arch_cap(fx0, fx1, y0, vy(min(dp, max(4.0, opp * 0.46))), segs=6), 0, base_ang + (-2.0 if main else (-0.5 if back else 0.0)))
    elif sty == "cat-ear":
        put("Crown" if (main or back) else "Ear", arch_cap(fx0, fx1, y0, vy(dp * 0.75), segs=6) if (main or back) else tri_iso(fx0, fx1, y0, vy(dp * 1.15)), 0, (68.0 if (main or back) else 45.0) + (-alpha if sg < 0 else alpha))
    elif sty in ("gable", "handle") and (main or back):
        rh = max(dp, opp * 0.58); pit = math.degrees(math.asin(min(0.95, 0.5 * opp / max(rh, 1.0))))
        rgh = (max(24.0, dp * 0.75) if sty == "handle" else min(16.0, dp * 0.5)) - (0.0 if main else 1.5)
        put("Roof", tf(fx0, fx1, 0, rh), 0, max(5.0, pit - alpha - (0.6 if main else 0.9)))
        put("Ridge", tf(fx0, fx1, rh, rh + rgh), rh, pit + (1.2 if main else 1.5), CreaseType.MOUNTAIN)
        if sty == "handle": cuts.append(_tf(hole_oval(cx, vy(rh + rgh * 0.5), min(sp * 0.55, 65.0), min(rgh * 0.52, 22.0), segs=12), fr))
    elif sty in ("gable", "handle"): put("Gus", tri_iso(fx0, fx1, y0, vy(min(dp, opp * 0.50))), 0, base_ang + 2.5)
    elif sty == "turn-top": put("Cuff", tf(fx0, fx1, 0, dp, bev, bev), 0, 180.0)
    elif sty == "double-wall":
        rim = min(dp * 0.4, opp * 0.25); rb = min(sp * 0.42, rim + 1.0); dx0, dx1 = fx0 + rb, fx1 - rb; db = min(bev, max(0.0, (dx1 - dx0) * 0.2))
        put("Rim", tf(fx0, fx1, 0, rim, rb, rb), 0, base_ang)
        pieces[f"{tag}_Drop"] = _tf(tf(dx0, dx1, rim, rim + dp * 0.6, db, db), fr)
        hinges.append((f"{tag}Drop_Hinge", _tr((dx0, vy(rim)), fr), _tr((dx1, vy(rim)), fr))); angles[f"{tag}Drop_Hinge"] = 90.0
    elif sty == "lock" and main:
        dl = tri_dmax(min(dp, opp * (0.52 if n == 3 else 0.85))); bl, br = c_bevs(dl * 0.55)
        th_l = min(sp * 0.17, max(2.0, (sp - sum(c_bevs(dl * 0.95))) * 0.42)) if n == 3 else sp * 0.17
        put("Lock", _step_poly(fx0, fx1, vy(0), vy(dl * 0.55), vy(dl * 0.95), th_l + min(3.0, sp * 0.04), th_l, max(bl, br)), 0, base_ang - (4.0 if n == 3 else 2.0))
    elif sty == "lock" and back:
        dr = tri_dmax(min(dp, opp * (0.45 if n == 3 else 0.82))); bl, br = c_bevs(dr); put("Recv", tf(fx0, fx1, 0, dr, bl, br), 0, base_ang + (0.0 if n == 3 else 0.5))
        cuts.append(_tf(hole_rect(0.5 * (fx0 + bl + fx1 - br), vy(dr * 0.45), min(sp * 0.38, max(6.0, sp - bl - br - 4.0)), max(2.2, dr * 0.16)), fr))
    elif sty == "snap-123" and (main or back):
        sd, ad, nh = min(dp * 0.7, opp * 0.43), min(dp * 1.18, opp * 0.73), sp * (0.2 if back else 0.16)
        put("Anc" if back else "Wed", _step_poly(fx0, fx1, vy(0), vy(sd), vy(ad), nh if back else nh + min(6.0, sp * 0.12), nh + min(4.0, sp * 0.08) if back else nh, min(sd * 0.25, sp * 0.12)), 0, base_ang + (-2.5 if back else 0.0))
    elif sty == "snap-123":
        ed = min(sp * 0.46, opp * 0.85, dp * 1.1); es, eb, hx, rel = ed * 0.56, min(ed * 0.14, sp * 0.15), fx0 + sp * 0.54, max(0.5, 2.0 * cal)
        put("Ear", [(fx0, vy(0)), (fx1, vy(0)), (fx1 - eb, vy(es)), (hx + rel, vy(es)), (hx, vy(ed)), (fx0 + eb, vy(ed))], 0, base_ang + (1.0 if (idx % 2 == 1 or (n == 4 and idx == 2)) else 2.5))
    elif sty == "auto-lock":
        r = min(sp * 0.42, dp * 0.85)
        pieces[f"{tag}_AutoMain"], pieces[f"{tag}_AutoDiag"] = _tf([(fx0, vy(0)), (fx1, vy(0)), (fx1, vy(dp)), (fx0 + r, vy(dp)), (fx0 + r, vy(r))], fr), _tf([(fx0, vy(0)), (fx0 + r, vy(r)), (fx0, vy(r))], fr)
        hinges.extend([(f"{tag}Auto_Hinge", _tr((fx0, vy(0)), fr), _tr((fx1, vy(0)), fr)), (f"{tag}Diag_Hinge", _tr((fx0, vy(0)), fr), _tr((fx0 + r, vy(r)), fr))])
        angles[f"{tag}Auto_Hinge"], creases[f"{tag}Diag_Hinge"], angles[f"{tag}Diag_Hinge"] = base_ang, CreaseType.MOUNTAIN, 180.0
    elif sty == "sealed" or not (back and sty in ("tuck", "cap")):
        du = tri_dmax(min(dp, opp * (0.48 if n == 3 else (0.90 if n == 4 else (0.22 if (main or back) else 0.12)))) if sty == "sealed" else min(dp, opp * (0.34 if n == 3 else (0.18 if n >= 5 else 0.50))))
        bl, br = c_bevs(du, max(bev, 0.08 * sp + 2.0) if n == 4 else (max(bev, min(sp * 0.36, 0.30 * sp)) if n >= 5 else bev))
        put("Flap", tf(fx0, fx1, 0, du, bl, br), 0, base_ang + (3.0 if n == 3 and not (main or back) else off))
        if sty == "sealed" and main: glues.append((_tr((fx0 + bl, vy(du * 0.55)), fr), _tr((fx1 - br, vy(du * 0.55)), fr), f"{tag}_Glue"))


def make_prism_strip(
    name: str, widths: Sequence[float], height: float, *, thickness: float = 0.45, substrate: str = "folding-boxboard-fbb",
    taper: float = 0.0, top_style: str = "tuck", bot_style: str = "tuck", corner_angle: Optional[float] = None,
    top_h: float = 28.0, bot_h: float = 24.0, has_glue: bool = True, glue_w: float = 12.0,
    panel_cutouts=None, notch_slots=(), wall_inset: float = 0.0, geometry_note: Optional[str] = None,
) -> OrigamiCreasePattern:
    """Build a parametric n-panel polygonal prism strip (2/3/4/5/6/8 panels)."""
    if len(widths) not in {2, 3, 4, 5, 6, 8} or top_style not in PRISM_TOPS or bot_style not in PRISM_BOTS: raise ValueError("Invalid prism config")
    h, cal, tp = _num("height", height, pos=True), _num("thickness", thickness, nonneg=True), _num("taper", taper)
    th, bh, gw, wi = _num("top_h", top_h, pos=True), _num("bot_h", bot_h, pos=True), _num("glue_w", glue_w, pos=True), _num("wall_inset", wall_inset, nonneg=True)
    n, raw_ws, alpha = len(widths), [_num("width", w, pos=True) for w in widths], 0.0
    tri_raw = _tri_metrics(raw_ws) if (n == 3 and corner_angle is None and abs(tp) <= 1e-9) else None
    if tri_raw:
        ta = tri_raw[0]; ws = [raw_ws[i] + panel_allowance(cal, min(0.5 * (ta[i - 1] + ta[i]), 180.0)) for i in range(3)]
        tri_res = _tri_metrics(ws); turns = tri_res[0] if tri_res else [120.0] * 3
    else:
        turn = 360.0 / n if corner_angle is None else _num("corner_angle", corner_angle, pos=True)
        if n >= 3 and abs(tp) > 1e-9 and abs(tp / h) < math.tan(math.pi / n) - 1e-4:
            st = (tp / h) / math.tan(math.pi / n); alpha = math.degrees(math.asin(max(-0.95, min(0.95, st))))
            if corner_angle is None: turn = math.degrees(math.acos(max(-1.0, min(1.0, (1.0 - st * st) * math.cos(2.0 * math.pi / n) + st * st))))
        ws, turns = [w + panel_allowance(cal, min(turn, 180.0)) for w in raw_ws], [turn] * n
    if min(ws) - 2.0 * tp <= 2.0: raise ValueError("taper leaves insufficient panel top width")
    tri_bot, tri_top = (_tri_metrics(ws) if n == 3 else None), (_tri_metrics([max(2.0, w - 2.0 * tp) for w in ws]) if n == 3 else None)
    frs, slot, bevx = _frames(ws, h, tp), min(2.0 * cal + 1.0, min(ws) * 0.14) + 2.0 * min(wi, min(ws) * 0.15), max(0.0, -tp / h) + 0.05
    fi, bi, drop = *((1, 3) if n == 4 else ((0, 1) if n == 2 else (0, n // 2))), min(th, h * 0.38)
    yt = ([0.0, drop, drop, 0.0, 0.0] if n == 4 else [drop * 0.5 * (1.0 - math.cos(2.0 * math.pi * (k - bi - 0.5) / n)) for k in range(n + 1)]) if top_style == "slant" else ([0.0, drop, drop, 0.0, 0.0] if (top_style == "display" and n == 4) else [0.0] * (n + 1))
    pieces, hinges, angles, creases, cuts, glues, slits = {}, [], {}, {}, [], [], []
    if has_glue: _add_glue_flap(pieces, hinges, angles, glues, frs[0], h, tp, gw, turns[-1], yt[0])
    for i, (w, fr) in enumerate(zip(ws, frs)):
        tlx, trx = (tp + (yt[i] / h) * tp if abs(tp) > 1e-9 else 0.0), (w - tp - (yt[i + 1] / h) * tp if abs(tp) > 1e-9 else w)
        u0, u1 = tlx + 0.12 * (trx - tlx), trx - 0.12 * (trx - tlx)
        pieces[f"Panel_{i}"] = _tf([(tlx, 0.0), (u0, 0.0), (u0 + 4.0, drop), (u1 - 4.0, drop), (u1, 0.0), (trx, 0.0), (w, h), (0.0, h)] if (top_style == "display" and n != 4 and i == fi) else [(tlx, yt[i]), (trx, yt[i + 1]), (w, h), (0.0, h)], fr)
        if i > 0: hinges.append((f"WallHinge_{i}", _tr((tlx, yt[i]), fr), _tr((0.0, h), fr))); angles[f"WallHinge_{i}"] = turns[i - 1]
        opp_bot = tri_bot[1][i] if tri_bot else (ws[i] / math.tan(math.pi / n) if n >= 5 else (ws[(i + 1) % n] if n >= 3 else w))
        opp_top = tri_top[1][i] if tri_top else ((ws[i] - 2.0 * tp) / math.tan(math.pi / n) if n >= 5 else (max(6.0, ws[(i + 1) % n] - 2.0 * tp) if n >= 3 else max(6.0, w - 2.0 * tp)))
        if top_style == "display" and i == bi:
            fx0, fx1 = tlx + slot * 0.5, trx - slot * 0.5; pieces["TopHeader"] = _tf(arch_cap(fx0, fx1, 0.0, -th, segs=6), fr)
            hinges.append(("TopHeader_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr))); creases["TopHeader_Hinge"], angles["TopHeader_Hinge"] = CreaseType.MOUNTAIN, 5.0
        elif top_style == "slant" and i == bi:
            fx0, fx1 = tlx + slot * 0.5, trx - slot * 0.5; s_deg = math.degrees(math.atan2(drop, opp_top))
            s_len, tk = max(6.0, math.hypot(drop, opp_top) - 1.5), min(18.0, max(6.0, h - drop - 6.0)); tk_b = min(4.0, (fx1 - fx0) * 0.15)
            pieces["Top_Lid"], pieces["Top_Tuck"] = _tf([(fx0, 0.0), (fx1, 0.0), (fx1, -s_len), (fx0, -s_len)], fr), _tf([(fx0, -s_len), (fx1, -s_len), (fx1 - tk_b, -s_len - tk), (fx0 + tk_b, -s_len - tk)], fr)
            hinges.extend([("TopLid_Hinge", _tr((fx0, 0.0), fr), _tr((fx1, 0.0), fr)), ("TopTuck_Hinge", _tr((fx0, -s_len), fr), _tr((fx1, -s_len), fr))])
            angles["TopLid_Hinge"], angles["TopTuck_Hinge"] = 90.0 + s_deg - alpha, max(5.0, 90.0 - s_deg)
        elif top_style not in ("open", "slant", "display"): _prism_flap(pieces, hinges, angles, creases, cuts, glues, f"Top_{i}", fr, tlx, trx, 0.0, -1.0, th, top_style, slot, opp_top, n, i == fi, i == bi, bevx, cal, alpha, i, tri_top[2][i] if tri_top else (60.0, 60.0), 3.5 if top_style in ("tuck", "cap") else 0.0)
        if bot_style != "open": _prism_flap(pieces, hinges, angles, creases, cuts, glues, f"Bot_{i}", fr, 0.0, w, h, 1.0, bh, bot_style, slot, opp_bot, n, i == fi, i == bi, bevx, cal, alpha, i, tri_bot[2][i] if tri_bot else (60.0, 60.0), 3.5 if bot_style in ("tuck", "cap") else 0.0)
    for k, specs in (panel_cutouts.items() if isinstance(panel_cutouts, dict) else (panel_cutouts or ())):
        idx = int(str(k).split("_")[-1])
        for sp in (specs if isinstance(specs, (list, tuple)) and specs and not isinstance(specs[0], (str, int, float)) else [specs]): cuts.append(_resolve_cutout(sp, 0.5 * ws[idx], 0.5 * h, ws[idx], h, frs[idx]))
    for it in notch_slots:
        if len(it) == 3 and isinstance(it[2], str): slits.append(it)
        elif isinstance(it[0], str): cuts.append(_tf(hole_rect(0.5 * ws[it[1]], (0.15 if it[0] == "top" else 0.85) * h, it[2], it[3], min(it[2], it[3]) * 0.2), frs[it[1]]))
        else: cuts.append(_tf(hole_rect(0.5 * ws[it[0]] + (it[1] if len(it) > 3 else 0.0), 0.5 * h + (it[2] if len(it) > 3 else 0.0), it[-2], it[-1]), frs[it[0]]))
    return build_assembled(name, pieces, hinges, thickness=cal, substrate=substrate, angle_overrides=angles, crease_overrides=creases, cutouts=cuts, glue_lines=glues, slits=slits, geometry_note=geometry_note)


def make_tray_shell(
    name: str, width: float, depth: float, wall_h: float, *, thickness: float = 1.5, substrate: str = "rigid-greyboard-plus-wrap",
    shape: str = "rect", lid_mode: str = "none", cuff_h: float = 0.0, divider: int = 0, chamfer: float = 0.0,
    corner_flaps: bool = True, geometry_note: Optional[str] = None,
) -> OrigamiCreasePattern:
    """Build a polygonal rigid or folding tray shell with optional lid, cuff, and divider slots."""
    if shape not in TRAY_SHAPES or lid_mode not in TRAY_LIDS or isinstance(divider, bool) or not isinstance(divider, int) or divider < 0: raise ValueError("Invalid tray args")
    w, d, h = _num("width", width, pos=True), _num("depth", depth, pos=True), _num("wall_h", wall_h, pos=True)
    cal, ch, chm = _num("thickness", thickness, nonneg=True), _num("cuff_h", cuff_h, nonneg=True), _num("chamfer", chamfer, nonneg=True)
    c = min(chm if chm > 0 else min(w, d) * 0.18, min(w, d) * 0.42)
    base = {"triangle": [(0.0, 0.0), (w, 0.0), (0.5 * w, d)], "chamfered": [(c, 0.0), (w - c, 0.0), (w, c), (w, d - c), (w - c, d), (c, d), (0.0, d - c), (0.0, c)],
            "hexagon": [(w * 0.25, 0.0), (w * 0.75, 0.0), (w, 0.5 * d), (w * 0.75, d), (w * 0.25, d), (0.0, 0.5 * d)]}.get(shape, rect(0.0, 0.0, w, d))
    m, pieces, hinges, angles, cuts, norms = len(base), {"Floor": base}, [], {}, [], []
    back_lid = lid_mode in ("flip-hinged", "segmented-flip", "drawer-sleeve", "trifold")
    for i in range(m):
        a, b = base[i], base[(i + 1) % m]; dx, dy = b[0] - a[0], b[1] - a[1]; el = math.hypot(dx, dy); nx, ny = dy / el, -dx / el
        norms.append((nx, ny, el, a, b)); ao, bo = _ext(pieces, hinges, angles, f"Wall_{i}", a, b, nx, ny, h, 55.0 if (lid_mode == "drawbridge" and i == m // 2) else None)
        if shape == "pedestal" and not ((i == 0 and back_lid) or (i == 3 and lid_mode == "book")):
            ld = ch if ch > 0 else min(h * 0.45, min(w, d) * 0.15); ins = min(ld + 0.6, el * 0.42); tx, ty = dx / el, dy / el
            al, bl = (ao[0] + nx * ld + tx * ins, ao[1] + ny * ld + ty * ins), (bo[0] + nx * ld - tx * ins, bo[1] + ny * ld - ty * ins)
            pieces[f"Ledge_{i}"] = _clean_poly([ao, bo, bl, al]); hinges.append((f"LedgeHinge_{i}", ao, bo))
            _ext(pieces, hinges, angles, f"Skirt_{i}", al, bl, nx, ny, h * 0.7)
        elif (lid_mode == "cuff" or ch > 0) and not (i == 0 and back_lid) and not ((shape == "rect" and i == 3 or shape == "chamfered" and i == 6) and lid_mode == "book"):
            ins = min(1.0, el * 0.1); _ext(pieces, hinges, angles, f"Cuff_{i}", (ao[0] + dx / el * ins, ao[1] + dy / el * ins), (bo[0] - dx / el * ins, bo[1] - dy / el * ins), nx, ny, ch if ch > 0 else min(12.0, h * 0.55), 180.0)
    if corner_flaps and shape in ("rect", "pedestal") and lid_mode != "drawbridge" and (tab := min(h * 0.85, max(4.0, h - cal - 1.0), w * 0.45)) > 1.5:
        ct = min(tab * 0.3, h * 0.3)
        for lbl, xw, xo, ye, yt in (("LB", 0.0, -h, 0.0, -tab), ("LF", 0.0, -h, d, d + tab), ("RB", w, w + h, 0.0, -tab), ("RF", w, w + h, d, d + tab)):
            sx, sy = (-1.0 if xo < xw else 1.0), (-1.0 if yt < ye else 1.0)
            pieces[f"Tab_{lbl}"] = _clean_poly([(xw, ye), (xo, ye), (xo, yt - sy * ct), (xo - sx * ct, yt), (xw, yt)]); hinges.append((f"TabHinge_{lbl}", (min(xw, xo), ye), (max(xw, xo), ye)))
    elif corner_flaps and shape not in ("rect", "pedestal"):
        for i in range(m):
            nx, ny, el, _, b = norms[i]; nx2, ny2 = norms[(i + 1) % m][:2]
            if math.acos(max(-1.0, min(1.0, nx * nx2 + ny * ny2))) > 0.35 and (th := min(h * 0.7, el * 0.38)) > 2.0:
                bx, by = 0.65 * nx + 0.35 * nx2, 0.65 * ny + 0.35 * ny2; bl = math.hypot(bx, by); p0, p1 = b, (b[0] + nx * th, b[1] + ny * th)
                pieces[f"CTab_{i}"] = _clean_poly([p0, (b[0] + bx / bl * th * 0.55, b[1] + by / bl * th * 0.55), p1]); hinges.append((f"CTabHinge_{i}", p0, p1))
    b_nx, b_ny, b_len, ba, bb = norms[0]; boa, bob = (ba[0] + b_nx * h, ba[1] + b_ny * h), (bb[0] + b_nx * h, bb[1] + b_ny * h)
    if back_lid and shape in ("rect", "pedestal"):
        sd = d * 0.5 if lid_mode == "segmented-flip" else d; la, lb = _ext(pieces, hinges, angles, "LidMain", boa, bob, 0.0, -1.0, sd)
        if lid_mode == "flip-hinged":
            tk = min(h * 0.75, 22.0); pieces["LidTuck"] = trap(la[0] + 1.0, -h - d - tk, lb[0] - 1.0, -h - d, top_l=min(tk * 0.3, b_len * 0.1), top_r=min(tk * 0.3, b_len * 0.1)); hinges.append(("LidTuckHinge", (la[0] + 1.0, -h - d), (lb[0] - 1.0, -h - d)))
        elif lid_mode == "segmented-flip": _ext(pieces, hinges, angles, "LidFront", la, lb, 0.0, -1.0, d - sd, 0.0)
        else: la, lb = _ext(pieces, hinges, angles, "LidFrontWall", la, lb, 0.0, -1.0, h); _ext(pieces, hinges, angles, "LidUnderLip", la, lb, 0.0, -1.0, min(d * 0.35, 20.0))
    elif back_lid and lid_mode == "segmented-flip":
        pieces["LidMain"], pieces["LidFront"], c0, c1 = _split_y([(x, -h - y) for x, y in base], -h - 0.5 * d)
        hinges.extend([("LidHinge", boa, bob), ("LidFrontHinge", c0, c1)]); angles["LidFrontHinge"] = 0.0
    elif back_lid: pieces["LidMain"] = _clean_poly([(x, -h - y) for x, y in base]); hinges.append(("LidHinge", boa, bob))
    elif lid_mode == "book":
        if shape == "chamfered":
            pieces["BookCover"] = _clean_poly([(-h - x, y) for x, y in base]); hinges.append(("BookHinge", (-h, c), (-h, d - c)))
            _ext(pieces, hinges, angles, "BookLip", (-h - w, c), (-h - w, d - c), -1.0, 0.0, min(15.0, h * 0.75))
        else: la, lb = _ext(pieces, hinges, angles, "BookCover", (-h, 0.0), (-h, d), -1.0, 0.0, w); _ext(pieces, hinges, angles, "BookLip", la, lb, -1.0, 0.0, min(15.0, h * 0.75))
    if divider > 0:
        cx, cy = sum(p[0] for p in base) / m, sum(p[1] for p in base) / m; iw, idp, st = *((w * 0.72, d * 0.6) if shape in ("rect", "pedestal") else (w * 0.36, d * 0.32)), max(1.2, 2.0 * cal + 0.4)
        cuts.extend(hole_rect(cx - iw * 0.5 + iw * (k + 1) / (divider + 1), cy + (k - (divider - 1) * 0.5) * 0.4, st, max(6.0, idp - k * 2.5)) for k in range(divider))
    return build_assembled(name, pieces, hinges, thickness=cal, substrate=substrate, angle_overrides=angles, cutouts=cuts, geometry_note=geometry_note)
