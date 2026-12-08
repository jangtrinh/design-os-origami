"""Offline named checks: contract, input, files, receipt, layers, folds, topology,
DXF, printer spots/exchange, preview, studio OBJ, catalogue and hashes. No taste verdicts.
"""
from pathlib import Path
import re
import tempfile

from origami_cad.artifact_checks import check_presentation, check_printer, check_studio_obj, svg_structure
from origami_cad.artifact_topology import violations
from origami_cad.artifact_workflow import blanks_for_spec, expected_names, normalize_spec, strict_json
from origami_cad.cli_contract import SKILL, contract_current, digest, source_hash
from origami_cad.dieline_export import export_svg
from origami_cad.preview_model import build_preview_model
from origami_cad.preview_recording import continuity_records_match, preview_records_match
from origami_cad.printer_profile_export import export_printer_dxf, export_printer_pdf

DIAGNOSTICS = {
    'contract': 'regenerate contract.md from the current product source',
    'input': 'use a bounded valid request with applicable finite dimensions',
    'artifact-files': 'restore the complete manifest-listed regular files inside the run',
    'artifact-receipt': 'restore a complete source-bound artifact.json receipt',
    'svg-layers': 'restore CUT and CREASE separation and all four layer colors',
    'fold-metadata': 'restore source mountain/valley data-fold attributes',
    'topology': 'restore the valid source contour, slit attachments and fold segments',
    'dxf-layers': 'restore the source presentation DXF layers and coordinates',
    'printer-spots': 'use five distinct valid spot names',
    'printer-exchange': 'regenerate source-scaled spot PDF and mm/y-up DXF with recorded bleed',
    'preview-status': 'preserve the source-derived unavailable state and qualified model',
    'studio-obj': 'regenerate source-bound studio OBJ, MTL and manifest',
    'catalog-consistency': 'regenerate catalogue artifacts using their recorded inputs',
    'artifact-hashes': 'restore artifact bytes matching the receipt hashes',
}
MAX_ARTIFACT = 16 * 1024 * 1024


def safe_file(root, name):
    """No symlinks, traversal or absolute manifest paths, including ancestors."""
    path = Path(name)
    if not isinstance(name, str) or path.is_absolute() or path.as_posix() != name or '..' in path.parts or not path.parts:
        raise ValueError('Unsafe artifact path')
    target = root / path
    if root.is_symlink() or any(p.is_symlink() for p in [target, *target.parents] if p == root or root in p.parents):
        raise ValueError('Linked artifact path')
    if not target.is_file() or target.stat().st_size > MAX_ARTIFACT:
        raise ValueError('Missing or oversized artifact')
    return target


def validate(repo, output):
    repo, root = Path(repo).resolve(), Path(output).absolute()
    failures = set()

    def result():
        return [key + ': ' + value for key, value in DIAGNOSTICS.items() if key in failures]

    if not contract_current(repo):
        failures.add('contract')
        return result()
    try:
        receipt = strict_json(safe_file(root, 'artifact.json').read_bytes())
        required = {'schema_version', 'spec', 'source_hash', 'contract_hash', 'files', 'profiles', 'blanks'}
        if not isinstance(receipt, dict) or set(receipt) != required or receipt['schema_version'] != 1:
            raise ValueError('Incomplete receipt')
    except (OSError, ValueError, TypeError):
        failures.add('artifact-receipt')
        return result()
    try:
        spec = normalize_spec(receipt['spec'])
        if spec != receipt['spec']:
            raise ValueError('Request is not normalized')
    except (ValueError, TypeError, OverflowError):
        # Spot failure is distinct from generic dimensions/unknown parameters.
        try:
            from origami_cad.printer_profile_export import resolve_spots
            resolve_spots(receipt['spec'].get('printer', {}).get('spots', {}))
        except (ValueError, TypeError, AttributeError):
            failures.add('printer-spots')
        if not failures:
            failures.add('input')
        return result()
    try:
        blanks = blanks_for_spec(spec)
    except (ValueError, TypeError, OverflowError, ZeroDivisionError):
        failures.add('input')
        return result()
    expected = expected_names(spec, blanks)
    if (not isinstance(receipt['files'], dict) or set(receipt['files']) != set(expected) or
            any(not isinstance(v, str) or not re.fullmatch('[0-9a-f]{64}', v) for v in receipt['files'].values())):
        failures.add('artifact-files')
        return result()
    files = {}
    for name in expected:
        try:
            files[name] = safe_file(root, name).read_bytes()
        except (ValueError, OSError):
            failures.add('artifact-files')
    if failures:
        return result()
    if (receipt['source_hash'] != source_hash(repo) or
            receipt['contract_hash'] != digest((repo / SKILL / 'contract.md').read_bytes()) or
            receipt['profiles'] != spec['profiles']):
        failures.add('artifact-receipt')
        return result()
    models = [build_preview_model(cp) for cp in blanks]
    recorded = receipt['blanks']
    if (not isinstance(recorded, list) or len(recorded) != len(blanks) or
            any(not isinstance(row, dict) or set(row) != {'name', 'bounding_box', 'thickness_mm', 'preview'} or
                row['name'] != cp.name or row['bounding_box'] != list(cp.bounding_box()) or
                row['thickness_mm'] != cp.thickness_mm for row, cp in zip(recorded, blanks))):
        failures.add('artifact-receipt')
        return result()
    if any(not preview_records_match(row['preview'], model, cp)
           for row, model, cp in zip(recorded, models, blanks)):
        failures.add('preview-status')
    if spec['preview_requirement'] == 'available' and any(not m['available'] for m in models):
        failures.add('preview-status')
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        for cp, model in zip(blanks, models):
            if spec['type'] not in ['deer-base', 'miura-ori'] and any(violations(cp).values()):
                failures.add('topology')
            if 'presentation' in spec['profiles']:
                check_presentation(cp, model, files, temp, failures)
            if 'printer' in spec['profiles']:
                check_printer(cp, spec['printer'], files, temp, failures)
            check_studio_obj(cp, spec, files, temp, failures)
    # Semantic failures take precedence over the incidental stale artifact hash.
    if not failures and any(digest(data) != receipt['files'][name] for name, data in files.items()):
        failures.add('artifact-hashes')
    return result()


def validate_catalog(repo, catalog):
    """Regenerate recorded catalogue inputs, never unrelated custom-run defaults."""
    try:
        for entry in strict_json(Path(catalog).read_bytes()):
            if 'run' in entry:
                failures = validate(repo, Path(catalog).parent / entry['run'])
            else:
                spec = normalize_spec(entry['inputs'])
                candidates = blanks_for_spec(spec)
                cp = next(c for c in candidates if c.name == entry['source_name'])
                model = build_preview_model(cp)
                failures = (entry['preview_available'] != model['available'] or
                            entry['caliper_mm'] != cp.thickness_mm or not
                            continuity_records_match(entry['continuity'], model.get('continuity'), model, cp))
                with tempfile.TemporaryDirectory() as tmp:
                    folder = Path(tmp)
                    parent = Path(catalog).parent.parent
                    actual = {k: safe_file(parent, name).read_bytes() for k, name in entry['files'].items()}
                    expected = {'svg': export_svg(cp, folder / 'blank.svg').encode(),
                                'pdf': export_printer_pdf(cp, folder / 'blank.pdf', spec['printer']['bleed_mm'], spec['printer']['spots']),
                                'dxf': export_printer_dxf(cp, folder / 'blank.dxf', spec['printer']['bleed_mm'], spec['printer']['spots']).encode()}
                    failures = failures or actual != expected
            if failures:
                return ['catalog-consistency: ' + DIAGNOSTICS['catalog-consistency']]
        return []
    except (OSError, ValueError, TypeError, KeyError, StopIteration):
        return ['catalog-consistency: ' + DIAGNOSTICS['catalog-consistency']]
