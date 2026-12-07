"""Plot the recorded 1D work--precision experiment; never launch calculations."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
from statistics import median
from opening_figures import ROOT, BLUE, RED, INK

OUT=ROOT/'assets/authored/loop-performance'
NAMES=('accuracy-time','sensitivity-cost')
SERIES=(('velocity',r'$u$',BLUE),
        ('precursor_diffusion',r'$D$','#bb7b16'),
        ('core_length',r'$\ell_{\mathrm{core}}$','#25806b'))
STAGE_COLOURS={'direct':'#999999','adjoint':BLUE,'evaluation':'#bb7b16','fd':RED}


def rows(name):
    return [json.loads(line) for line in (OUT/name).read_text().splitlines() if line.strip()]


def results():
    nominal=[r for r in rows('nominal.jsonl') if r['kind']=='nominal']
    meshes={}
    for n in sorted({r['n_cells'] for r in nominal}):
        sample=[r for r in nominal if r['n_cells']==n]
        assert len(sample)==3 and {r['repeat'] for r in sample}=={1,2,3}
        assert all(len(r['sensitivities'])==16 for r in sample)
        meshes[n]={'samples':sample,
          'direct_seconds':median(r['direct']['seconds'] for r in sample),
          'adjoint_seconds':median(r['adjoint']['seconds'] for r in sample),
          'evaluation_seconds':median(r['sensitivity_seconds'] for r in sample),
          'total_seconds':median(r['total_seconds'] for r in sample),
          'reactivity_pcm':median(r['direct']['reactivity_pcm'] for r in sample),
          'temperature_K':median(r['direct']['max_temperature_K'] for r in sample),
          'sensitivities':{p:median(r['sensitivities'][p]['scaled_pcm'] for r in sample)
                           for p in sample[0]['sensitivities']}}
    assert set(meshes)=={600,6000,19200,60000}
    fd=rows('fd.jsonl')
    batch=next(r for r in fd if r['kind']=='fd_batch')
    pairs=[r for r in fd if r['kind']=='fd_pair']
    assert len(pairs)==batch['n_parameters']==16
    assert batch['n_cells']==6000
    gaps={r['parameter']:100*abs(meshes[6000]['sensitivities'][r['parameter']]-r['scaled_pcm_fd'])/abs(r['scaled_pcm_fd']) for r in pairs}
    return meshes,batch,gaps


def source_hash():
    files=[Path(__file__),ROOT/'defensefonts.sty',ROOT/'requirements-figures.txt',
           OUT/'nominal.jsonl',OUT/'fd.jsonl',OUT/'quality.jsonl',OUT/'provenance.json']
    return hashlib.sha256(b''.join(p.read_bytes() for p in files)).hexdigest()


def ensure_figures():
    path=OUT/'build.json'
    if path.exists():
        d=json.loads(path.read_text())
        if d['source_sha256']==source_hash() and all((OUT/f'{n}.pdf').exists() and d['outputs'].get(n)==hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES):
            print('Loop work--precision figures: up to date',flush=True)
            return
    python=ROOT/'.venv'/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    subprocess.run([str(python),__file__,'--generate'],cwd=ROOT,check=True)


def generate():
    os.environ['TEXINPUTS']=ROOT.as_posix()+os.pathsep+os.environ.get('TEXINPUTS','')
    import numpy as np
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import LogLocator,NullFormatter,MaxNLocator
    mpl.rcParams.update({'pgf.texsystem':'pdflatex','pgf.rcfonts':False,
      'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath}',
      'font.family':'serif','font.size':10,'text.color':INK,'text.usetex':True,
      'savefig.transparent':True})
    data,fd,gaps=results()
    reference=data[60000]
    ns=[n for n in data if n!=60000]
    direct=np.array([data[n]['direct_seconds'] for n in ns])
    total=np.array([data[n]['total_seconds'] for n in ns])
    fig=plt.figure(figsize=(16/2.54,6.6/2.54))
    top=fig.add_axes([.10,.59,.32,.30])
    bottom=fig.add_axes([.10,.18,.32,.30])
    right=fig.add_axes([.61,.18,.36,.71])
    for ax,key,label in [(top,'reactivity_pcm',r'$|\Delta\varrho|$ (pcm)'),
                         (bottom,'temperature_K',r'$|\Delta T_{\max}|$ (K)')]:
        y=np.array([abs(data[n][key]-reference[key]) for n in ns])
        assert all(y>0)
        ax.plot(direct,y,'o-',color=BLUE,lw=1.1,ms=4)
        if ax is top:
            for n,x,v in zip(ns,direct,y):
                ax.annotate(f'{n:,}'.replace(',',r'\,'),(x,v),xytext=(4,4),textcoords='offset points',fontsize=8)
        ax.set_ylabel(label,fontsize=10)
    for p,label,colour in SERIES:
        y=np.array([100*abs(data[n]['sensitivities'][p]/reference['sensitivities'][p]-1) for n in ns])
        assert all(y>0)
        right.plot(total,y,'o-',label=label,color=colour,lw=1.1,ms=4)
        right.annotate(label,(total[-1],y[-1]),xytext=(5,0),textcoords='offset points',
                       va='center',color=colour,fontsize=9)
    right.set_ylabel(r'Relative sensitivity difference (\%)',fontsize=10)
    right.set_ylim(1e-4,15)
    for ax in (top,bottom,right):
        ax.set_xscale('log');ax.set_yscale('log')
        ax.set_xlim(.4,25)
        for axis in (ax.xaxis,ax.yaxis):
            axis.set_major_locator(LogLocator(base=10,numticks=6))
            axis.set_minor_locator(LogLocator(base=10,subs=range(2,10),numticks=100))
            axis.set_minor_formatter(NullFormatter())
        ax.tick_params(which='major',labelsize=9)
        ax.tick_params(which='minor',length=1.5)
        ax.grid(which='major',color='.75',lw=.45)
        ax.grid(which='minor',color='.88',lw=.25)
        ax.spines[['top','right']].set_visible(False)
    top.tick_params(labelbottom=False)
    bottom.set_xlabel('Direct-solve time (s)',fontsize=10)
    right.set_xlabel('Direct + adjoint + 16 sensitivities (s)',fontsize=9)
    top.set_title('Responses',fontsize=11)
    right.set_title('Sensitivities',fontsize=11)
    fig.savefig(OUT/'accuracy-time.pdf');plt.close(fig)

    sample=data[6000]
    stages=[sample[k] for k in ('direct_seconds','adjoint_seconds','evaluation_seconds')]
    adj_total=sum(stages)
    fd_total=stages[0]+fd['perturbation_seconds']
    # Compare route costs with the same measured nominal-state cost in both bars.
    fig=plt.figure(figsize=(16/2.54,6.4/2.54))
    ax=fig.add_axes([.25,.39,.66,.40])
    ax.barh([1,0],[stages[0],stages[0]],height=.42,color=STAGE_COLOURS['direct'],label='Nominal direct')
    ax.barh(1,stages[1],left=stages[0],height=.42,color=STAGE_COLOURS['adjoint'],label='Adjoint solve')
    ax.barh(1,stages[2],left=sum(stages[:2]),height=.42,color=STAGE_COLOURS['evaluation'],label='16 evaluations')
    ax.barh(0,fd['perturbation_seconds'],left=stages[0],height=.42,color=STAGE_COLOURS['fd'],label='32 perturbed solves')
    ax.set_yticks([1,0],['Adjoint route','Centred FD'])
    ax.set_xlabel('Wall-clock time (s)')
    ax.set_xlim(0,fd_total*1.17)
    ax.set_ylim(-.5,1.5)
    ax.tick_params(axis='y',length=0)
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.grid(axis='x',color='.86',lw=.5);ax.set_axisbelow(True)
    ax.spines[['top','right','left']].set_visible(False)
    for y,t in [(1,adj_total),(0,fd_total)]:
        ax.text(t+fd_total*.025,y,f'{t:.2f} s',va='center',fontsize=10)
    fig.legend(*ax.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.56,.99),ncol=2,frameon=False,fontsize=9)
    fig.text(.56,.15,rf'Including the shared nominal state: ${fd_total/adj_total:.1f}\times$ faster',ha='center',fontsize=11)
    fig.text(.56,.085,rf'Maximum adjoint--FD difference: ${max(gaps.values()):.4f}\%$',ha='center',fontsize=9)
    fig.text(.5,.025,'Adjoint: median stage times of three runs. FD: one warm-started batch.',ha='center',fontsize=8.5)
    fig.savefig(OUT/'sensitivity-cost.pdf');plt.close(fig)
    # Store every derived statistic used in the figures for inspection.
    summary={str(n):{k:v for k,v in row.items() if k!='samples'} for n,row in data.items()}
    (OUT/'build.json').write_text(json.dumps({'source_sha256':source_hash(),
      'outputs':{n:hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES},
      'mesh_medians':summary,'fd_batch_seconds':fd['perturbation_seconds'],
      'common_nominal_seconds':stages[0],'adjoint_route_seconds':adj_total,'fd_route_seconds':fd_total,
      'total_route_speedup':fd_total/adj_total,'adjoint_fd_difference_percent':gaps},indent=2)+'\n')


if __name__=='__main__':
    generate() if '--generate' in sys.argv else ensure_figures()
