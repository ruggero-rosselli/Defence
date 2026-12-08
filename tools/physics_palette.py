"""Physics identity fills, read from the presentation's authoritative style file."""
from pathlib import Path
import re

STYLE = Path(__file__).resolve().parents[1] / 'defencestyle.sty'
source = STYLE.read_text(encoding='utf-8-sig')
PHYSICS = {}
for key, name in [('neutronics', 'Neutronics'), ('dnp', 'DNP'), ('energy', 'Energy'),
                  ('flow', 'Flow'), ('decay_heat', 'DecayHeat')]:
    match = re.search(r'\\definecolor\{defence' + name + r'\}\{RGB\}\{([\d,]+)\}', source)
    if match is None:
        raise ValueError(f'Missing physics colour: defence{name}')
    PHYSICS[key] = '#' + ''.join(f'{int(value):02x}' for value in match.group(1).split(','))


def split_fill(ax, patch, right_colour):
    """Keep an existing box's shape and border; tint its right half separately."""
    from copy import copy
    from matplotlib.patches import Rectangle
    bounds = patch.get_bbox()
    right = Rectangle((bounds.x0 + bounds.width / 2, bounds.y0 - .1),
                      bounds.width / 2 + .1, bounds.height + .2,
                      facecolor=right_colour, edgecolor='none')
    right.set_clip_path(patch)
    ax.add_patch(right)
    border = copy(patch)
    border.set_facecolor('none')
    ax.add_patch(border)
