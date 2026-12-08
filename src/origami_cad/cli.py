"""Command Line Interface for origami-cad."""

import argparse
import json
from pathlib import Path

from origami_cad.dieline_export import export_dxf, export_svg
from origami_cad.figurative import generate_deer_bird_base
from origami_cad.packaging import generate_miura_ori_sleeve
from origami_cad.product_registry import product_blanks
from origami_cad.specimen_catalog import SPECIMEN_MAP, all_specimens, build_specimen
from origami_cad.viewer_html import generate_viewer_html


def _add_export_options(subparser):
    subparser.add_argument(
        "--allowance-mode",
        choices=["heuristic_045t", "neutral_axis_arc"],
        default="heuristic_045t",
        help="Bend allowance formula mode",
    )
    subparser.add_argument("--substrate", type=str, default=None, help="Optional substrate metadata label")
    subparser.add_argument("--studio-obj", action="store_true", help="Also export caliper-extruded .obj/.mtl/studio_manifest.json")
    subparser.add_argument("--output-dir", type=str, default="./output", help="Output directory")
    subparser.add_argument("--profile", choices=["presentation", "printer"], default="presentation")
    subparser.add_argument("--bleed-mm", type=float, default=3.0, help="Printer bleed outside CUT, in mm")
    for kind in ("cut", "crease", "perforation", "bleed", "glue"):
        subparser.add_argument("--spot-" + kind, help="Printer spot/layer name override")


def create_parser():
    parser = argparse.ArgumentParser(description="DESIGN:OS Origami CAD & Packaging Generator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: generate
    gen_p = subparsers.add_parser("generate", help="Generate packaging dieline and 3D folding viewer")
    gen_p.add_argument(
        "--type",
        choices=[
            "tuck-box", "miura-ori", "hex-petal", "diamond-box", "zero-glue-tray",
            "gable-box", "pillow-box", "crash-lock-box", "fefco-0201", "fefco-0427",
            "sleeve-tray", "food-box", "euro-shopping-bag", "rigid-2piece-box",
            "origami-envelope", "tuck-123-bottom", "deer-base",
        ],
        default="tuck-box",
        help="Pattern type",
    )
    gen_p.add_argument("--width", type=float, default=None, help="Width in mm (default depends on model)")
    gen_p.add_argument("--depth", type=float, default=None, help="Depth in mm (default depends on model)")
    gen_p.add_argument("--height", type=float, default=None, help="Height in mm; tray wall height (default depends on model)")
    gen_p.add_argument("--radius", type=float, default=40.0, help="Base radius in mm (for hex-petal)")
    gen_p.add_argument("--thickness", type=float, default=0.5, help="Paperboard caliper/thickness in mm")
    _add_export_options(gen_p)

    # Subcommand: specimen
    spec_p = subparsers.add_parser("specimen", help="Generate dieline and 3D viewer for a registered 102-specimen model")
    spec_p.add_argument("--slug", choices=sorted(SPECIMEN_MAP), default=None, help="Specimen slug to export")
    spec_p.add_argument("--list", action="store_true", help="Print sorted specimen catalog metadata as JSON and exit")
    _add_export_options(spec_p)

    return parser


def generate_blanks(args):
    """One reusable dispatch boundary; preserves the original CLI defaults."""
    if getattr(args, "command", "generate") == "specimen":
        blanks = (build_specimen(args.slug),)
    elif args.type == "deer-base":
        blanks = (generate_deer_bird_base(size=args.width if args.width is not None else 200.0),)
    elif args.type == "miura-ori":
        blanks = (generate_miura_ori_sleeve(),)
    else:
        width = 50.0 if args.type == "diamond-box" and args.width is None else args.width
        blanks = product_blanks(
            args.type, width=width, depth=args.depth, height=args.height,
            radius=args.radius, thickness=args.thickness,
        )
    allowance_mode = getattr(args, "allowance_mode", "heuristic_045t")
    substrate = getattr(args, "substrate", None)
    for cp in blanks:
        cp.allowance_mode = allowance_mode
        if substrate is not None:
            cp.substrate = substrate
    return blanks


def main():
    parser = create_parser()
    args = parser.parse_args()
    if args.command == "specimen":
        if args.list:
            print(json.dumps(sorted(all_specimens(), key=lambda row: row["slug"]), indent=2))
            return
        if not args.slug:
            parser.error("--slug is required unless --list is specified")

    try:
        blanks = generate_blanks(args)
    except ValueError as error:
        parser.error(str(error))
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for cp in blanks:
        _export_blank(cp, args, out_dir, parser)


def _export_blank(cp, args, out_dir, parser):
    """Export each physical blank independently; a two-piece product never overlaps nets."""
    if args.profile == "printer":
        from origami_cad.printer_profile_export import export_printer_dxf, export_printer_pdf
        names = {
            kind: getattr(args, "spot_" + kind)
            for kind in ("cut", "crease", "perforation", "bleed", "glue")
            if getattr(args, "spot_" + kind) is not None
        }
        pdf = out_dir / f"{cp.name}_printer.pdf"
        dxf = out_dir / f"{cp.name}_printer.dxf"
        try:
            export_printer_pdf(cp, pdf, args.bleed_mm, names)
            export_printer_dxf(cp, dxf, args.bleed_mm, names)
        except ValueError as error:
            parser.error(str(error))
        print(f"[✓] Printer profile: {pdf}\n    - DXF mm/y-up: {dxf}")
    else:
        svg_file = out_dir / f"{cp.name}.svg"
        dxf_file = out_dir / f"{cp.name}.dxf"
        html_file = out_dir / f"{cp.name}_viewer.html"
        export_svg(cp, str(svg_file))
        export_dxf(cp, str(dxf_file))
        generate_viewer_html(cp, str(html_file))
        print(f"[✓] Generated Origami CAD Model: {cp.name}")
        print(f"    - SVG 2D Dieline:  {svg_file}")
        print(f"    - DXF 2D CAD:      {dxf_file}")
        print(f"    - 3D Fold Viewer:  {html_file}")

    if getattr(args, "studio_obj", False):
        from origami_cad.studio_export import export_studio_obj
        obj_file = out_dir / f"{cp.name}_studio.obj"
        try:
            export_studio_obj(
                cp, str(obj_file), fold_t=1.0,
                substrate=getattr(args, "substrate", None),
                allowance_mode=getattr(args, "allowance_mode", None),
            )
        except ValueError as error:
            parser.error(str(error))
        print(f"    - Studio 3D OBJ:   {obj_file}")


if __name__ == "__main__":
    main()
