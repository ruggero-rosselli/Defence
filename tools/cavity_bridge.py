"""Editable, cumulative bridge from the cavity response to its adjoint solver."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from opening_figures import ROOT, BLUE, INK
from physics_palette import PHYSICS

OUT = ROOT / 'assets/authored/cavity-bridge'
NAMES = ('flow-adjoint', 'flow-adjoint-split')


def source_hash():
    paths = (Path(__file__), ROOT / 'tools/opening_figures.py', ROOT / 'defensefonts.sty',
             ROOT / 'requirements-figures.txt')
    return hashlib.sha256((''.join(p.read_text(encoding='utf-8') for p in paths)
                           + json.dumps(PHYSICS, sort_keys=True)).encode()).hexdigest()


def ensure_figures():
    manifest = OUT / 'build.json'
    if manifest.exists():
        record = json.loads(manifest.read_text(encoding='utf-8'))
        if record['source_sha256'] == source_hash() and all(
            (OUT / f'{n}.pdf').exists() and
            hashlib.sha256((OUT / f'{n}.pdf').read_bytes()).hexdigest() == record['outputs'].get(n)
            for n in NAMES):
            print('Cavity bridge: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable, __file__], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    mpl.rcParams.update({'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}',
        'font.family': 'serif', 'font.serif': ['Latin Modern Roman'], 'font.size': 10,
        'text.color': INK, 'text.usetex': True, 'savefig.transparent': True})
    OUT.mkdir(parents=True, exist_ok=True)
    for stage, name in enumerate(NAMES):
        fig = plt.figure(figsize=(15 / 2.54, 6.25 / 2.54))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 15), ylim=(0, 6.25))
        ax.axis('off')

        def text(x, y, label, **kw):
            ax.text(x, y, label, ha='center', va='center', **kw)

        def box(x, y, w, h, label, fill):
            ax.add_patch(FancyBboxPatch((x, y), w, h,
                boxstyle='round,pad=0.04,rounding_size=0.06',
                facecolor=fill, edgecolor=BLUE, linewidth=.9))
            text(x + w / 2, y + h / 2, label)

        def arrow(start, end):
            ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
                mutation_scale=10, linewidth=1.2, color=BLUE))

        text(7.5, 5.94, 'A parameter can affect reactivity through the flow', fontweight='bold')
        chain = ((.12, 2.2, 'Parameter\n' + r'$\alpha$', '#f5f5f5'),
                 (3.0, 2.4, 'Flow\n' + r'$u,\,p$', PHYSICS['flow']),
                 (6.1, 4.0, 'Heat and precursor\ntransport', PHYSICS['energy']),
                 (10.8, 3.95, 'Neutron balance\n' + r'$\varrho=1-1/k_{\mathrm{eff}}$', PHYSICS['neutronics']))
        for i, (x, w, label, fill) in enumerate(chain):
            box(x, 4.63, w, .94, label, fill)
            if i < len(chain) - 1:
                arrow((x + w + .08, 5.10), (chain[i + 1][0] - .08, 5.10))
        text(7.5, 3.96, 'Differentiate all the coupled balances', fontweight='bold')
        for x, label, fill in (
            (.12, 'Momentum + continuity\n' + r'$u^*,\;p^*$', PHYSICS['flow']),
            (5.17, 'Energy\n' + r'$T^*$', PHYSICS['energy']),
            (10.22, 'Neutrons + DNPs\n' + r'$\phi^*,\;c^*$', PHYSICS['neutronics'])):
            box(x, 2.76, 4.53, .96, label, fill)
        if stage:
            ax.plot([.12, 14.75], [2.35, 2.35], color='#dddddd', linewidth=.6)
            text(7.5, 1.99, 'Recall the singular neutronics block: separate its two solves', fontweight='bold')
            box(.12, .68, 4.53, .94,
                'Fluxes + DNPs together\nSingular at ' + r'$k_{\mathrm{eff}}$', PHYSICS['neutronics'])
            arrow((4.83, 1.15), (6.0, 1.15))
            box(6.14, .68, 3.55, .94, 'Flux solve\nPrompt operator', PHYSICS['neutronics'])
            box(11.04, .68, 3.55, .94, 'DNP solve\nPrecursor transport', PHYSICS['neutronics'])
            arrow((9.82, 1.32), (10.92, 1.32))
            arrow((10.92, .97), (9.82, .97))
            text(10.36, .34, 'No auxiliary shift; smaller systems', color=BLUE, fontsize=9)
        fig.savefig(OUT / f'{name}.pdf')
        plt.close(fig)
    (OUT / 'build.json').write_text(json.dumps({'source_sha256': source_hash(),
        'outputs': {n: hashlib.sha256((OUT / f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES}},
        indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    generate()
