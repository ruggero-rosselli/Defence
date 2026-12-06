"""Conceptual many-input nuclear-data UQ and an analytic heat-removal backup.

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
from physics_palette import PHYSICS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/sensitivity'
HEAT_NAMES = ('uncertainty-input.pdf', 'uncertainty-propagation.pdf')
NUCLEAR_NAMES = ('nuclear-data-input.pdf', 'nuclear-data-propagation.pdf')
NAMES = HEAT_NAMES + NUCLEAR_NAMES
POWER, RESERVOIR, G0, SIGMA_G = 1000., 800., 10., .5
T0 = RESERVOIR + POWER / G0
SLOPE = -POWER / G0**2
SIGMA_T = abs(SLOPE) * SIGMA_G


def source_hash():
    inputs = [Path(__file__), ROOT/'tools/opening_figures.py',ROOT/'tools/physics_palette.py',ROOT/'defensestyle.sty',
              ROOT/'requirements-figures.txt', ROOT/'defensefonts.sty']
    return hashlib.sha256(''.join(p.read_text(encoding='utf-8') for p in inputs).encode()
                          + (ROOT/'assets/authored/opening/coupled-physics.pdf').read_bytes()).hexdigest()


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


def inset_coupled_physics(fig):
    """Reflow the opening diagram for the narrow UQ column; retain its topology."""
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
    ax=fig.add_axes([.315,.17,.39,.69],xlim=(0,7.2),ylim=(0,5))
    ax.set_zorder(2)
    ax.axis('off')
    for x,y,label,key in [(1.4,4.35,'Neutronics','neutronics'),
                          (5.8,4.35,'Fission products','dnp'),
                          (1.4,.70,'Energy balance','energy'),
                          (5.8,.70,'Fluid mechanics','flow')]:
        panel=FancyBboxPatch((x-1.18,y-.27),2.36,.54,
                            boxstyle='round,pad=.02,rounding_size=.05',
                            facecolor=PHYSICS[key],edgecolor=BLUE,lw=.6)
        ax.add_patch(panel)
        if key=='dnp':
            lower=Rectangle((x-1.20,y-.29),2.40,.29,facecolor=PHYSICS['decay_heat'],edgecolor='none')
            lower.set_clip_path(panel);ax.add_patch(lower)
            from copy import copy
            edge=copy(panel);edge.set_facecolor('none');ax.add_patch(edge)
        ax.text(x,y,label,ha='center',va='center',fontsize=7)
    def coupling(start,end,label,position,rotation=0):
        ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=6,
                                    color=INK,lw=.65))
        ax.text(*position,label,ha='center',va='center',fontsize=7.1,rotation=rotation,
                bbox=dict(facecolor='white',edgecolor='none',pad=.7))
    coupling((2.64,4.49),(4.56,4.49),'Fission',(3.60,4.73))
    coupling((4.56,4.20),(2.64,4.20),'Delayed neutrons',(3.60,3.77))
    coupling((.86,4.04),(.86,1.01),'Prompt heat',(.40,2.52),90)
    coupling((1.94,1.01),(1.94,4.04),'Thermal feedback',(2.40,2.52),90)
    coupling((5.15,4.04),(2.64,1.01),'Decay heat',(3.85,2.53))
    coupling((2.64,.85),(4.56,.85),'Buoyancy',(3.60,1.10))
    coupling((4.56,.55),(2.64,.55),'Heat advection',(3.60,.28))
    coupling((5.80,1.01),(5.80,4.04),'Transport',(6.28,2.52),90)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import numpy as np
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Rectangle
    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{graphicx}',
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
    for step, name in enumerate(HEAT_NAMES):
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
    # Qualitative data and output shapes: no isotope, energy scale, cross-section
    # magnitude, covariance evaluation or numerical reactor result is implied.
    for step, name in enumerate(NUCLEAR_NAMES):
        fig = plt.figure(figsize=(14.3/2.54, 5.9/2.54))
        fig.text(.14,.96,'Many uncertain inputs',ha='center',va='top',fontsize=11)
        fig.text(.51,.96,'Coupled physics',ha='center',va='top',fontsize=11)
        fig.text(.86,.96,'One response',ha='center',va='top',fontsize=11)
        data = fig.add_axes([.015,.12,.27,.73])
        data.set(xlim=(0,8),ylim=(0,10)); data.axis('off')
        # One marginal-distribution glyph per effective coefficient. Shapes and
        # widths are schematic; covariance (including correlations) is separate.
        def marginal(x, y, width, height):
            z = np.linspace(-3,3,41)
            xx = x + width*(z+3)/6
            yy = y + height*np.exp(-.5*z*z)
            data.fill_between(xx,y,yy,color=BLUE,alpha=.14,linewidth=0)
            data.plot(xx,yy,color=BLUE,lw=.55)
            data.plot([x,x+width],[y,y],color=BLUE,lw=.3)

        for row,label in enumerate([r'$D^g$',r'$\Sigma_t^g$',r'$\Sigma_f^g$']):
            y=9-row*1.7
            data.text(1.15,y+.35,label,ha='right',va='center',fontsize=9)
            for group in range(6):
                marginal(1.65+group*.95,y,.76,.7)
        data.text(1.6,2.55,r'$\Sigma_{s,0}^{g\prime\to g}$',ha='right',va='center',fontsize=9)
        for source in range(6):
            for target in range(6):
                marginal(2.25+source*.73,.6+target*.67,.64,.53)
        fig.text(.15,.055,r'$G=6$ energy groups',ha='center',fontsize=8)
        # A taller rendition retains the opening diagram's topology and shared palette.
        fig.add_artist(Rectangle((.31,.16),.40,.71,transform=fig.transFigure,
                                 facecolor='white',edgecolor='.78',lw=.6,zorder=1))
        inset_coupled_physics(fig)
        right=fig.add_axes([.76,.23,.21,.55])
        right.set(xlim=(-3.2,3.2),ylim=(0,.44),xticks=[0],xticklabels=[r'$\varrho_0$'],yticks=[])
        right.tick_params(length=2,pad=2,labelsize=8)
        right.set_xlabel(r'Reactivity $\varrho$',fontsize=9,labelpad=2)
        if step:
            x=np.linspace(-3.2,3.2,301); density=gaussian(x,0,1)
            right.plot(x,density,color=RED,lw=1.2)
            right.fill_between(x,density,where=abs(x)<=1,color=RED,alpha=.18)
            right.plot([0,1],[.10,.10],color=INK,lw=.8)
            for end in (0,1):
                right.plot([end,end],[.085,.115],color=INK,lw=.8)
            right.text(.5,.15,r'$\sigma_\varrho$',ha='center',fontsize=9)
        else:
            right.text(.5,.48,'How uncertain\nis reactivity?',ha='center',va='center',transform=right.transAxes,fontsize=10)
        for start,end in [(.272,.30),(.72,.745)]:
            fig.add_artist(FancyArrowPatch((start,.52),(end,.52),transform=fig.transFigure,
                           arrowstyle='-|>',mutation_scale=10,lw=1,color=INK))
        fig.savefig(OUT/name,backend='pgf'); plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({
        'source_sha256':source_hash(), 'matplotlib':mpl.__version__, 'tex_engine':'pdflatex',
        'nuclear_data_illustration':'Six-group coefficient vectors and scattering matrix; schematic marginal distributions and output density; no numerical UQ result',
        'assumptions':{'power_MW':POWER,'reservoir_K':RESERVOIR,'conductance_MW_per_K':G0,
                       'conductance_sigma_MW_per_K':SIGMA_G,'temperature_K':T0,
                       'linearised_temperature_sigma_K':SIGMA_T},
        'outputs':{n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in NAMES}},indent=2)+'\n')
    print('Sensitivity figures: generated four vector PDFs',flush=True)


if __name__ == '__main__':
    generate() if '--generate' in sys.argv else ensure_figures(force='--force' in sys.argv)
