"""Parametric packaging dieline generators combining origami crease patterns with industrial packaging standards."""

from origami_cad.packaging_tuck_box import generate_miura_ori_sleeve, generate_tuck_box
from origami_cad.packaging_hex_petal import generate_hexagonal_petal_box
from origami_cad.packaging_pillow import generate_pillow_box
from origami_cad.packaging_diamond import generate_diamond_faceted_box
from origami_cad.packaging_gable import generate_gable_handle_box
from origami_cad.packaging_crash_lock import generate_crash_lock_box
from origami_cad.packaging_tray import generate_zero_glue_tray
from origami_cad.packaging_sleeve_tray import generate_sleeve_tray
from origami_cad.packaging_food_box import generate_food_box
from origami_cad.packaging_fefco_0201 import generate_fefco_0201
from origami_cad.packaging_fefco_0427 import generate_fefco_0427
from origami_cad.packaging_shopping_bag import generate_euro_shopping_bag
from origami_cad.packaging_rigid_box import generate_rigid_2piece_box
from origami_cad.packaging_origami_envelope import generate_origami_envelope
from origami_cad.packaging_tuck_123 import generate_tuck_123_bottom

__all__ = [
    "generate_tuck_box",
    "generate_miura_ori_sleeve",
    "generate_hexagonal_petal_box",
    "generate_pillow_box",
    "generate_diamond_faceted_box",
    "generate_gable_handle_box",
    "generate_crash_lock_box",
    "generate_zero_glue_tray",
    "generate_sleeve_tray",
    "generate_food_box",
    "generate_fefco_0201",
    "generate_fefco_0427",
    "generate_euro_shopping_bag",
    "generate_rigid_2piece_box",
    "generate_origami_envelope",
    "generate_tuck_123_bottom",
]
