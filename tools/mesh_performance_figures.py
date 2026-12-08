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
NAMES=('mesh-convergence','timing-scaling')
MESHES=(120,240,480,600,1200,2400,4800,6000,9600,19200,38400,60000)
FD_MESHES=(120,600,2400,6000,19200,60000)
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
    assert set(meshes)==set(MESHES)
    fd=rows('fd.jsonl')+rows('fd-scaling.jsonl')
    batches={r['n_cells']:r for r in fd if r['kind']=='fd_batch'}
    assert set(batches)==set(FD_MESHES)
    gaps={}
    for n,batch in batches.items():
        pairs=[r for r in fd if r['kind']=='fd_pair' and r['n_cells']==n]
        assert len(pairs)==batch['n_parameters']==16
        gaps[n]={r['parameter']:100*abs(meshes[n]['sensitivities'][r['parameter']]-r['scaled_pcm_fd'])/abs(r['scaled_pcm_fd']) for r in pairs}
    return meshes,batches,gaps


def source_hash():
    files=[Path(__file__),ROOT/'defencefonts.sty',ROOT/'requirements-figures.txt',
           OUT/'nominal.jsonl',OUT/'fd.jsonl',OUT/'fd-scaling.jsonl',
           OUT/'quality.jsonl',OUT/'provenance.json',OUT/'scaling-provenance.json']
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
    from matplotlib.ticker import LogLocator,NullFormatter
    mpl.rcParams.update({'pgf.texsystem':'pdflatex','pgf.rcfonts':False,
      'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defencefonts}\usepackage{amsmath}',
      'font.family':'serif','font.size':10,'text.color':INK,'text.usetex':True,
      'savefig.transparent':True})
    data,batches,gaps=results()
    reference=data[60000]
    ns=[n for n in data if n!=60000]
    cells=np.array(ns)
    def log_style(ax):
        ax.set_xscale('log');ax.set_yscale('log')
        ax.set_xlim(100,1e5)
        for axis in (ax.xaxis,ax.yaxis):
            axis.set_major_locator(LogLocator(base=10,numticks=6))
            axis.set_minor_locator(LogLocator(base=10,subs=range(2,10),numticks=100))
            axis.set_minor_formatter(NullFormatter())
        ax.tick_params(which='major',labelsize=9)
        ax.tick_params(which='minor',length=1.5)
        ax.grid(which='major',color='.75',lw=.45)
        ax.grid(which='minor',color='.88',lw=.25)
        ax.spines[['top','right']].set_visible(False)
    fig=plt.figure(figsize=(16/2.54,6.6/2.54))
    top=fig.add_axes([.10,.59,.32,.30])
    bottom=fig.add_axes([.10,.18,.32,.30])
    right=fig.add_axes([.61,.18,.36,.71])
    for ax,key,label in [(top,'reactivity_pcm',r'$|\Delta\varrho|$ (pcm)'),
                         (bottom,'temperature_K',r'$|\Delta T_{\max}|$ (K)')]:
        y=np.array([abs(data[n][key]-reference[key]) for n in ns])
        assert all(y>0)
        ax.plot(cells,y,'o-',color=BLUE,lw=1.1,ms=3.5)
        ax.set_ylabel(label,fontsize=10)
    sensitivity_errors=[]
    for p,label,colour in SERIES:
        y=np.array([100*abs(data[n]['sensitivities'][p]/reference['sensitivities'][p]-1) for n in ns])
        assert all(y>0)
        sensitivity_errors.extend(y)
        right.plot(cells,y,'o-',label=label,color=colour,lw=1.1,ms=3.5)
        right.annotate(label,(cells[-1],y[-1]),xytext=(5,0),textcoords='offset points',
                       va='center',color=colour,fontsize=9)
    right.set_ylabel(r'Relative sensitivity difference (\%)',fontsize=10)
    right.set_ylim(min(sensitivity_errors)*.45,max(sensitivity_errors)*2)
    for ax in (top,bottom,right):
        log_style(ax)
    top.tick_params(labelbottom=False)
    bottom.set_xlabel('Number of cells $N$',fontsize=10)
    right.set_xlabel('Number of cells $N$',fontsize=10)
    top.set_title('Responses',fontsize=11)
    right.set_title('Sensitivities',fontsize=11)
    fig.savefig(OUT/'mesh-convergence.pdf');plt.close(fig)

    all_cells=np.array(sorted(data))
    fd_cells=np.array(sorted(batches))
    fd_totals=np.array([batches[n]['total_seconds'] for n in fd_cells])
    fig=plt.figure(figsize=(16/2.54,6.6/2.54))
    left=fig.add_axes([.10,.20,.35,.68])
    right=fig.add_axes([.61,.20,.35,.68])
    for key,label,colour,marker in [
        ('direct_seconds','Direct solve',STAGE_COLOURS['direct'],'o'),
        ('adjoint_seconds','Adjoint solve',STAGE_COLOURS['adjoint'],'s'),
        ('evaluation_seconds','16 evaluations',STAGE_COLOURS['evaluation'],'^')]:
        left.plot(all_cells,[data[n][key] for n in all_cells],marker=marker,color=colour,lw=1.1,ms=3.5,label=label)
    right.plot(all_cells,[data[n]['total_seconds'] for n in all_cells],'o-',color=INK,lw=1.1,ms=3.5,label='Adjoint route')
    right.plot(fd_cells,fd_totals,'s-',color=RED,lw=1.1,ms=3.8,label='Centred FD')
    # A proportionality guide, not fitted or extrapolated run data.
    guide=np.array([6000,60000])
    guide_time=.45*data[60000]['total_seconds']*guide/60000
    right.plot(guide,guide_time,ls='--',color='.55',lw=.8)
    right.text(12000,.45*data[60000]['total_seconds']*12000/60000*.70,r'$\propto N$',color='.4',fontsize=9)
    for ax in (left,right):
        log_style(ax)
        ax.set_xlabel('Number of cells $N$',fontsize=10)
        ax.set_ylabel('Wall-clock time (s)',fontsize=10)
        ax.legend(loc='upper left',frameon=False,fontsize=9)
    left.set_ylim(.01,100)
    right.set_ylim(.4,10**np.ceil(np.log10(max(fd_totals)*1.15)))
    left.set_title('Stages of the adjoint route',fontsize=11)
    right.set_title('Complete 16-sensitivity batches',fontsize=10.5)
    fig.savefig(OUT/'timing-scaling.pdf');plt.close(fig)
    # Store every derived statistic used in the figures for inspection.
    summary={str(n):{k:v for k,v in row.items() if k!='samples'} for n,row in data.items()}
    (OUT/'build.json').write_text(json.dumps({'source_sha256':source_hash(),
      'outputs':{n:hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES},
      'mesh_medians':summary,
      'fd_route_seconds':{str(n):float(t) for n,t in zip(fd_cells,fd_totals)},
      'total_route_speedup':{str(n):float(t/data[n]['total_seconds']) for n,t in zip(fd_cells,fd_totals)},
      'adjoint_fd_difference_percent':gaps},indent=2)+'\n')


if __name__=='__main__':
    generate() if '--generate' in sys.argv else ensure_figures()
