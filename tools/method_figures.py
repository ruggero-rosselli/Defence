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
NAMES = tuple(f'method-{i}.pdf' for i in range(1,6))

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
            print('Method figures: up to date', flush=True)
            return
    python = ROOT/'.venv'/('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--generate'], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    mpl.rcParams.update({
        'pgf.texsystem':'pdflatex', 'pgf.rcfonts':False,
        'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath,amssymb}',
        'font.family':'serif','font.serif':['Latin Modern Roman'],
        'font.size':10,'text.color':INK,'text.usetex':True,
        'savefig.transparent':True,
    })
    OUT.mkdir(parents=True,exist_ok=True)
    positions=[1.6,5.4,9.,12.7]
    widths=[2.6,3.2,2.2,2.6]
    for step,name in enumerate(NAMES,1):
        fig=plt.figure(figsize=(14.3/2.54,5./2.54))
        ax=fig.add_axes([0,0,1,1],xlim=(0,14.3),ylim=(0,5)); ax.axis('off')
        def label(x,y,s,**kwargs):
            ax.text(x,y,s,ha='center',va='center',**kwargs)
        def box(i,y,title,formula,active=True):
            x,w=positions[i],widths[i]
            colour=BLUE if active else METHOD_PALETTE['muted']
            ax.add_patch(FancyBboxPatch((x-w/2,y-.53),w,1.06,
                boxstyle='round,pad=0.04,rounding_size=0.08',
                facecolor=PALETTE['cool_tint'] if active else METHOD_PALETTE['inactive_fill'],
                edgecolor=colour,lw=.8))
            label(x,y+.23,title,color=colour,fontsize=9)
            label(x,y-.22,formula,color=colour,fontsize=10)
        def arrow(i,j,y,colour=BLUE):
            sign=1 if j>i else -1
            start=(positions[i]+sign*(widths[i]/2+.10),y)
            end=(positions[j]-sign*(widths[j]/2+.10),y)
            ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',
                mutation_scale=9,color=colour,lw=1))
        titles=['Inputs','Coupled model','State','Responses']
        forms=[r'$\alpha\in\mathbb{R}^m$',r'$R(\alpha,y)=0$',r'$y(\alpha)$',r'$J_i(\alpha,y)$']
        for i in range(4): box(i,4.12,titles[i],forms[i],step<3 or (step==5 and i==3))
        for i in range(3): arrow(i,i+1,4.12,BLUE if step<3 else METHOD_PALETTE['inactive_arrow'])
        if step==1:
            for x,s in zip(positions,['Nuclear data,\nproperties, geometry,\noperating conditions',
                'Governing equations\nand operating constraints',
                'Flux, temperature,\nvelocity, precursors,\n'+r'$k_{\mathrm{eff}}$',
                'Reactivity,\ntemperatures,\npower peaking']):
                label(x,2.8,s,fontsize=9)
            label(7.15,1.05,'Inputs determine the coupled state; responses extract quantities of interest.',fontsize=10)
        elif step==2:
            for x in (positions[0],positions[3]):
                ax.plot([x,x],[3.52,2.55],color=RED,lw=1)
            ax.add_patch(FancyArrowPatch((positions[0],2.55),(positions[3],2.55),
                arrowstyle='-|>',mutation_scale=10,color=RED,lw=1.2))
            label(7.15,2.95,'Change an input: how does the response change?',fontsize=10,color=RED)
            label(7.15,1.65,r'$\displaystyle\frac{\mathrm{d}J_i}{\mathrm{d}\alpha_k}'
                  r'$  includes the induced change in $y$',fontsize=11)
            label(7.15,.55,'The derivative follows the specified operating constraints.',fontsize=9)
        elif step==3:
            lower=[r'$\alpha+h e_k$',r'$R(\alpha+h e_k,y_h)=0$',r'$y_h$',r'$J_{i,h}$']
            for i in range(4): box(i,2.32,['Perturb one input','Solve again','New state','New response'][i],lower[i])
            for i in range(3): arrow(i,i+1,2.32)
            ax.add_patch(FancyArrowPatch((12.7,3.53),(12.7,2.91),arrowstyle='<->',mutation_scale=7,color=RED,lw=.9))
            label(13.45,3.21,r'$\Delta J_i$',fontsize=9,color=RED)
            label(7.15,1.03,r'$\displaystyle\frac{\mathrm{d}J_i}{\mathrm{d}\alpha_k}'
                r'\simeq\frac{J_i(\alpha+h e_k,y_h)-J_i(\alpha,y)}{h}$',fontsize=10)
            label(7.15,.28,'One perturbed direct solve per input direction; choose the step carefully.',fontsize=9)
        elif step==4:
            lower=[r'$\delta\alpha=e_k$',r'$R_y\,y_k=-R_{\alpha_k}$',r'$y_k$',r'$\mathrm{d}J_i/\mathrm{d}\alpha_k$']
            for i in range(4): box(i,2.32,['Input direction','Linearised model','State change','Derivative'][i],lower[i])
            for i in range(3): arrow(i,i+1,2.32)
            label(7.15,1.03,r'$\displaystyle\frac{\mathrm{d}J_i}{\mathrm{d}\alpha_k}'
                  r'=J_{i,\alpha_k}+J_{i,y}\,y_k$',fontsize=10)
            label(7.15,.28,r'$y_k=\mathrm{d}y/\mathrm{d}\alpha_k$: one linearised coupled solve per input direction.',fontsize=9)
        else:
            lower=[r'$\partial\mathcal{L}_i/\partial\alpha_k$',r'$\lambda_i$',r'$J_{i,y}$',r'$J_i$']
            for i in range(4): box(i,2.32,['All inputs','Adjoint solve','Response seed','One response'][i],lower[i])
            for i in (3,2,1): arrow(i,i-1,2.32,RED)
            label(7.15,1.03,r'$\displaystyle\mathcal{L}_i=J_i+\langle\lambda_i,R\rangle'
                r'\qquad\frac{\mathrm{d}J_i}{\mathrm{d}\alpha_k}=\frac{\partial\mathcal{L}_i}{\partial\alpha_k}$',fontsize=10)
            label(7.15,.28,'One adjoint solve per scalar response, then parameter-specific evaluations.',fontsize=9)
        fig.savefig(OUT/name,backend='pgf'); plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({
        'source_sha256':source_hash(),'matplotlib':mpl.__version__,'tex_engine':'pdflatex',
        'outputs':{n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in NAMES}},indent=2)+'\n')


if __name__=='__main__':
    generate() if '--generate' in sys.argv else ensure_figures(force='--force' in sys.argv)
