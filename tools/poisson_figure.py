"""Plot the actual FreeFEM P1 teaching-example solution as a vector heatmap."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'assets/authored/poisson'
SOURCE = ROOT/'examples/poisson.edp'


def source_hash():
    paths = [Path(__file__), OUT/'solution.json', SOURCE,
             ROOT/'defencefonts.sty', ROOT/'requirements-figures.txt']
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()


def ensure_figure():
    data = json.loads((OUT/'solution.json').read_text())
    if data['metadata']['source_sha256'] != hashlib.sha256(SOURCE.read_bytes()).hexdigest():
        raise RuntimeError('Poisson example changed: rerun python tools/run_poisson_example.py')
    manifest = OUT/'build.json'
    if manifest.exists() and (OUT/'solution.pdf').exists():
        record = json.loads(manifest.read_text())
        if (record['source_sha256'] == source_hash() and record['output_sha256']
                == hashlib.sha256((OUT/'solution.pdf').read_bytes()).hexdigest()):
            print('Poisson heatmap: up to date', flush=True)
            return
    python = ROOT/'.venv'/('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python), str(Path(__file__)), '--generate'], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix()+os.pathsep+os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    import matplotlib.tri as tri
    import numpy as np
    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False, 'text.usetex': True,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defencefonts}\usepackage{amsmath}',
        'font.family': 'serif', 'font.size': 9, 'savefig.transparent': True,
    })
    record = json.loads((OUT/'solution.json').read_text())
    vertices = np.asarray(record['vertices'])
    triangles = tri.Triangulation(vertices[:, 0], vertices[:, 1], record['triangles'])
    fig = plt.figure(figsize=(6.4/2.54, 5.4/2.54))
    ax = fig.add_axes([.18, .20, .58, .6874])
    # Rasterise only the interpolated P1 colour field; labels remain LaTeX/vector.
    # This avoids contour-polygon seams in PGF/PDF viewers.
    image = ax.tripcolor(triangles, vertices[:, 2], shading='gouraud',
                        cmap='inferno', vmin=0, vmax=.075, rasterized=True)
    ax.set(aspect='equal', xlim=(0, 1), ylim=(0, 1), xlabel=r'$x$', ylabel=r'$y$',
           xticks=[0, .5, 1], yticks=[0, .5, 1])
    ax.xaxis.labelpad = 4
    ax.yaxis.labelpad = 4
    bar = fig.colorbar(image, cax=fig.add_axes([.80, .20, .04, .6874]),
                       ticks=[0, .025, .05, .075])
    bar.ax.set_title(r'$u$', pad=6)
    bar.ax.tick_params(labelsize=7, length=2, pad=3)
    ax.tick_params(labelsize=8)
    fig.savefig(OUT/'solution.pdf', backend='pgf', dpi=400)
    plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({
        'source_sha256': source_hash(),
        'output_sha256': hashlib.sha256((OUT/'solution.pdf').read_bytes()).hexdigest()
    }, indent=2)+'\n')


if __name__ == '__main__':
    generate() if '--generate' in sys.argv else ensure_figure()
