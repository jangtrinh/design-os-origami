"""Per-blank SVG, DXF, HTML viewer, printer spot, studio OBJ, and strict JSON checks."""
import json
import math
import re
import xml.etree.ElementTree as ET

from origami_cad.dieline_export import export_dxf, export_svg
from origami_cad.preview_recording import preview_records_match
from origami_cad.printer_profile_export import export_printer_dxf, export_printer_pdf
from origami_cad.studio_export import compute_obj_vertex_sha256, export_studio_obj


def strict_json(data):
    """Bound nesting before platform JSON parser to avoid release-specific recursion limits."""
    text = data.decode('utf-8') if isinstance(data, bytes) else data
    depth, quoted, escaped = 0, False, False
    for char in text:
        if quoted:
            escaped, quoted = (False, True) if escaped else (char == '\\', char != '"')
        elif char == '"':
            quoted = True
        elif char in '[{':
            depth += 1
            if depth > 64:
                raise ValueError('JSON nesting exceeds64 levels')
        elif char in ']}':
            depth -= 1

    def pairs(values):
        out = {}
        for key, value in values:
            if key in out:
                raise ValueError('Duplicate JSON key')
            out[key] = value
        return out

    def invalid(value):
        raise ValueError('Non-finite JSON number')

    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError('Non-finite JSON number')
        return number

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid, parse_float=finite_float)
    except RecursionError as error:
        raise ValueError('JSON parser nesting limit exceeded') from error


def svg_structure(text):
    tree = ET.fromstring(text)
    groups = {g.get('id'): g for g in tree.iter() if g.tag.rsplit('}', 1)[-1] == 'g'}
    return tree, groups


def check_presentation(cp, model, files, temp, failures):
    expected_svg = export_svg(cp, temp / 'expected.svg')
    try:
        svg_failures_before = set(failures)
        tree, groups = svg_structure(files[cp.name + '.svg'])
        reference, reference_groups = svg_structure(expected_svg)
        layer_ok = all(name in groups and groups[name].attrib == reference_groups[name].attrib
                       for name in ['CUT', 'CREASE', 'PERFORATE', 'GLUE'])
        styles = lambda t: [n.text for n in t.iter() if n.tag.endswith('style')]
        if styles(tree) != styles(reference):
            layer_ok = False
        if not layer_ok:
            failures.add('svg-layers')
        else:
            for name in ['CUT', 'CREASE', 'PERFORATE', 'GLUE']:
                actual_lines, source_lines = list(groups[name]), list(reference_groups[name])
                if len(actual_lines) != len(source_lines):
                    failures.add('topology')
                    continue
                for actual, source in zip(actual_lines, source_lines):
                    if actual.get('data-fold') != source.get('data-fold'):
                        failures.add('fold-metadata')
                    attrs = lambda n: {k: v for k, v in n.attrib.items() if k != 'data-fold'}
                    if actual.tag != source.tag or attrs(actual) != attrs(source):
                        failures.add('topology')
            if tree.attrib != reference.attrib:
                failures.add('topology')
        if failures == svg_failures_before and ET.tostring(tree) != ET.tostring(reference):
            failures.add('topology')  # Includes unknown sibling geometry and duplicate groups.
    except (ET.ParseError, ValueError):
        failures.add('svg-layers')

    if files[cp.name + '.dxf'] != export_dxf(cp, temp / 'expected.dxf').encode():
        failures.add('dxf-layers')

    try:
        html = files[cp.name + '_viewer.html'].decode()
        actual = strict_json(re.search(r'<script[^>]*id="fold-model"[^>]*>(.*?)</script>', html, re.S).group(1))
        if not preview_records_match(actual, model, cp):
            failures.add('preview-status')
        # Compare every renderer byte; only checked JSON diagnostics may vary across math libs.
        from origami_cad.viewer_html import generate_viewer_html
        generate_viewer_html(cp, temp / 'expected.html')
        reference_html = (temp / 'expected.html').read_text()
        pattern = r'(<script[^>]*id="fold-model"[^>]*>)(.*?)(</script>)'
        reference_payload = re.search(pattern, reference_html, re.S).group(2)
        normalized_html = re.sub(pattern, lambda m: m.group(1) + reference_payload + m.group(3), html, flags=re.S)
        if normalized_html != reference_html:
            failures.add('preview-status')
    except (AttributeError, ValueError, UnicodeError):
        failures.add('preview-status')


def check_printer(cp, settings, files, temp, failures):
    try:
        pdf = export_printer_pdf(cp, temp / 'expected.pdf', settings['bleed_mm'], settings['spots'])
        dxf = export_printer_dxf(cp, temp / 'printer.dxf', settings['bleed_mm'], settings['spots']).encode()
        if files[cp.name + '_printer.pdf'] != pdf or files[cp.name + '_printer.dxf'] != dxf:
            failures.add('printer-exchange')
    except ValueError:
        failures.add('printer-exchange')


def check_studio_obj(cp, spec, files, temp, failures):
    if not spec.get('studio_obj'):
        return
    obj_name = cp.name + '_studio.obj'
    mtl_name = cp.name + '_studio.mtl'
    man_name = cp.name + '_studio_manifest.json'
    try:
        ref_dir = temp / 'studio_ref'
        ref_dir.mkdir(exist_ok=True)
        ref_obj = ref_dir / obj_name
        ref_man = ref_dir / man_name
        expected_manifest = export_studio_obj(
            cp, ref_obj, fold_t=1.0,
            substrate=spec.get('substrate'),
            allowance_mode=spec.get('allowance_mode', 'heuristic_045t'),
            manifest_path=ref_man,
        )
        obj_bytes = files[obj_name]
        mtl_bytes = files[mtl_name]
        if obj_bytes != ref_obj.read_bytes() or mtl_bytes != ref_obj.with_suffix('.mtl').read_bytes():
            failures.add('studio-obj')
            return
        actual_manifest = strict_json(files[man_name])
        if (actual_manifest != expected_manifest or
                actual_manifest.get('mesh_vertex_sha256') != compute_obj_vertex_sha256(obj_bytes.decode('utf-8'))):
            failures.add('studio-obj')
    except (OSError, ValueError, TypeError, UnicodeError):
        failures.add('studio-obj')
