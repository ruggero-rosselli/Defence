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
NAMES=('fd-uniform','fd-adapted','sharp','smooth')
LABELS={'D':'Diffusion','SIGMA_T':'Total cross-sections','SIGMA_F':'Fission cross-sections',
 'SIGMA_S':'Scattering','E_FISS':'Fission energy','NU_neut':'Neutron yield',
 'CHI_P':'Prompt spectrum','CHI_D':'Delayed spectrum','BETA':'Delayed fractions',
 'LAMBDA':'Precursor decay','ulid':'Lid amplitude','Sc':'Schmidt number','Pr':'Prandtl number',
 'nuvisc':'Viscosity','g':'Gravity','cp':'Heat capacity','gamma':'Cooling',
 'Pfis':'Fission power','alpha':'Thermal expansion'}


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
        fd=name.startswith('fd-')
        filename='forward-fd-vs-centred-fd.csv' if fd else 'sharp-vs-smooth-lid-sensitivities.csv'
        rows=list(csv.DictReader((OUT/filename).open()))
        fig=plt.figure(figsize=(15.8/2.54,6.1/2.54))
        series=[('forward_gap','Uniform forward',RED,'o')]
        if name=='fd-adapted':series.append(('adapted_forward_gap','Adapted forward',BLUE,'D'))
        if not fd:
            series=[('sharp_gap','Sharp lid',RED,'o')]
            if name=='smooth':series.append(('smooth_gap','Smooth lid',BLUE,'D'))
        for left,title,subset in ((.22,'Nuclear-data families',[r for r in rows if r['index_zero_based']]),
                                   (.73,'Scalar inputs',[r for r in rows if not r['index_zero_based']])):
            ax=fig.add_axes([left,.28,.25,.61])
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
            ax.tick_params(axis='y',length=0,labelsize=8);ax.tick_params(axis='x',labelsize=8)
            ax.grid(axis='x',color='.87',lw=.5);ax.set_axisbelow(True)
            for spine in ('left','right','top'):ax.spines[spine].set_visible(False)
            ax.set_title(title,fontsize=10)
            for key,label,colour,marker in series:
                values=[float(r[key]) for r in subset]
                assert all(v>0 for v in values)
                ax.plot(values,range(len(subset)),linestyle='none',marker=marker,ms=4,
                        color=colour,label=label)
        fig.legend(*ax.get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.60,.07),
                   ncol=2,frameon=False,fontsize=9)
        fig.text(.60,.015,r'Relative discrepancy from adapted FD reference (\%)',ha='center',fontsize=9)
        fig.savefig(OUT/f'{name}.pdf');plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({'source_sha256':source_hash(),
      'outputs':{n:hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES}},indent=2)+'\n')


if __name__=='__main__':
    generate() if '--generate' in sys.argv else ensure_figures()
