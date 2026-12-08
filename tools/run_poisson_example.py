"""Run the unchanged teaching example on fisso and export its P1 solution.

Usage: python tools/run_poisson_example.py
Only an isolated /tmp directory is used on the remote host. No study checkout
or remote project file is read or changed.
"""
from pathlib import Path
import hashlib
import json
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'examples' / 'poisson.edp'
OUTPUT = ROOT / 'assets' / 'authored' / 'poisson' / 'solution.json'
BINARY = '/home/ruggero/.local/bin/FreeFem++'
EXPORT = r'''
// Export only: the example above is unchanged.
ofstream data("solution.txt");
data.precision(17);
data << Th.nv << " " << Th.nt << endl;
for (int i=0; i<Th.nv; ++i)
    data << Th(i).x << " " << Th(i).y << " "
         << u(Th(i).x,Th(i).y) << endl;
for (int k=0; k<Th.nt; ++k)
    data << Th[k][0] << " " << Th[k][1] << " " << Th[k][2] << endl;
'''


def command(args):
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


def main():
    source = SOURCE.read_bytes()
    remote = command(['ssh', 'fisso', 'mktemp -d /tmp/defence-poisson.XXXXXXXX']).strip()
    if not re.fullmatch(r'/tmp/defence-poisson\.[A-Za-z0-9]+', remote):
        raise RuntimeError(f'Unexpected temporary directory: {remote!r}')
    # Disable core dumps and graphics; no interactive display is needed.
    run = f'cd {shlex.quote(remote)} && ulimit -c 0 && {BINARY} -nw -v 1 run.edp'
    with tempfile.TemporaryDirectory(prefix='defence-poisson-') as local:
        local = Path(local)
        combined = local / 'run.edp'
        combined.write_bytes(source + b'\n' + EXPORT.encode('utf-8'))
        command(['scp', str(combined), f'fisso:{remote}/run.edp'])
        log = command(['ssh', 'fisso', run])
        command(['scp', f'fisso:{remote}/solution.txt', str(local / 'solution.txt')])
        lines = (local / 'solution.txt').read_text().splitlines()
    nv, nt = map(int, lines[0].split())
    vertices = [list(map(float, row.split())) for row in lines[1:1 + nv]]
    triangles = [list(map(int, row.split())) for row in lines[1 + nv:]]
    assert nv == 441 and nt == 800 and len(triangles) == nt
    assert all(len(t) == 3 and min(t) >= 0 and max(t) < nv for t in triangles)
    values = [v[2] for v in vertices]
    boundary = [abs(z) for x, y, z in vertices if x in (0, 1) or y in (0, 1)]
    assert len(boundary) == 80 and max(boundary) < 1e-12
    assert min(values) >= -1e-12 and 0.07 < max(values) < 0.08
    version = re.search(r'FreeFem\+\+[^\r\n]*', log)
    if version is None:
        raise RuntimeError('FreeFem version missing from run log:\n' + log)
    record = {
        'metadata': {
            'source': 'examples/poisson.edp',
            'source_sha256': hashlib.sha256(source).hexdigest(),
            'freefem_version': version.group(0).strip(),
            'run_command': 'ssh fisso ' + shlex.quote(run),
            'mesh': {'generator': 'square(20,20)', 'vertices': nv, 'triangles': nt},
            'finite_element': 'P1', 'domain': '[0,1] x [0,1]',
            'equation': '-laplacian(u) = 1',
            'boundary_conditions': 'u = 0 on all four sides (labels 1,2,3,4)',
            'minimum': min(values), 'maximum': max(values),
            'boundary_maximum_absolute_value': max(boundary),
            'vertex_columns': ['x', 'y', 'u'], 'triangle_index_base': 0,
        },
        'vertices': vertices, 'triangles': triangles,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record['metadata'], indent=2))


if __name__ == '__main__':
    main()
