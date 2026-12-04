"""Editable graphical sensitivity-method reveals; vector PDF with shared LaTeX fonts."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
from opening_figures import RED, BLUE, INK, PALETTE
METHOD_PALETTE = {**PALETTE, 'muted':'#999999', 'inactive_fill':'#fafafa', 'inactive_arrow':'#aaaaaa'}
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/methods'
STAGES = {
    'method-1.pdf': 'model',
    'method-2.pdf': 'sensitivity',
    'method-3.pdf': 'forward',
    'method-3-backward.pdf': 'backward',
    'method-3-centred.pdf': 'centred',
    'method-4.pdf': 'direct',
    'method-4-operators.pdf': 'direct_operators',
    'method-4-cost.pdf': 'direct_cost',
    'method-5.pdf': 'adjoint',
}
STEP_DATA = OUT / 'fd-step-velocity.json'
NAMES = (*STAGES, 'fd-step-small.pdf', 'fd-step-full.pdf')

def source_hash():
    inputs = [Path(__file__), ROOT/'tools/opening_figures.py',
              ROOT/'requirements-figures.txt', ROOT/'defensefonts.sty', STEP_DATA]
    return hashlib.sha256(''.join(p.read_text(encoding='utf-8') for p in inputs).encode()).hexdigest()


def ensure_figures(force=False):
    manifest = OUT/'build.json'
    if not force and manifest.exists():
        record = json.loads(manifest.read_text())
        if record.get('source_sha256') == source_hash() and all(
            (OUT/n).exists() and hashlib.sha256((OUT/n).read_bytes()).hexdigest()
            == record.get('outputs', {}).get(n) for n in NAMES):
            print('Method figures: up to date', flush=True)
            return
    python = ROOT/'.venv'/('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--generate'], cwd=ROOT, check=True)


def plot_fd_step(plt):
    from matplotlib.ticker import LogLocator
    sweep = json.loads(STEP_DATA.read_text(encoding='utf-8'))
    plateau = sweep['metadata']['plateau_pcm']
    rows = sorted(sweep['rows'], key=lambda row: row['relative_step'])
    for compact, name in [(True, 'fd-step-small.pdf'), (False, 'fd-step-full.pdf')]:
        points = [r for r in rows if 9.9e-11 <= r['relative_step'] <= .2] if compact else rows
        fig, ax = plt.subplots(figsize=(4.1/2.54, 1.85/2.54) if compact else (9.3/2.54, 5.25/2.54),
                              layout='constrained')
        ax.axvspan(1e-5, 1e-3, color=PALETTE['cool_tint'])
        ax.axhline(plateau if compact else 0, color=METHOD_PALETTE['muted'], lw=.65, ls='--')
        ax.plot([r['relative_step'] for r in points],
                [r['scaled_pcm_fd'] if compact else r['deviation_from_plateau_pcm'] for r in points],
                'o-', color=BLUE, lw=1, ms=2.4 if compact else 3.3)
        ax.set_xscale('log')
        ax.spines[['right','top']].set_visible(False)
        ax.tick_params(labelsize=7 if compact else 8)
        ax.set_xlabel(r'$\left|\delta\alpha_k/\alpha_k\right|$' if compact else r'Relative step $h/u_0$',
                      fontsize=8 if compact else 9, labelpad=1)
        if compact:
            ax.set_yticks([])
            ax.set_xticks([1e-10, 1e-6, 1e-2])
            ax.xaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10), numticks=100))
            ax.tick_params(axis='x', which='minor', length=1.5, width=.45)
            ax.set_ylim(9.29, 11.4)
            for x, label in [(.08, 'Noise'), (.48, 'Plateau'), (.96, 'Truncation')]:
                ax.text(x, 1.08, label, transform=ax.transAxes, ha='center', va='bottom', fontsize=6.5)
        else:
            ax.set_yscale('symlog', linthresh=1e-4)
            ax.set_ylim(-1e5, 1e4)
            ax.set_yticks([-1e4, -1, -1e-4, 0, 1e-4, 1, 1e3])
            ax.set_ylabel(r'$S(h)-S_{\mathrm{plateau}}$ (pcm)', fontsize=9)
            ax.set_xticks([1e-14, 1e-11, 1e-8, 1e-5, 1e-2])
            ax.grid(axis='y', alpha=.23)
        fig.savefig(OUT/name, backend='pgf')
        plt.close(fig)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    from matplotlib.path import Path as PlotPath
    mpl.rcParams.update({
        'pgf.texsystem':'pdflatex', 'pgf.rcfonts':False,
        'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath,amssymb,physics,xcolor}',
        'font.family':'serif','font.serif':['Latin Modern Roman'],
        'font.size':10,'text.color':INK,'text.usetex':True,
        'savefig.transparent':True,
    })
    OUT.mkdir(parents=True,exist_ok=True)
    positions = [1.48, 5.13, 8.91, 12.48]
    widths = [2.58, 3.7, 2.3, 3.22]
    upper_y, lower_y = 4.12, 2.49
    def response_vector(state):
        return rf'$J\pqty{{{state}}}\in\mathbb{{R}}^n$'

    for name, stage in STAGES.items():
        introductory = stage in ('model', 'sensitivity')
        finite_difference = stage in ('forward', 'backward', 'centred')
        direct = stage in ('direct', 'direct_operators', 'direct_cost')
        top = 5.25 if finite_difference else 4.8
        bottom = -.50 if introductory else .75
        height = top - bottom if introductory else 4.05
        fig = plt.figure(figsize=(14.3/2.54, height/2.54))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 14.3), ylim=(bottom, top))
        ax.axis('off')
        def label(x,y,s,**kwargs):
            ax.text(x,y,s,ha='center',va='center',**kwargs)
        def box(i,y,title,formula,active=True,math_size=10):
            x,w=positions[i],widths[i]
            colour=BLUE if active else METHOD_PALETTE['muted']
            ax.add_patch(FancyBboxPatch((x-w/2,y-.53),w,1.06,
                boxstyle='round,pad=0.04,rounding_size=0.08',
                facecolor=PALETTE['cool_tint'] if active else METHOD_PALETTE['inactive_fill'],
                edgecolor=colour,lw=.8))
            label(x,y+.23,title,color=colour,fontsize=9)
            label(x,y-.22,formula,color=colour,fontsize=math_size)
        def arrow(i,j,y,colour=BLUE):
            sign=1 if j>i else -1
            start=(positions[i]+sign*(widths[i]/2+.12),y)
            end=(positions[j]-sign*(widths[j]/2+.12),y)
            ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',
                mutation_scale=8,color=colour,lw=1,shrinkA=0,shrinkB=0))
        def perturbed_row(y, sign):
            inputs = rf'\alpha{sign}\delta\alpha_k'
            state = rf'u_{{{inputs}}}'
            forms = [
                f'${inputs}$', rf'$F\pqty{{{inputs},{state}}}=0$',
                f'${state}$', response_vector(state),
            ]
            titles = ['Perturbed inputs', 'Solve at perturbed inputs', 'Perturbed state', 'Perturbed responses']
            for i, (title, formula) in enumerate(zip(titles, forms)):
                box(i, y, title, formula, math_size=9)
            for i in range(3):
                arrow(i, i+1, y)

        def vertical_arrow(i, style, symbol=None, *, left_label=False):
            x = positions[i]
            ax.add_patch(FancyArrowPatch((x,upper_y-.62),(x,lower_y+.62),
                arrowstyle=style,mutation_scale=6,color=RED,lw=.95,shrinkA=0,shrinkB=0))
            if symbol:
                ax.text(x+(-.22 if left_label else .27), (upper_y+lower_y)/2,
                        symbol, ha='right' if left_label else 'left',
                        va='center', fontsize=9, color=RED)

        if stage == 'centred':
            perturbed_row(upper_y, '-')
        else:
            titles = [r'Inputs ($m$)', 'Coupled model', 'State', r'Responses ($n$)']
            forms = [r'$\alpha\in\mathbb{R}^m$', r'$F\pqty{\alpha,u_\alpha}=0$',
                     r'$u_\alpha$', response_vector(r'u_\alpha')]
            is_forward = stage in ('model', 'sensitivity')
            for i in range(4):
                box(i, upper_y, titles[i], forms[i],
                    is_forward or (direct and i in (1, 2, 3))
                    or (stage == 'adjoint' and i == 3))
            for i in range(3):
                arrow(i, i+1, upper_y, BLUE if is_forward else METHOD_PALETTE['inactive_arrow'])

        if stage == 'model':
            for x,s in zip(positions,['Nuclear data,\nmaterial properties,\ngeometry,\noperating settings',
                'Governing equations\nand operating constraints',
                'Flux, temperature,\nvelocity, precursors,\n'+r'$k_{\mathrm{eff}}$',
                'Reactivity,\ntemperatures,\npower peaking']):
                ax.plot([x, x], [2.4, 3.53], color=METHOD_PALETTE['inactive_arrow'], lw=.8)
                ax.text(x, 2.18, s, ha='center', va='top', fontsize=9.5)
        elif stage == 'sensitivity':
            left, right = positions[0], positions[-1]
            path=PlotPath([(left,3.55),(left,1.7),(right,1.7),(right,3.55)],
                          [PlotPath.MOVETO,PlotPath.LINETO,PlotPath.LINETO,PlotPath.LINETO])
            ax.add_patch(FancyArrowPatch(path=path,arrowstyle='-|>',
                mutation_scale=10,color=RED,lw=1.2,joinstyle='round'))
            label(7.15, 2.45, 'Change an input: how does the response change?', fontsize=12, color=RED)
            label(7.15, 1.05, r'$\mathcal{J}(\alpha)=J(u_\alpha)$', fontsize=11)
            label(7.15, .11, r'$\displaystyle\frac{\mathrm{d}\mathcal{J}_i}{\mathrm{d}\alpha_k}=?$', fontsize=13)
        elif finite_difference:
            label(7.15, 4.97, rf'\textbf{{{stage.capitalize()} difference}}',
                  color=BLUE, fontsize=9)
            perturbed_row(lower_y, '-' if stage == 'backward' else '+')
            if stage == 'forward':
                vertical_arrow(0, '-|>', r'$+\delta\alpha_k$')
            elif stage == 'backward':
                vertical_arrow(0, '-|>', r'$-\delta\alpha_k$')
            else:
                vertical_arrow(0, '<->', r'$2\,\delta\alpha_k$')
            vertical_arrow(3, '<->', r'$\Delta J$')
            high = r'\mathcal{J}_i\pqty{\alpha}' if stage == 'backward' else r'\mathcal{J}_i\pqty{\alpha+\delta\alpha_k}'
            low = r'\mathcal{J}_i\pqty{\alpha}' if stage == 'forward' else r'\mathcal{J}_i\pqty{\alpha-\delta\alpha_k}'
            denominator = r'2\,\abs{\delta\alpha_k}' if stage == 'centred' else r'\abs{\delta\alpha_k}'
            label(2.0, 1.27, r'$\forall i=1,\ldots,n$', fontsize=9)
            label(7.15,1.27,r'$\displaystyle\frac{\mathrm{d}\mathcal{J}_i}{\mathrm{d}\alpha_k}'
                rf'\simeq\frac{{{high}-{low}}}{{{denominator}}}$',fontsize=10)
        elif direct:
            vertical_arrow(1, '-|>', r'Differentiate with respect to $\alpha_k$', left_label=True)
            for i in (2, 3):
                vertical_arrow(i, '-|>')
            state_derivative = r'u^{\prime}_{\alpha_k}' if stage == 'direct' else r'u^{\prime}_k'
            if stage == 'direct_cost':
                state_derivative = rf'\textcolor[HTML]{{{RED[1:]}}}{{{state_derivative}}}'
            lower = [
                ('Linearised model', r'$L\,u^{\prime}_k=-b_k$'
                 if stage != 'direct'
                 else r'$F^{\prime}_u\,u^{\prime}_{\alpha_k}=-F^{\prime}_{\alpha_k}$'),
                ('State derivative', f'${state_derivative}$'),
                ('Response sensitivities', r'$\mathrm{d}\mathcal{J}/\mathrm{d}\alpha_k\in\mathbb{R}^n$'),
            ]
            if stage in ('direct_operators', 'direct_cost'):
                ax.add_patch(FancyBboxPatch((.12, 1.80), 2.72, .92,
                    boxstyle='square,pad=0.02', facecolor='white',
                    edgecolor=METHOD_PALETTE['inactive_arrow'], lw=.6,
                    linestyle='--'))
                ax.plot([2.86, 3.20], [2.60, lower_y],
                        color=METHOD_PALETTE['inactive_arrow'], lw=.6,
                        linestyle='--')
                for y, formula in [
                    (2.58, r'$L=F^\prime_u$'),
                    (2.29, r'$b_k=F^\prime_{\alpha_k}$'),
                    (2.00, r'$u^\prime_k=u^\prime_{\alpha_k}$'),
                ]:
                    label(1.48, y, formula, fontsize=8,
                          color=METHOD_PALETTE['muted'])
            for i, (title, formula) in enumerate(lower, 1):
                box(i, lower_y, title, formula)
            for i in (1, 2):
                arrow(i, i+1, lower_y)
            label(7.15, 1.27, r'$\displaystyle\frac{\mathrm{d}\mathcal{J}_i}{\mathrm{d}\alpha_k}'
                  rf'=\left\langle {state_derivative},J_i^\prime\right\rangle$', fontsize=10)
            label(11.4, 1.27, r'$\forall i=1,\ldots,n$', fontsize=9)
        else:
            lower=[r'$\mathrm{d}\mathcal{J}_i/\mathrm{d}\alpha_k$',r'$L^*v_i=J_i^{\prime}$',r'$J_i^{\prime}$',r'$J_i$']
            for i in range(4): box(i,2.32,['All inputs','Adjoint solve','Response data','One response'][i],lower[i])
            for i in (3,2,1): arrow(i,i-1,2.32,RED)
            label(7.15,1.25,r'$\displaystyle\frac{\mathrm{d}\mathcal{J}_i}{\mathrm{d}\alpha_k}'
                r'=\left\langle u^{\prime}_k,J_i^{\prime}\right\rangle'
                r'=-\left\langle b_k,v_i\right\rangle,\quad\forall k=1,\ldots,m$',fontsize=10)
        fig.savefig(OUT/name,backend='pgf'); plt.close(fig)
    plot_fd_step(plt)
    (OUT/'build.json').write_text(json.dumps({
        'source_sha256':source_hash(),'matplotlib':mpl.__version__,'tex_engine':'pdflatex',
        'outputs':{n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in NAMES}},indent=2)+'\n')


if __name__=='__main__':
    generate() if '--generate' in sys.argv else ensure_figures(force='--force' in sys.argv)
