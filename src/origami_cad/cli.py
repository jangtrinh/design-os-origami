"""Command Line Interface for origami-cad."""

import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile

from origami_cad.artifact_topology import require_cuttable
from origami_cad.dieline_export import export_dxf, export_svg, move_set
from origami_cad.figurative import generate_deer_bird_base
from origami_cad.geometry_allowance import ALLOWANCE_MODES, requested_allowance_mode
from origami_cad.packaging import generate_miura_ori_sleeve
from origami_cad.packaging_constraints import size_warnings
from origami_cad.product_registry import product_blanks
from origami_cad.specimen_catalog import SPECIMEN_MAP, all_specimens, build_specimen
from origami_cad.viewer_html import generate_viewer_html

LATEST_MANIFEST = "studio_manifest.json"  # always the last blank written; every blank also keeps its own


def _add_export_options(subparser):
    subparser.add_argument(
        "--allowance-mode",
        choices=list(ALLOWANCE_MODES),
        default=ALLOWANCE_MODES[0],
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
    with requested_allowance_mode(getattr(args, "allowance_mode", ALLOWANCE_MODES[0])):
        blanks = _drawn_blanks(args)
    substrate = getattr(args, "substrate", None)
    if substrate is not None:
        for cp in blanks:
            cp.substrate = substrate
    return blanks


def _drawn_blanks(args):
    if getattr(args, "command", "generate") == "specimen":
        return (build_specimen(args.slug),)
    if args.type == "deer-base":
        return (generate_deer_bird_base(size=args.width if args.width is not None else 200.0),)
    if args.type == "miura-ori":
        return (generate_miura_ori_sleeve(),)
    width = 50.0 if args.type == "diamond-box" and args.width is None else args.width
    return product_blanks(
        args.type, width=width, depth=args.depth, height=args.height,
        radius=args.radius, thickness=args.thickness,
    )


def _warn_about_sizes(args):
    from origami_cad.cli_contract import drawn_sizes, unused_size_flags  # imports this parser
    unused, used = unused_size_flags(args)
    for name in unused:
        print(f"warning: --{name} has no effect on {args.type}; it uses {', '.join(used) or 'no size flags'}", file=sys.stderr)
    for text in size_warnings(drawn_sizes(args)):
        print(f"warning: {text}", file=sys.stderr)


def _note_unmoved_net(args, blanks):
    """A net without a bend-allowance term is the same in every mode; say so instead of implying a change."""
    if args.allowance_mode == ALLOWANCE_MODES[0]:
        return
    try:
        default = generate_blanks(argparse.Namespace(**{**vars(args), "allowance_mode": ALLOWANCE_MODES[0]}))
    except ValueError:  # legal only in the requested mode, so the mode did change it
        return
    if [cp.creases for cp in blanks] == [cp.creases for cp in default]:
        print(f"note: --allowance-mode {args.allowance_mode} does not change this net; "
              f"{', '.join(cp.name for cp in blanks)} has no bend-allowance term at this caliper", file=sys.stderr)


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
        if getattr(args, "type", None) not in ("miura-ori", "deer-base"):  # open research patterns, not cartons
            for cp in blanks:
                require_cuttable(cp)
        report = _publish(blanks, args, Path(args.output_dir))
    except ValueError as error:
        parser.error(str(error))
    except ArithmeticError:
        parser.error("these sizes are too large or too small to draw")
    except OSError as error:
        parser.error(f"cannot write to {args.output_dir}: {error.strerror or error}")
    if args.command == "generate":
        _warn_about_sizes(args)
    _note_unmoved_net(args, blanks)
    print("\n".join(report))


def _publish(blanks, args, out_dir):
    """Write the whole set aside first, so an export that fails leaves no partial die-cut files."""
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".origami-cad-", dir=out_dir) as stage:
        report = [line for cp in blanks for line in _export_blank(cp, args, Path(stage), out_dir)]
        replaced = [str(path) for path in move_set(Path(stage), out_dir) if path.name != LATEST_MANIFEST]
    if replaced:
        print(f"warning: replaced {len(replaced)} file(s) that held a different result: {', '.join(replaced)}", file=sys.stderr)
    return report


def _export_blank(cp, args, stage, out_dir):
    """Export each physical blank independently; a two-piece product never overlaps nets."""
    report = []
    if args.profile == "printer":
        from origami_cad.printer_profile_export import export_printer_dxf, export_printer_pdf
        names = {
            kind: getattr(args, "spot_" + kind)
            for kind in ("cut", "crease", "perforation", "bleed", "glue")
            if getattr(args, "spot_" + kind) is not None
        }
        pdf, dxf = f"{cp.name}_printer.pdf", f"{cp.name}_printer.dxf"
        export_printer_pdf(cp, stage / pdf, args.bleed_mm, names)
        export_printer_dxf(cp, stage / dxf, args.bleed_mm, names)
        report += [f"[✓] Printer profile: {out_dir / pdf}", f"    - DXF mm/y-up: {out_dir / dxf}"]
    else:
        svg, dxf, html = f"{cp.name}.svg", f"{cp.name}.dxf", f"{cp.name}_viewer.html"
        export_svg(cp, str(stage / svg))
        export_dxf(cp, str(stage / dxf))
        generate_viewer_html(cp, str(stage / html))
        report += [f"[✓] Generated Origami CAD Model: {cp.name}",
                   f"    - SVG 2D Dieline:  {out_dir / svg}",
                   f"    - DXF 2D CAD:      {out_dir / dxf}",
                   f"    - 3D Fold Viewer:  {out_dir / html}"]

    if getattr(args, "studio_obj", False):
        from origami_cad.studio_export import export_studio_obj
        obj = f"{cp.name}_studio.obj"
        export_studio_obj(
            cp, str(stage / obj), fold_t=1.0,
            substrate=getattr(args, "substrate", None),
            allowance_mode=getattr(args, "allowance_mode", None),
            manifest_path=stage / f"{cp.name}_studio_manifest.json",
        )
        shutil.copyfile(stage / f"{cp.name}_studio_manifest.json", stage / LATEST_MANIFEST)
        report.append(f"    - Studio 3D OBJ:   {out_dir / obj}")
    return report


if __name__ == "__main__":
    main()
