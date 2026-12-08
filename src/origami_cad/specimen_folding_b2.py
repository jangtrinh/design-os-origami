"""Series II Folding Box specimens (items 15-28): clean-room parametric dielines."""
from origami_cad.geometry import OrigamiCreasePattern
from origami_cad.specimen_builders import TRAY_LIDS, make_prism_strip, make_tray_shell


def generate_triangle_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Side-open triangular prism carton with interlocking top and tuck bottom."""
    return make_prism_strip(
        "TriangleBox_130x72x140", [130, 72, 72], 140.0,
        thickness=thickness, top_style="lock", bot_style="tuck", top_h=32.0, bot_h=32.0,
        geometry_note="Non-equilateral 3-panel carton (130x72x72 mm) with exact Law-of-Cosines turns, lock top, and tuck base.",
    )


def generate_polyomino_modular_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Chamfered modular partitioned tray with twin divider slots and left-hinged book cover."""
    return make_tray_shell(
        "PolyominoModularBox_120x80x40", 120.0, 80.0, 40.0, shape="chamfered", lid_mode="book",
        divider=2, chamfer=12.0, thickness=thickness, substrate="spot-uv-coated",
        geometry_note="Chamfered modular partitioned tray (120x80x40 mm, 12 mm facets) with twin floor slots and left-hinged book cover.",
    )


def generate_v_closure_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """4-panel V-pocket closure carton with lock top and 1-2-3 snap base."""
    return make_prism_strip(
        "VClosureBox_92x48x115", [92, 48, 92, 48], 115.0,
        thickness=thickness, substrate="spot-uv-coated", top_style="lock", bot_style="snap-123",
        top_h=28.0, bot_h=24.0,
        geometry_note="4-panel V-pocket carton with interlocking top tongue/slot closure and 1-2-3 snap base.",
    )


def generate_hinged_pyramid(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Strongly tapered 4-panel hinged pyramid showcase with open base."""
    return make_prism_strip(
        "HingedPyramid_78x96", [78, 78, 78, 78], 96.0,
        thickness=thickness, substrate="spot-uv-coated", taper=28.0, top_style="pyramid", bot_style="open", top_h=24.0,
        geometry_note="Steeply tapered 4-panel pyramid showcase (taper=28 mm) with frustum-compensated seams and open base.",
    )


def generate_glue_less_frame_box(thickness: float = 0.5) -> OrigamiCreasePattern:
    """Zero-glue hollow-wall frame tray with 14mm rollover cuffs."""
    return make_tray_shell(
        "GlueLessFrameBox_145x105x36", 145.0, 105.0, 36.0, lid_mode="cuff", cuff_h=14.0,
        thickness=thickness, substrate="folding-boxboard-fbb",
        geometry_note="Zero-glue hollow-wall rollover frame tray with 14 mm 180-deg zero-clearance locking cuffs.",
    )


def generate_integrated_divider_box(thickness: float = 0.55) -> OrigamiCreasePattern:
    """3-divider partitioned tray with trifold cabinet-style wrap lid."""
    return make_tray_shell(
        "IntegratedDividerBox_155x110x48", 155.0, 110.0, 48.0, divider=3, lid_mode="trifold",
        thickness=thickness, substrate="folding-boxboard-fbb",
        geometry_note="Partitioned 4-bay folding tray with 3 integral floor divider slots and 3-panel trifold cabinet cover.",
    )


def generate_slanted_box_insert(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Slanted showcase carton with 1-2-3 snap base and oval display cutout."""
    return make_prism_strip(
        "SlantedBoxInsert_84x64x108", [64, 84, 64, 84], 108.0,
        thickness=thickness, top_style="slant", bot_style="snap-123", top_h=28.0, bot_h=24.0,
        panel_cutouts={"Panel_1": dict(kind="oval", w=46.0, h=50.0, dy=10.0)},
        geometry_note="Slanted showcase carton with rear-hinged slant lid/tuck, oval front window, and 1-2-3 snap base.",
    )


def generate_a_frame_pillow_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Standing tapered A-frame pillow carton with arch top and sealed flat base."""
    return make_prism_strip(
        "AFramePillowBox_105x44x130", [44, 105, 44, 105], 130.0,
        thickness=thickness, taper=12.0, top_style="arch", bot_style="sealed", top_h=22.0, bot_h=22.0,
        geometry_note="Chordal 6-segment arch top with tapered A-frame walls (taper=12 mm) and sealed base; rigid-hinge preview approximates curved pillow top.",
    )


def generate_cut_away_pillow_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Cut-away slanted pillow carton with arch bottom and oval display window."""
    return make_prism_strip(
        "CutAwayPillowBox_102x40x118", [40, 102, 40, 102], 118.0,
        thickness=thickness, top_style="slant", bot_style="arch", top_h=28.0, bot_h=22.0,
        panel_cutouts={"Panel_1": dict(kind="oval", w=54.0, h=46.0, dy=10.0)},
        geometry_note="Slanted tuck lid, oval display window, and chordal arch base; rigid-hinge preview approximates curved pillow end.",
    )


def generate_standing_pillow_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Flat-base standing pillow carton with arch top and 1-2-3 snap base."""
    return make_prism_strip(
        "StandingPillowBox_96x42x140", [42, 96, 42, 96], 140.0,
        thickness=thickness, top_style="arch", bot_style="snap-123", top_h=22.0, bot_h=24.0,
        geometry_note="Chordal 6-segment arch pillow top paired with 1-2-3 snap base; rigid-hinge preview approximates curved top.",
    )


def generate_pencil_box(thickness: float = 0.45) -> OrigamiCreasePattern:
    """Slender hexagonal double-end tuck tube for pencils and cylindrical goods."""
    return make_prism_strip(
        "PencilBox_26x195", [26, 26, 26, 26, 26, 26], 195.0,
        thickness=thickness, corner_angle=60.0, top_style="tuck", bot_style="tuck", top_h=20.0, bot_h=20.0,
        geometry_note="Slender 6-panel 60-deg hexagonal tube with opposing top and bottom tuck closures.",
    )


def generate_swirled_pouch(thickness: float = 0.45) -> OrigamiCreasePattern:
    """6-panel chordal floral-fold pouch with twist top and pyramid base."""
    return make_prism_strip(
        "SwirledPouch_36x110", [36, 36, 36, 36, 36, 36], 110.0,
        thickness=thickness, corner_angle=60.0, top_style="twist", bot_style="pyramid", top_h=30.0, bot_h=28.0,
        geometry_note="Chordal 6-panel facet approximation of a swirled elastic floral-fold pouch; rigid-hinge preview approximates twist curvature.",
    )


def generate_book_box(thickness: float = 0.6) -> OrigamiCreasePattern:
    """Book-spine folding showcase box with hinged cover and front lip."""
    return make_tray_shell(
        "BookBox_135x175x34", 135.0, 175.0, 34.0, lid_mode="book",
        thickness=thickness, substrate="spot-uv-coated",
        geometry_note="1-piece book-spine showcase box with left-hinged cover panel and 15 mm tuck lip.",
    )


def generate_box_self_supporting_insert(thickness: float = 1.2) -> OrigamiCreasePattern:
    """Heavy-duty kraft tray with 2 dividers and flip-hinged lid."""
    lid_mode = "double-wall" if "double-wall" in TRAY_LIDS else "flip-hinged"
    return make_tray_shell(
        "SelfSupportingInsertBox_160x120x62", 160.0, 120.0, 62.0, divider=2, lid_mode=lid_mode,
        thickness=thickness, substrate="kraft-unbleached",
        geometry_note="Heavy-duty 1.2 mm kraft tray with twin integral floor divider slots and rear flip-hinged tuck lid.",
    )


SPECIMEN_FOLDING_B2 = (
    ("triangle-box", "Side-Open Triangular Prism Box", "folding", "Series II", generate_triangle_box),
    ("polyomino-modular-box", "Polyomino Modular Box", "folding", "Series II", generate_polyomino_modular_box),
    ("v-closure-box", "V-Pocket Closure Carton", "folding", "Series II", generate_v_closure_box),
    ("hinged-pyramid", "Hinged Pyramid Showcase", "folding", "Series II", generate_hinged_pyramid),
    ("glue-less-frame-box", "Glue-Less Hollow-Wall Frame Box", "folding", "Series II", generate_glue_less_frame_box),
    ("integrated-divider-box", "Cabinet Door Integrated Divider", "folding", "Series II", generate_integrated_divider_box),
    ("slanted-box-insert", "Slanted Box with Built-In Insert", "folding", "Series II", generate_slanted_box_insert),
    ("a-frame-pillow-box", "Standing A-Frame Pillow Box", "folding", "Series II", generate_a_frame_pillow_box),
    ("cut-away-pillow-box", "Cut-Away Profile Pillow Box", "folding", "Series II", generate_cut_away_pillow_box),
    ("standing-pillow-box", "Flat-Base Standing Pillow Box", "folding", "Series II", generate_standing_pillow_box),
    ("pencil-box", "Hexagonal Double-End Pencil Tube", "folding", "Series II", generate_pencil_box),
    ("swirled-pouch", "Swirled Floral-Fold Pouch", "folding", "Series II", generate_swirled_pouch),
    ("book-box", "Book-Spine Folding Showcase", "folding", "Series II", generate_book_box),
    ("box-self-supporting-insert", "Heavy-Duty Self-Supporting Insert Box", "folding", "Series II", generate_box_self_supporting_insert),
)
