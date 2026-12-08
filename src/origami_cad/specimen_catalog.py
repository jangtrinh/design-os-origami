"""Unified clean-room catalog of all 102 parametric packaging specimens."""
from typing import Any, Callable, Dict, List, Tuple

from origami_cad.geometry import OrigamiCreasePattern
from origami_cad.preview_model import build_preview_model
from origami_cad.specimen_bags import SPECIMEN_BAGS
from origami_cad.specimen_carriers import SPECIMEN_CARRIERS
from origami_cad.specimen_folding_a1 import SPECIMEN_FOLDING_A1
from origami_cad.specimen_folding_a2 import SPECIMEN_FOLDING_A2
from origami_cad.specimen_folding_b1 import SPECIMEN_FOLDING_B1
from origami_cad.specimen_folding_b2 import SPECIMEN_FOLDING_B2
from origami_cad.specimen_rigid_a import SPECIMEN_RIGID_A
from origami_cad.specimen_rigid_b import SPECIMEN_RIGID_B

SpecimenFactory = Callable[[], OrigamiCreasePattern]
SpecimenEntry = Tuple[str, str, str, str, SpecimenFactory]

FAMILY_LABELS: Dict[str, str] = {
    "bags": "Shopping Bags",
    "rigid": "Rigid Boxes",
    "folding": "Folding Boxes",
    "carriers": "Gift Card Carriers",
}

SPECIMENS: Tuple[SpecimenEntry, ...] = (
    *SPECIMEN_BAGS,
    *SPECIMEN_RIGID_A,
    *SPECIMEN_RIGID_B,
    *SPECIMEN_FOLDING_A1,
    *SPECIMEN_FOLDING_A2,
    *SPECIMEN_FOLDING_B1,
    *SPECIMEN_FOLDING_B2,
    *SPECIMEN_CARRIERS,
)

SPECIMEN_MAP: Dict[str, SpecimenEntry] = {entry[0]: entry for entry in SPECIMENS}


def all_specimens() -> List[Dict[str, str]]:
    """Return metadata dictionaries for all specimens in canonical catalog order."""
    return [
        {
            "slug": slug,
            "label": label,
            "family": family,
            "family_label": FAMILY_LABELS[family],
            "series": series,
        }
        for slug, label, family, series, _ in SPECIMENS
    ]


def build_specimen(slug: str) -> OrigamiCreasePattern:
    """Build and return the OrigamiCreasePattern for a registered specimen slug."""
    entry = SPECIMEN_MAP.get(slug) if isinstance(slug, str) else None
    if entry is None:
        raise ValueError(f"Unknown specimen slug: {slug!r}")
    return entry[4]()


def specimen_summary(slug: str) -> Dict[str, Any]:
    """Build a specimen and preview model and return its CAD summary record."""
    cp = build_specimen(slug)
    _, label, family, series, _ = SPECIMEN_MAP[slug]
    model = build_preview_model(cp)
    min_x, min_y, max_x, max_y = cp.bounding_box()
    return {
        "slug": slug,
        "label": label,
        "family": family,
        "family_label": FAMILY_LABELS[family],
        "series": series,
        "source_name": cp.name,
        "substrate": getattr(cp, "substrate", "folding-boxboard-fbb"),
        "thickness_mm": cp.thickness_mm,
        "width_mm": round(max_x - min_x, 2),
        "height_mm": round(max_y - min_y, 2),
        "face_count": len(model["faces"]),
        "hinge_count": len(model["hinges"]),
        "locked_hinges": int(model.get("locked_hinges", 0)),
        "fold_mode": model.get("fold_mode", "rigid-tree"),
        "preview_available": bool(model["available"]),
        "max_gap_mm": round(float(model.get("continuity", {}).get("max_gap_mm", 0.0)), 6),
        "geometry_note": getattr(cp, "geometry_note", None) or "",
    }
