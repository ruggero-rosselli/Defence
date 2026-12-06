"""Compact, thesis-based map of the loop adjoint, with a neutronics focus."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

from opening_figures import BLUE, RED, INK, PALETTE
from physics_palette import PHYSICS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/loop-adjoint'
NAMES = ('system.pdf', 'neutronics.pdf')


def source_hash():
    paths = [Path(__file__), ROOT/'tools/opening_figures.py',
             ROOT/'defensefonts.sty', ROOT/'tools/physics_palette.py', ROOT/'requirements-figures.txt']
    return hashlib.sha256((''.join(p.read_text(encoding='utf-8-sig') for p in paths)
                           + json.dumps(PHYSICS, sort_keys=True)).encode()).hexdigest()


def ensure_figures():
    manifest = OUT/'build.json'
    if manifest.exists():
        record = json.loads(manifest.read_text())
        if record.get('source_sha256') == source_hash() and all(
                (OUT/n).exists() and hashlib.sha256((OUT/n).read_bytes()).hexdigest()
                == record.get('outputs', {}).get(n) for n in NAMES):
            print('Loop adjoint map: up to date', flush=True)
            return
    python = ROOT/'.venv'/('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python), str(Path(__file__)), '--generate'], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
    from copy import copy
    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False, 'text.usetex': True,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath,amssymb}',
        'font.family': 'serif', 'font.size': 10, 'text.color': INK,
        'savefig.transparent': True,
    })
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [
        ('Neutrons + DNPs', r'$\varphi^*=(\phi^*,c^*)$', BLUE, 'neutronics',
         r'$\left(A^*-\frac{F^*}{k_{\mathrm{eff}}}\right)\varphi^*=s_\varphi^*$',
         r'$T^*,\ d^*,\ P^*$'),
        ('Decay heat', r'$d^*$', INK, 'decay_heat', r'$B_h^*d^*=s_d^*$', r'$T^*$'),
        ('Temperature', r'$T^*$', RED, 'energy', r'$\Theta^*T^*=s_T^*$',
         r'$\varphi^*,\ d^*,\ T^*,\ P^*$'),
    ]
    for focused, name in zip((False, True), NAMES):
        fig = plt.figure(figsize=(14/2.54, 4.65/2.54))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 14), ylim=(0, 4.65))
        ax.axis('off')
        for x, title in ((1.65, 'Adjoint fields'), (6.85, 'Linear balances'), (12.1, 'Coupling sources')):
            ax.text(x, 4.43, title, ha='center', va='center', fontsize=9, color=PALETTE['outline'])
        for i, (title, variable, colour, physics, equation, sources) in enumerate(rows):
            y = 3.65 - i*1.39
            muted = focused and i != 0
            colour = '#bdbdbd' if muted else colour
            fill = '#fafafa' if muted else PHYSICS[physics]
            text_colour = colour if muted else INK
            ax.text(1.65, y+.18, title, ha='center', va='center', color=text_colour, fontsize=9)
            ax.text(1.65, y-.21, variable, ha='center', va='center', color=text_colour, fontsize=11)
            panel = FancyBboxPatch((3.75, y-.46), 6.2, .92,
                boxstyle='round,pad=.03,rounding_size=.07', fc=fill, ec=colour, lw=.9)
            ax.add_patch(panel)
            if i == 0:
                # Stack the identities: fluxes above, DNPs below.
                lower = Rectangle((3.72, y-.49), 6.26, .49,
                                  facecolor=PHYSICS['dnp'], edgecolor='none')
                lower.set_clip_path(panel)
                ax.add_patch(lower)
                border = copy(panel)
                border.set_facecolor('none')
                ax.add_patch(border)
            ax.text(6.85, y, equation, ha='center', va='center', color=text_colour, fontsize=11)
            ax.add_patch(FancyArrowPatch((10.62, y), (10.02, y), arrowstyle='-|>',
                color=colour, lw=1, mutation_scale=9))
            ax.text(12.1, y, sources, ha='center', va='center', color=text_colour, fontsize=10)
        fig.savefig(OUT/name, backend='pgf')
        plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({
        'source_sha256': source_hash(),
        'outputs': {n: hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in NAMES}
    }, indent=2)+'\n')


if __name__ == '__main__':
    generate() if '--generate' in sys.argv else ensure_figures()
