"""Physics identity fills, read from the presentation's authoritative style file."""
from pathlib import Path
import re

STYLE = Path(__file__).resolve().parents[1] / 'defensestyle.sty'
source = STYLE.read_text(encoding='utf-8-sig')
PHYSICS = {}
for key, name in [('neutronics', 'Neutronics'), ('energy', 'Energy'),
                  ('flow', 'Flow'), ('decay_heat', 'DecayHeat')]:
    match = re.search(r'\\definecolor\{defense' + name + r'\}\{RGB\}\{([\d,]+)\}', source)
    if match is None:
        raise ValueError(f'Missing physics colour: defense{name}')
    PHYSICS[key] = '#' + ''.join(f'{int(value):02x}' for value in match.group(1).split(','))
