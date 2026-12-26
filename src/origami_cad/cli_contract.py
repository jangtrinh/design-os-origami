"""Generated contract from the parser, generator signatures and product source."""
import argparse
import hashlib
import inspect
import json
from pathlib import Path

from origami_cad.cli import create_parser
from origami_cad.product_registry import PRODUCTS
from origami_cad import packaging
from origami_cad.printer_profile_export import DEFAULT_SPOTS
from origami_cad.specimen_catalog import SPECIMEN_MAP

SKILL = Path('skills/es-origami-cad')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_hash(repo):
    """Bind every runtime module, including validation/protocol, by relative name."""
    tree = Path(repo) / 'src/origami_cad'
    return digest(b''.join(p.relative_to(repo).as_posix().encode() + b'\0' + p.read_bytes()
                           for p in sorted(tree.rglob('*.py'))))


def model_parameters():
    out = {}
    for slug, _, function in PRODUCTS:
        defaults = {k: p.default for k, p in inspect.signature(getattr(packaging, function)).parameters.items()
                    if k in {'width', 'depth', 'height', 'wall_height', 'radius', 'thickness'}}
        if 'wall_height' in defaults:
            defaults['height'] = defaults.pop('wall_height')
        defaults['thickness'] = 0.5  # CLI default overrides generator caliper.
        if slug == 'diamond-box':
            defaults['width'] = 50.0  # Historical CLI override, unlike registry default.
        out[slug] = defaults
    out['deer-base'] = {'width': 200.0}
    out['miura-ori'] = {}
    return out


def unused_size_flags(args):
    """Size flags the caller changed that this model never reads, and the ones it does read."""
    used, defaults = model_parameters()[args.type], create_parser().parse_args(['generate'])
    names = ('width', 'depth', 'height', 'radius', 'thickness')
    return [n for n in names if n not in used and getattr(args, n) != getattr(defaults, n)], sorted(used)


def drawn_sizes(args):
    """Every size the model reads, with its default where the caller gave none."""
    return {name: default if getattr(args, name) is None else getattr(args, name)
            for name, default in model_parameters()[args.type].items()}


def contract_data(repo):
    parser = create_parser()
    generate = next(a for a in parser._actions if a.dest == 'command').choices['generate']
    arguments = [{'flags': a.option_strings,
                  'type': 'bool' if isinstance(a, argparse._StoreTrueAction) else getattr(a.type, '__name__', 'str'),
                  'choices': a.choices, 'default': a.default} for a in generate._actions if a.dest != 'help']
    return dict(schema_version=1, source_hash=source_hash(repo), arguments=arguments,
                parameters=model_parameters(), profiles=['presentation', 'printer'],
                workflow_profile_limits={'miura-ori': ['presentation'], 'deer-base': ['presentation']},
                output_names={'presentation': ['{name}.svg', '{name}.dxf', '{name}_viewer.html'],
                              'printer': ['{name}_printer.pdf', '{name}_printer.dxf']},
                spots=DEFAULT_SPOTS, bleed_mm=3.0,
                specimen_command='specimen', specimen_count=len(SPECIMEN_MAP),
                specimen_slugs=sorted(SPECIMEN_MAP),
                limits=['Sampled source-derived continuity is not continuous-time or physical fit proof.',
                        'Printer PDF: five spots, 1 pt; DXF: mm/y-up. Recipient import unverified.',
                        'Allowance heuristic_045t (0.45*t at 90 deg) default preserved; neutral_axis_arc (+57.1% at t=0.5) opt-in via --allowance-mode.'])


def render_contract(repo):
    payload = json.dumps(contract_data(repo), sort_keys=True, indent=2, allow_nan=False)
    return ('<!-- sha256: ' + digest(payload.encode()) + ' -->\n'
            '# Generated executable contract\n\nDo not edit. Run `python3 scripts/skill_contract.py`.\n\n'
            '```json\n' + payload + '\n```\n').encode()


def contract_current(repo):
    path = Path(repo) / SKILL / 'contract.md'
    return (source_hash(repo) == LOADED_SOURCE_HASH and path.is_file() and
            not path.is_symlink() and path.read_bytes() == render_contract(repo))


# Long-lived MCP processes must not attest newly edited source while executing
# already-imported Python code. Restart after any runtime source mutation.
LOADED_SOURCE_HASH = source_hash(Path(__file__).resolve().parents[2])
