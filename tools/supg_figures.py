"""BB-prime benchmark profiles and FreeFEM discretisation zooms for the defence."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

from opening_figures import BLUE, RED

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'assets/authored/supg'
COLOURS = {'p1_supg': BLUE, 'p2_unstabilised': RED, 'reference': '#969ca3'}


def source_hash():
    paths = [Path(__file__), OUT/'profiles.json', ROOT/'defensefonts.sty',
             ROOT/'requirements-figures.txt', ROOT/'tools/opening_figures.py']
    return hashlib.sha256(''.join(p.read_text(encoding='utf-8-sig') for p in paths).encode()).hexdigest()


def ensure_figure():
    manifest = OUT/'build.json'
    if manifest.exists() and (OUT/'comparison.pdf').exists():
        record = json.loads(manifest.read_text())
        if (record['source_sha256'] == source_hash() and record['output_sha256']
                == hashlib.sha256((OUT/'comparison.pdf').read_bytes()).hexdigest()):
            print('SUPG comparison: up to date', flush=True)
            return
    python = ROOT/'.venv'/('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python), str(Path(__file__)), '--generate'], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix()+os.pathsep+os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from mpl_toolkits.axes_grid1.inset_locator import mark_inset
    import numpy as np
    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False, 'text.usetex': True,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath}',
        'font.family': 'serif', 'font.size': 9, 'savefig.transparent': True,
    })
    data = json.loads((OUT/'profiles.json').read_text())
    fig, axes = plt.subplots(1, 2, figsize=(15.2/2.54, 6/2.54))
    fig.subplots_adjust(left=.075, right=.985, bottom=.30, top=.91, wspace=.28)
    titles = ('Temperature: Step 0.3', 'DNP activity: Step 1.1')
    labels = (r'$T\ (\mathrm{K})$', r'$\textstyle\sum_i\lambda_i c_i\ (10^{17}\,\mathrm{Bq\,m^{-3}})$')
    zooms = (((1304, 1309), (.8, 1.1), [1304, 1306, 1308]),
             ((2.24, 2.285), (.85, 1.25), [2.24, 2.26, 2.28]))
    for ax, panel, title, xlabel, zoom in zip(axes, data['panels'], titles, labels, zooms):
        inset = ax.inset_axes([.16, .27, .60, .64])
        for curve in sorted(panel['curves'], key=lambda c: {'reference':0,'p2_unstabilised':1,'p1_supg':2}[c['role']]):
            x = np.asarray(curve['values'])/panel['scale']
            y = np.asarray(curve['positions'])
            if x.shape != y.shape or not np.isfinite(x).all() or not np.isfinite(y).all():
                raise ValueError(f'Invalid curve {curve["label"]}')
            role = curve['role']
            kwargs = {'color': COLOURS[role], 'lw': .7 if role == 'reference' else (1.2 if role == 'p1_supg' else .9),
                      'alpha': .7 if role == 'reference' else 1}
            ax.plot(x, y, **kwargs)
            if role != 'reference':
                inset.plot(x, y, **kwargs)
        ax.set(title=title, xlabel=xlabel, ylabel=r'$x_2\ (\mathrm{m})$',
               ylim=(0, 2), yticks=[0, .5, 1, 1.5, 2])
        ax.tick_params(labelsize=8)
        ax.margins(x=.04)
        ax.grid(alpha=.18, lw=.5)
        inset.set(xlim=zoom[0], ylim=zoom[1], xticks=zoom[2], yticks=([.8,.9,1,1.1] if panel['step']=='03' else [.9,1.05,1.2]))
        inset.tick_params(labelsize=7, length=2, pad=2)
        inset.grid(alpha=.15, lw=.4)
        mark_inset(ax, inset, loc1=1, loc2=4, fc='none', ec='0.6', lw=.55)
    handles = [Line2D([], [], color=COLOURS[role], lw=1.3, label=label) for role, label in (
        ('p1_supg', r'FreeFEM P$_1$ + SUPG'),
        ('p2_unstabilised', r'FreeFEM P$_2$, unstabilised'),
        ('reference', 'Nine benchmark codes'))]
    fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(.5, .015),
               ncol=3, frameon=False, fontsize=7.8, handlelength=2)
    fig.savefig(OUT/'comparison.pdf', backend='pgf')
    plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({
        'source_sha256': source_hash(),
        'output_sha256': hashlib.sha256((OUT/'comparison.pdf').read_bytes()).hexdigest()
    }, indent=2)+'\n')


if __name__ == '__main__':
    generate() if '--generate' in sys.argv else ensure_figure()
