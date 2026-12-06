"""Import verified benchmark tables into the slide's portable numerical snapshot.

Usage: python tools/import_supg_profiles.py retained-table-folder published-table-folder
Retained tables contain P1+SUPG and partner-code cuts; published tables supply P2.
"""
from pathlib import Path
import hashlib
import json
import math
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def read_table(path):
    lines = path.read_text().splitlines()
    headers = [h.strip().split('(')[0].strip() for h in re.split(r'\t+|\s{2,}', lines[0].strip())]
    rows = [list(map(float, line.split())) for line in lines[1:] if line.strip()]
    assert rows and all(len(row) == len(rows[0]) for row in rows)
    assert all(math.isfinite(v) for row in rows for v in row)
    positions = [row[0] for row in rows]
    assert positions == sorted(positions) and min(positions) >= 0 and max(positions) <= 2
    return headers, positions, rows


def main(folder, published):
    sources = {}
    panels = []
    for step, observable, partner, cea_name, scale in (
            ('03', 'T_BB', 'T_BB', 'T_BB', 1),
            ('11', 'lambdaC_BB', 'DNP_BB', 'Dsrc_BB', 1e17)):
        curves = []
        metadata = json.loads((folder/f'p1-step{step}-metadata.json').read_text())
        assert metadata['status'] == 'complete' and metadata['convergence']['converged']
        assert metadata['configuration']['element'] == 'P1' and metadata['configuration']['supg']
        for origin, prefix, role in [(folder, 'p1', 'p1_supg'),
                                     (published, 'published', 'p2_unstabilised')]:
            name = f'{prefix}-step{step}-{observable}'
            _, y, rows = read_table(origin/name)
            curves.append({'label': prefix, 'role': role, 'positions': y,
                           'values': [r[1] for r in rows]})
            sources[name] = hashlib.sha256((origin/name).read_bytes()).hexdigest()
        assert curves[0]['positions'] == curves[1]['positions']
        path = folder/f'cnrs-step{step}-{partner}'
        headers, y, rows = read_table(path)
        for j, name in enumerate(headers[1:], 1):
            curves.append({'label': name, 'role': 'reference', 'positions': y,
                           'values': [r[j] for r in rows]})
        sources[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        for code in ('CEA-diff', 'CEA-SP3', 'CEA-S8'):
            path = folder/f'{code}-step{step[0]}.{step[1]}-{cea_name}.txt'
            _, y, rows = read_table(path)
            curves.append({'label': code, 'role': 'reference', 'positions': y,
                           'values': [r[1] for r in rows]})
            sources[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        assert sum(c['role'] == 'reference' for c in curves) == 9
        panels.append({'step': step, 'observable': observable, 'scale': scale,
                       'p1_metadata': metadata, 'curves': curves})
    record = {'provenance': {
        'published_p2': json.loads((published/'provenance.json').read_text()),
        'p1_root': 'fisso:/data/Cavity_FreeFEM/benchmark-20261103/benchmark/fixed-flow',
        'reference_validation': json.loads((folder/'import-validation.json').read_text()),
        'comparison': 'Published P2 unstabilised versus retained P1+SUPG; polynomial order and stabilisation both change. No claim of identical binary meshes or independently isolated SUPG effect.'},
              'raw_table_sha256': sources, 'panels': panels}
    output = ROOT/'assets/authored/supg/profiles.json'
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(json.dumps(record, indent=2)+'\n')
    print('Imported two panels, eleven curves each; original published P2 tables and retained P1+SUPG.')


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
