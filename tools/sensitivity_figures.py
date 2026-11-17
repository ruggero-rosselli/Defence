"""Illustrative first-order uncertainty propagation; no reactor simulation data.

Fixed P=1000 MW and reservoir T=800 K; G0=10 MW/K, sigma_G=0.5 MW/K.
The output density is explicitly the linearised Gaussian, not the exact pushforward.
Uses the opening figures' font policy, palette, vector export and cache pattern.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
from opening_figures import RED, BLUE, INK, PALETTE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/sensitivity'
NAMES = ('uncertainty-input.pdf', 'uncertainty-propagation.pdf')
POWER, RESERVOIR, G0, SIGMA_G = 1000., 800., 10., .5
T0 = RESERVOIR + POWER / G0
SLOPE = -POWER / G0**2
SIGMA_T = abs(SLOPE) * SIGMA_G


def source_hash():
    inputs = [Path(__file__), ROOT/'tools/opening_figures.py',
              ROOT/'requirements-figures.txt', ROOT/'defensefonts.sty']
    return hashlib.sha256(''.join(p.read_text(encoding='utf-8') for p in inputs).encode()).hexdigest()


def ensure_figures(force=False):
    manifest = OUT/'build.json'
    if not force and manifest.exists():
        record = json.loads(manifest.read_text())
        if record.get('source_sha256') == source_hash() and all(
            (OUT/n).exists() and hashlib.sha256((OUT/n).read_bytes()).hexdigest()
            == record.get('outputs', {}).get(n) for n in NAMES):
            print('Sensitivity figures: up to date', flush=True)
            return
    python = ROOT/'.venv'/('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--generate'], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import numpy as np
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch
    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}',
        'font.family': 'serif', 'font.serif': ['Latin Modern Roman'],
        'font.size': 9, 'text.color': INK, 'axes.labelcolor': INK,
        'xtick.color': INK, 'ytick.color': INK, 'text.usetex': True,
        'axes.spines.top': False, 'axes.spines.right': False,
        'savefig.transparent': True,
    })
    OUT.mkdir(parents=True, exist_ok=True)
    g = np.linspace(8.3, 11.7, 501)
    t = np.linspace(883, 917, 501)
    gaussian = lambda x, mean, sigma: np.exp(-.5*((x-mean)/sigma)**2)/(sigma*np.sqrt(2*np.pi))
    assert T0 == 900 and SLOPE == -10 and SIGMA_T == 5
    for step, name in enumerate(NAMES):
        fig = plt.figure(figsize=(14.3/2.54, 3.4/2.54))
        axes = [fig.add_axes(bounds) for bounds in
                [(0.035,.26,.225,.51), (.39,.26,.225,.51), (.74,.26,.225,.51)]]
        for ax in axes:
            ax.tick_params(labelsize=8, length=2, pad=2)
        left, middle, right = axes
        left.plot(g, gaussian(g, G0, SIGMA_G), color=BLUE, lw=1.3)
        mask = abs(g-G0) <= SIGMA_G
        left.fill_between(g[mask], gaussian(g[mask],G0,SIGMA_G), color=BLUE, alpha=.18)
        left.set(xlim=(8.3,11.7), ylim=(0,.87), yticks=[], xticks=[9,10,11], xlabel=r'$G$ (MW/K)')
        left.set_title('Uncertain heat removal', fontsize=10, pad=10)
        left.text(.5,1.04,r'$\sigma_G=0.5$ MW/K (5\%)',ha='center',transform=left.transAxes,fontsize=8)
        middle.plot(g, RESERVOIR+POWER/g, color=BLUE, lw=1.3)
        middle.plot(g, T0+SLOPE*(g-G0), color=RED, ls='--', lw=1.1)
        middle.plot(G0,T0,'o',ms=3,color=INK)
        middle.set(xlim=(8.3,11.7),ylim=(883,922),xticks=[9,10,11],yticks=[890,900,910],xlabel=r'$G$ (MW/K)')
        middle.set_title('Temperature response', fontsize=10,pad=10)
        middle.text(.5,1.04,r'$T=T_{\mathrm{HX}}+P/G$',ha='center',transform=middle.transAxes,fontsize=8)
        middle.text(.98,.88,'Exact',color=BLUE,ha='right',transform=middle.transAxes,fontsize=8)
        middle.text(.98,.72,'Local slope',color=RED,ha='right',transform=middle.transAxes,fontsize=8)
        middle.text(-.12,1.02,r'$T$ (K)',transform=middle.transAxes,fontsize=8)
        right.set(xlim=(883,917),ylim=(0,.087),yticks=[],xticks=[890,900,910],xlabel=r'$T$ (K)')
        right.set_title('Temperature uncertainty',fontsize=10,pad=10)
        if step:
            right.plot(t,gaussian(t,T0,SIGMA_T),color=RED,lw=1.3)
            mask=abs(t-T0)<=SIGMA_T
            right.fill_between(t[mask],gaussian(t[mask],T0,SIGMA_T),color=RED,alpha=.18)
            right.text(.5,1.04,r'$\sigma_T\simeq5$ K (linearised)',ha='center',transform=right.transAxes,fontsize=8)
        else:
            right.text(.5,.43,'How wide\nis the spread?',ha='center',va='center',transform=right.transAxes,color=INK)
        for start,end in [(.28,.345),(.635,.70)]:
            fig.add_artist(FancyArrowPatch((start,.50),(end,.50),transform=fig.transFigure,
                           arrowstyle='-|>',mutation_scale=10,lw=1,color=INK))
        fig.savefig(OUT/name,backend='pgf')
        plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({
        'source_sha256':source_hash(), 'matplotlib':mpl.__version__, 'tex_engine':'pdflatex',
        'assumptions':{'power_MW':POWER,'reservoir_K':RESERVOIR,'conductance_MW_per_K':G0,
                       'conductance_sigma_MW_per_K':SIGMA_G,'temperature_K':T0,
                       'linearised_temperature_sigma_K':SIGMA_T},
        'outputs':{n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in NAMES}},indent=2)+'\n')
    print('Sensitivity figures: generated two vector PDFs',flush=True)


if __name__ == '__main__':
    generate() if '--generate' in sys.argv else ensure_figures(force='--force' in sys.argv)
