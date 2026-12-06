"""Latest thesis FD validation and sharp/smooth adjoint discrepancy plots."""
from pathlib import Path
import csv
import hashlib
import json
import os
import subprocess
import sys
from opening_figures import ROOT, BLUE, RED

OUT=ROOT/'assets/authored/sensitivity-validation'
NAMES=('fd-uniform','fd-uniform-step','fd-forward','fd-forward-step','fd-adapted','sharp','smooth')
LABELS={'D':'Diffusion','SIGMA_T':'Total cross-sections','SIGMA_F':'Fission cross-sections',
 'SIGMA_S':'Scattering','E_FISS':'Fission energy','NU_neut':'Neutron yield',
 'CHI_P':'Prompt spectrum','CHI_D':'Delayed spectrum','BETA':'Delayed fractions',
 'LAMBDA':'Precursor decay','ulid':'Lid amplitude','Sc':'Schmidt number','Pr':'Prandtl number',
 'nuvisc':'Viscosity','g':'Gravity','cp':'Heat capacity','gamma':'Cooling',
 'Pfis':'Fission power','alpha':'Thermal expansion'}


def sequential_fd_rows():
    """Use the newer estimate as denominator for each successive-method change."""
    records=list(csv.DictReader((OUT/'reactivity-sensitivities.csv').open()))
    for r in records:
        uniform,forward,reference=(float(r[k]) for k in ('uniform_forward','adapted_forward','sharp_fd'))
        if forward==0 or reference==0:
            raise ValueError('Relative FD changes require nonzero newer estimates.')
        r['uniform_to_adapted']=100*abs(uniform-forward)/abs(forward)
        r['adapted_to_centred']=100*abs(forward-reference)/abs(reference)
    selected=[]
    for family in dict.fromkeys(r['family'] for r in records):
        candidates=[r for r in records if r['family']==family]
        selected.append(max(candidates,key=lambda r:max(r['uniform_to_adapted'],r['adapted_to_centred'])))
    return sorted(selected,key=lambda r:max(r['uniform_to_adapted'],r['adapted_to_centred']),reverse=True)


def source_hash():
    paths=[Path(__file__), ROOT/'defensefonts.sty',ROOT/'requirements-figures.txt',
           *sorted(OUT.glob('*.csv'))]
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()


def ensure_figures():
    manifest=OUT/'build.json'
    if manifest.exists():
        r=json.loads(manifest.read_text())
        if r['source_sha256']==source_hash() and all((OUT/f'{n}.pdf').exists() and
            r['outputs'].get(n)==hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES):
            print('Sensitivity validation: up to date',flush=True);return
    python=ROOT/'.venv'/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    subprocess.run([str(python),__file__,'--generate'],cwd=ROOT,check=True)


def plot_step_mechanism(plt, name):
    """Qualitative mechanisms only: these are not fitted cavity sweep data."""
    import numpy as np
    from matplotlib.ticker import LogLocator, NullFormatter
    from opening_figures import PALETTE
    h=np.logspace(-8,-1,240)
    fig=plt.figure(figsize=(15.8/2.54,7.1/2.54))
    if name=='fd-uniform-step':
        cases=[(.09,'Parameter A',1e-7,1e-5),(.57,'Parameter B',8e-4,2e-2)]
        for left,title,lo,hi in cases:
            ax=fig.add_axes([left,.25,.36,.53])
            slope=1+.55*np.tanh(.20*h/hi)+.22*np.tanh(lo/h)*np.sin(4*np.log(h))
            ax.axvspan(lo,hi,color=PALETTE['cool_tint'])
            ax.axhline(1,color='.6',lw=.7,ls='--')
            ax.plot(h,slope,color=BLUE,lw=1.1)
            ax.axvline(1e-4,color=RED,lw=1.2)
            ax.text(1e-4,1.56,r'$h=10^{-4}$',ha='center',color=RED,fontsize=9)
            ax.set_title(title,fontsize=11)
            ax.text((lo*hi)**.5,.72,'Plateau',ha='center',fontsize=9)
            ax.set_ylim(.65,1.65)
            ax.set_yticks([])
            ax.set_ylabel('Estimated sensitivity',fontsize=9)
        fig.text(.5,.91,'One relative step can miss different plateaux',ha='center',fontsize=12)
        fig.text(.27,.055,'Too large: truncation error',ha='center',fontsize=10)
        fig.text(.75,.055,'Too small: numerical noise',ha='center',fontsize=10)
    else:
        ax=fig.add_axes([.15,.25,.71,.53])
        # A smooth scalar response plus illustrative solver noise.
        noise=.06*np.tanh(1e-6/h)*np.sin(4*np.log(h))
        forward=1+3*h+noise
        centred=1+2*h*h+noise
        ax.axvspan(2e-5,2e-3,color=PALETTE['cool_tint'])
        ax.axhline(1,color='.6',lw=.7,ls='--',label='Exact derivative')
        ax.plot(h,forward,color=RED,lw=1.2,label=r'Forward: $\mathcal{O}(h)$')
        ax.plot(h,centred,color=BLUE,lw=1.2,label=r'Centred: $\mathcal{O}(h^2)$')
        ax.set_ylim(.92,1.32)
        ax.set_yticks([])
        ax.set_ylabel('Estimated sensitivity',fontsize=9)
        ax.legend(loc='upper left',frameon=False,fontsize=9)
        ax.text(.95,.35,'Truncation error',transform=ax.transAxes,ha='right',fontsize=9)
        fig.text(.5,.91,'Adapting the step does not remove forward truncation error',ha='center',fontsize=11)
        fig.text(.5,.055,'Centred differences cancel the leading first-order error',ha='center',fontsize=10)
    for ax in fig.axes:
        ax.set_xscale('log')
        ax.set_xlim(1e-8,1e-1)
        ax.set_xticks([1e-8,1e-6,1e-4,1e-2])
        ax.xaxis.set_minor_locator(LogLocator(base=10,subs=range(2,10),numticks=100))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.tick_params(axis='x',labelsize=9,which='major')
        ax.tick_params(axis='x',length=2,which='minor')
        ax.spines[['top','right']].set_visible(False)
        ax.set_xlabel(r'$h=\left|\delta\alpha_k/\alpha_k\right|$',fontsize=10)
    fig.text(.97,.005,'Schematic',ha='right',fontsize=8,color='.45')
    fig.savefig(OUT/f'{name}.pdf')
    plt.close(fig)


def generate():
    os.environ['TEXINPUTS']=ROOT.as_posix()+os.pathsep+os.environ.get('TEXINPUTS','')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator,LogFormatterMathtext,LogLocator,NullFormatter
    mpl.rcParams.update({'pgf.texsystem':'pdflatex','pgf.rcfonts':False,
      'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath}',
      'font.family':'serif','font.size':9,'text.usetex':True,'savefig.transparent':True})
    for name in NAMES:
        if name.endswith('-step'):
            plot_step_mechanism(plt,name)
            continue
        fd=name.startswith('fd-')
        filename='forward-fd-vs-centred-fd.csv' if fd else 'sharp-vs-smooth-lid-sensitivities.csv'
        rows=sequential_fd_rows() if fd else list(csv.DictReader((OUT/filename).open()))
        if name=='fd-uniform':
            raw=list(csv.DictReader((OUT/'reactivity-sensitivities.csv').open()))
            fig=plt.figure(figsize=(15.8/2.54,7.1/2.54))
            for left,family,indices,title,ylabel in (
                (.14,'D',[0,2,5],'Diffusion coefficients',r'$\mathrm{d}\varrho/\mathrm{d}D^g$ ($\mathrm{pcm\,cm^{-1}}$)'),
                (.64,'LAMBDA',[0,3,7],'Precursor decay constants',r'$\mathrm{d}\varrho/\mathrm{d}\lambda_i$ ($\mathrm{pcm\,s}$)')):
                ax=fig.add_axes([left,.20,.30,.68])
                values=[(1e3 if family=='D' else 1e5)*float(next(r for r in raw if r['family']==family and r['index_zero_based']==str(i))['uniform_forward']) for i in indices]
                bars=ax.bar(range(len(indices)),values,width=.55,color='#555555')
                labels=[]
                for value in values:
                    text=f'{value:.3g}'
                    if 'e' in text:
                        mantissa,exponent=text.split('e')
                        text=rf'${mantissa}\times10^{{{int(exponent)}}}$'
                    labels.append(text)
                ax.bar_label(bars,labels=labels,padding=4,fontsize=8)
                ax.set_xticks(range(len(indices)),[str(i+1) for i in indices])
                ax.set(xlabel=r'Energy group $g$' if family=='D' else r'Precursor group $i$',ylabel=ylabel)
                ax.set_title(title,fontsize=10)
                ax.axhline(0,color='.35',lw=.6)
                ax.spines[['top','right']].set_visible(False)
                ax.margins(y=.15)
            fig.savefig(OUT/f'{name}.pdf');plt.close(fig)
            continue
        fig=plt.figure(figsize=(15.8/2.54,(7.1 if fd else 6.1)/2.54))
        series=[]
        if name in ('fd-forward','fd-adapted'):
            series.append(('uniform_to_adapted',r'Uniform $\to$ adapted forward',RED,'o'))
        if name=='fd-adapted':
            series.append(('adapted_to_centred',r'Adapted forward $\to$ centred',BLUE,'D'))
        if not fd:
            series=[('sharp_gap','Sharp lid',RED,'o')]
            if name=='smooth':series.append(('smooth_gap','Smooth lid',BLUE,'D'))
        for left,title,subset in ((.22,'Nuclear-data families',[r for r in rows if r['index_zero_based']]),
                                   (.73,'Scalar inputs',[r for r in rows if not r['index_zero_based']])):
            ax=fig.add_axes([left,.20 if fd else .28,.25,.73 if fd else .61])
            labels=[]
            for r in subset:
                # Retain exact selected group indices from the thesis labels.
                symbol=r['label'].split('$')[1] if '$' in r['label'] else ''
                labels.append(LABELS[r['family']]+' '+('$'+symbol+'$' if symbol else ''))
            ax.set_yticks(range(len(subset)),labels=labels)
            ax.set_ylim(len(subset)-.5,-.5)
            ax.set_xscale('log');ax.set_xlim((1e-7,1e3) if fd else (1e-8,20))
            decades=[1e-6,1e-4,1e-2,1,1e2] if fd else [1e-8,1e-6,1e-4,1e-2,1]
            ax.xaxis.set_major_locator(FixedLocator(decades));ax.xaxis.set_major_formatter(LogFormatterMathtext())
            ax.xaxis.set_minor_locator(LogLocator(base=10,subs=(1,),numticks=20));ax.xaxis.set_minor_formatter(NullFormatter())
            ax.tick_params(axis='y',length=0,labelsize=8.5 if fd else 8);ax.tick_params(axis='x',labelsize=8)
            ax.grid(axis='x',color='.87',lw=.5);ax.set_axisbelow(True)
            for spine in ('left','right','top'):ax.spines[spine].set_visible(False)
            ax.set_title(title,fontsize=10)
            for key,label,colour,marker in series:
                values=[float(r[key]) for r in subset]
                assert all(v>0 for v in values)
                ax.plot(values,range(len(subset)),linestyle='none',marker=marker,ms=4,
                        color=colour,label=label)
        if series:
            fig.legend(*ax.get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.55 if fd else .60,.035 if fd else .07),
                       ncol=2,frameon=False,fontsize=8.5 if fd else 9)
        xlabel=r'Relative change to the newer FD estimate (\%)' if fd else r'Relative discrepancy from adapted FD reference (\%)'
        fig.text(.60,.01 if fd else .015,xlabel,ha='center',fontsize=9)
        fig.savefig(OUT/f'{name}.pdf');plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({'source_sha256':source_hash(),
      'outputs':{n:hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES}},indent=2)+'\n')


if __name__=='__main__':
    generate() if '--generate' in sys.argv else ensure_figures()
