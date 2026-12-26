"""Shared manufacturing-seam constraints for parametric carton blanks."""
import math

# The boards knowledge/caliper-allowance-and-substrate-anisotropy.md covers. A scope, not a limit: warn, never refuse.
# Between the two is neither too thick nor a likely unit mistake, so only the outer ends count.
BOARD_CALIPERS_MM = {'cartonboard': (0.3, 0.81), 'micro-flute corrugated': (1.2, 1.8)}
# No source gives a smallest box. This is a hint below every net in the library, whose smallest is 78 mm long.
SMALL_BOX_MM = 50.0


def _is_length(value, zero=False):
    return (isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            and (value > 0 or (zero and value == 0)))


def validate_sizes(values):
    """Reject sizes no board can have before a generator draws lines with them; other keys are ignored."""
    sizes = {'height' if name == 'wall_height' else name: value for name, value in values.items()
             if name in ('width', 'depth', 'height', 'wall_height', 'radius')}
    for name, value in sizes.items():
        if not _is_length(value):
            raise ValueError(f'{name} must be a finite positive size in mm, got {value!r}')
    caliper = values.get('thickness', 0.0)
    if not _is_length(caliper, zero=True):
        raise ValueError(f'thickness must be a finite caliper >= 0 in mm, got {caliper!r}')
    smallest = min(sizes, key=sizes.get, default=None)
    if smallest and caliper >= sizes[smallest]:
        raise ValueError(f'thickness ({caliper:g} mm) must be less than the smallest size ({smallest} '
                         f'{sizes[smallest]:g} mm); all lengths are in mm, so 500 micron board is 0.5')


def size_warnings(values):
    """What looks like a unit mistake in sizes that can still be drawn."""
    found, caliper = [], values.get('thickness', 0.0)
    low, high = min(a for a, _ in BOARD_CALIPERS_MM.values()), max(b for _, b in BOARD_CALIPERS_MM.values())
    if caliper and not low <= caliper <= high:
        found.append(f'thickness {caliper:g} mm is outside the {low:g} to {high:g} mm board this tool documents; '
                     'check the unit (0.5 mm = 500 micron = about 20 pt) and cut a sample first')
    largest = max((value * 2 if name == 'radius' else value for name, value in values.items() if name != 'thickness'),
                  default=SMALL_BOX_MM)
    if largest < SMALL_BOX_MM:
        found.append(f'the box is {largest:g} mm at its largest; sizes are in mm, so a box measured in cm needs numbers '
                     '10 times larger, in inches 25.4 times')
    return found


def size_label(value):
    """Size as written in a file name: 80.0 -> '80', 80.4 -> '80.4', so two sizes never share a file."""
    return str(int(value)) if value == int(value) else repr(float(value))


def validate_glue_flap(flap_width, receiving_span, name='glue_flap_width'):
    """Reject a requested seam flap that cannot fit its closing receiving panel."""
    for label, value in ((name, flap_width), ('receiving panel span', receiving_span)):
        if not _is_length(value):
            raise ValueError(f'{label} must be a finite positive length')
    if flap_width > receiving_span:
        raise ValueError(f'{name} ({flap_width:g} mm) must not exceed the receiving panel '
                         f'({receiving_span:g} mm); reduce the flap or enlarge the receiving panel')
