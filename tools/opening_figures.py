"""Editable opening schematics, exported as vector PDFs with LaTeX/Helvetica text.

Coordinates and canvas dimensions are in centimetres. Change labels and positions
here, then run `python tools/opening_figures.py`. The deck build also checks these
figures. Unchanged, committed PDFs can be used without installing Matplotlib.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'authored' / 'opening'
NAMES = ('fission.pdf', 'heat-use.pdf', 'fuel-circuit.pdf')
RED, BLUE, INK = '#e3001a', '#3d4a82', '#262626'


def source_hash():
    return hashlib.sha256(Path(__file__).read_bytes()
                          + (ROOT / 'requirements-figures.txt').read_bytes()).hexdigest()


def ensure_figures(force=False):
    manifest = OUT / 'build.json'
    if not force and manifest.exists():
        record = json.loads(manifest.read_text(encoding='utf-8'))
        if record.get('source_sha256') == source_hash() and all(
            (OUT / name).exists() and hashlib.sha256((OUT / name).read_bytes()).hexdigest()
            == record.get('outputs', {}).get(name) for name in NAMES
        ):
            print('Opening figures: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--generate'], cwd=ROOT, check=True)


def generate():
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, PathPatch
    from matplotlib.path import Path as MplPath

    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{helvet}'
                        r'\renewcommand{\familydefault}{\sfdefault}',
        'font.family': 'sans-serif', 'font.sans-serif': ['Helvetica'],
        'font.size': 9, 'text.color': INK, 'text.usetex': True,
        'savefig.transparent': True,
    })
    OUT.mkdir(parents=True, exist_ok=True)

    def canvas(width, height):
        fig = plt.figure(figsize=(width / 2.54, height / 2.54))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(0, height))
        ax.set_aspect('equal')
        ax.axis('off')
        return fig, ax

    def text(ax, x, y, label, **kwargs):
        ax.text(x, y, label, ha='center', va='center', **kwargs)

    def arrow(ax, start, end, colour=BLUE, width=1.1):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
                                    mutation_scale=9, linewidth=width,
                                    color=colour, shrinkA=0, shrinkB=0))

    def save(fig, name):
        fig.savefig(OUT / name, backend='pgf')
        plt.close(fig)

    # A single fission, followed by the possibility of further fissions.
    fig, ax = canvas(7.2, 3.9)
    ax.add_patch(Circle((1.9, 2.05), .68, edgecolor=RED, facecolor='#fff1f3', lw=1.2))
    text(ax, 1.9, 2.05, 'Uranium\n235')
    ax.add_patch(Circle((.35, 2.05), .055, color=BLUE))
    arrow(ax, (.43, 2.05), (1.19, 2.05))
    text(ax, .65, 1.57, 'Neutron')
    arrow(ax, (2.64, 2.05), (3.12, 2.05), colour=INK)
    for x, y, radius in [(3.58, 2.38, .30), (3.72, 1.58, .24)]:
        ax.add_patch(Circle((x, y), radius, edgecolor=RED, facecolor='#f9cdd2', lw=1))
    text(ax, 3.58, 3.16, 'Smaller\nnuclei')
    for start, end in [((3.95, 2.46), (4.95, 2.75)),
                       ((4.00, 2.03), (5.25, 2.05)),
                       ((4.00, 1.60), (4.85, 1.23))]:
        arrow(ax, start, end)
        ax.add_patch(Circle(end, .055, color=BLUE))
    text(ax, 5.55, 3.16, 'Neutrons', color=BLUE)
    arrow(ax, (4.85, 1.09), (4.85, .77))
    text(ax, 4.85, .37, 'Can cause\nfurther fissions')
    save(fig, 'fission.pdf')

    # Heat generation, removal and use: matching line weights and label sizes.
    fig, ax = canvas(5.8, 3.9)
    for y, label, colour in [(3.30, 'Energy released by fission', INK),
                              (2.00, 'Heat carried out of the core', INK),
                              (.65, 'Electricity\nor industrial heat', BLUE)]:
        text(ax, 2.9, y, label, color=colour, fontsize=9.5)
    arrow(ax, (2.9, 2.90), (2.9, 2.42), RED, 1.6)
    arrow(ax, (2.9, 1.59), (2.9, 1.10), RED, 1.6)
    save(fig, 'heat-use.pdf')

    # Functional circulating-fuel circuit. Heat transfer is a separate grey arrow.
    fig, ax = canvas(12.0, 4.3)
    def pipe(vertices, codes, colour):
        ax.add_patch(PathPatch(MplPath(vertices, codes), fill=False,
                               edgecolor=colour, lw=2.5, capstyle='round'))
    M, L, Q = MplPath.MOVETO, MplPath.LINETO, MplPath.CURVE3
    pipe([(2, 2), (2, 3.1), (2, 3.35), (2.25, 3.35),
          (7.45, 3.35), (7.7, 3.35), (7.7, 3.1), (7.7, 2)],
         [M, L, Q, Q, L, Q, Q, L], RED)
    pipe([(7.7, 2), (7.7, .9), (7.7, .65), (7.45, .65),
          (2.25, .65), (2, .65), (2, .9), (2, 2)],
         [M, L, Q, Q, L, Q, Q, L], BLUE)
    for x, width, title, label, colour in [
        (2, 3.20, 'Core', 'Fission heats the salt', '#fff1f3'),
        (7.7, 3.30, 'Heat exchanger', 'Heat leaves the fuel', '#f3f4f9')
    ]:
        ax.add_patch(Rectangle((x - width/2, 1.48), width, 1.04,
                               edgecolor='#777777', facecolor=colour, lw=.8))
        text(ax, x, 2.19, r'\textbf{' + title + '}', fontsize=10)
        text(ax, x, 1.78, label, fontsize=9)
    arrow(ax, (4.5, 3.35), (5.1, 3.35), RED, 1.3)
    arrow(ax, (6.6, .65), (6.0, .65), BLUE, 1.3)
    ax.add_patch(Circle((4.8, .65), .24, edgecolor=BLUE, facecolor='white', lw=1))
    arrow(ax, (4.94, .65), (4.66, .65), BLUE, 1)
    text(ax, 4.8, .15, 'Pump')
    text(ax, 4.8, 3.86, 'Hot fuel salt', color=RED, fontsize=10)
    text(ax, 7.4, .18, 'Cooled fuel salt', color=BLUE, fontsize=10)
    arrow(ax, (9.43, 2), (9.95, 2), INK, 1.2)
    text(ax, 10.9, 2, 'Heat to a\nseparate\ncircuit', fontsize=9.5)
    save(fig, 'fuel-circuit.pdf')

    record = {'source_sha256': source_hash(), 'matplotlib': mpl.__version__,
              'tex_engine': 'pdflatex', 'font': 'Helvetica via LaTeX helvet',
              'outputs': {name: hashlib.sha256((OUT / name).read_bytes()).hexdigest()
                          for name in NAMES}}
    (OUT / 'build.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print('Opening figures: generated three vector PDFs', flush=True)


if __name__ == '__main__':
    if '--generate' in sys.argv:
        generate()
    else:
        ensure_figures(force='--force' in sys.argv)
