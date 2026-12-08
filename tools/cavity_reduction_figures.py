"""Compare all recorded full and frozen-field cavity adjoint derivatives."""
from pathlib import Path
import csv
import hashlib
import json
import os
import subprocess
import sys
from opening_figures import ROOT, BLUE, RED, INK

OUT=ROOT/'assets/authored/cavity-reduction'
PANELS=(
 ('Nuclear-data families',.22,[
  ('D',r'Diffusion $D^g$'),('SIGMA_T',r'Total cross-sections $\Sigma_t^g$'),
  ('SIGMA_F',r'Fission cross-sections $\Sigma_f^g$'),('SIGMA_S',r'Scattering $\Sigma_{s,0}^{g\prime\to g}$'),
  ('NU_neut',r'Neutron yield $\nu^g$'),('CHI_P',r'Prompt spectrum $\chi_p^g$'),
  ('CHI_D',r'Delayed spectrum $\chi_d^g$'),('BETA',r'Delayed fractions $\beta_i$'),
  ('LAMBDA',r'Precursor decay $\lambda_i$'),('E_FISS',r'Fission energy $\kappa^g$')]),
 ('Global inputs',.73,[
  ('ulid',r'Lid speed $u_{\mathrm{lid}}$'),('g',r'Gravity $g$'),
  ('nuvisc',r'Viscosity $\nu$'),('alpha',r'Thermal expansion $\alpha_V$'),
  ('Sc',r'Schmidt number $\mathrm{Sc}$'),('Pr',r'Prandtl number $\mathrm{Pr}$'),
  ('cp',r'Heat capacity $\rho c_p$'),('gamma',r'Cooling $\gamma$'),('Pfis',r'Fission power $P_{\mathrm{fis}}$')]))


def source_hash():
    paths=[Path(__file__),ROOT/'defencefonts.sty',ROOT/'requirements-figures.txt',
           OUT/'sensitivities.csv',OUT/'provenance.json',OUT/'eigen-checks.json']
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()


def ensure_figure():
    p=OUT/'build.json'
    if p.exists():
        d=json.loads(p.read_text())
        if d['source_sha256']==source_hash() and (OUT/'comparison.pdf').exists() and d['output_sha256']==hashlib.sha256((OUT/'comparison.pdf').read_bytes()).hexdigest():
            print('Frozen-field cavity comparison: up to date',flush=True)
            return
    python=ROOT/'.venv'/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    subprocess.run([str(python),__file__,'--generate'],cwd=ROOT,check=True)


def generate():
    os.environ['TEXINPUTS']=ROOT.as_posix()+os.pathsep+os.environ.get('TEXINPUTS','')
    import numpy as np
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator,LogFormatterMathtext,LogLocator,NullFormatter
    mpl.rcParams.update({'pgf.texsystem':'pdflatex','pgf.rcfonts':False,
      'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defencefonts}\usepackage{amsmath}',
      'font.family':'serif','font.size':9,'text.color':INK,'text.usetex':True,
      'savefig.transparent':True})
    rows=list(csv.DictReader((OUT/'sensitivities.csv').open()))
    assert len(rows)==103
    plotted=0
    fig=plt.figure(figsize=(15.8/2.54,7.1/2.54))
    for title,left,families in PANELS:
        ax=fig.add_axes([left,.18,.25,.75])
        for y,(family,label) in enumerate(families):
            group=[r for r in rows if r['family']==family]
            assert group
            placed=[]
            for r in sorted(group,key=lambda r:float(r['reduced_vs_full_relative_gap'])):
                full,reduced=float(r['full_derivative']),float(r['reduced_derivative'])
                assert full!=0
                change=100*abs(reduced-full)/abs(full)
                assert change>0
                assert np.isclose(change,100*float(r['reduced_vs_full_relative_gap']),rtol=1e-10)
                if reduced==0:
                    offset=0
                else:
                    # Small deterministic display offsets separate overlapping group markers.
                    candidates=(0,.14,-.14,.28,-.28)
                    offset=next((v for v in candidates if all(abs(np.log10(change)-x)>.16 or abs(v-z)>.13 for x,z in placed)),candidates[len(placed)%5])
                placed.append((np.log10(change),offset))
                ax.plot(change,y+offset,marker='x' if reduced==0 else 'o',
                        color=RED if reduced==0 else BLUE,ms=3.4 if reduced==0 else 2.4,
                        mew=.8,alpha=1 if reduced==0 else .8,linestyle='none')
                if family=='LAMBDA' and r['index_zero_based']=='7':
                    ax.annotate(r'$\lambda_8$',(change,y+offset),xytext=(4,5),
                                textcoords='offset points',fontsize=7.5,color=BLUE)
                plotted+=1
        ax.axvline(100,color=RED,lw=.7,ls='--',alpha=.4)
        ax.set_yticks(range(len(families)),[label for _,label in families])
        ax.set_ylim(len(families)-.65,-.65)
        ax.set_xscale('log');ax.set_xlim(1e-6,300)
        ax.xaxis.set_major_locator(FixedLocator([1e-6,1e-4,1e-2,1,1e2]))
        ax.xaxis.set_major_formatter(LogFormatterMathtext())
        ax.xaxis.set_minor_locator(LogLocator(base=10,subs=(1,),numticks=20))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.tick_params(axis='y',length=0,labelsize=8.5)
        ax.tick_params(axis='x',labelsize=8)
        ax.grid(axis='x',color='.87',lw=.5);ax.set_axisbelow(True)
        ax.spines[['left','right','top']].set_visible(False)
        ax.set_title(title,fontsize=10)
    assert plotted==103
    fig.text(.60,.065,r'Change from full adjoint sensitivity (\%)',ha='center',fontsize=10)
    fig.savefig(OUT/'comparison.pdf');plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({'source_sha256':source_hash(),
      'output_sha256':hashlib.sha256((OUT/'comparison.pdf').read_bytes()).hexdigest(),
      'plotted_inputs':plotted,'metric':'100*abs(reduced-full)/abs(full), native signed derivatives; retains zero nominal scattering coefficients',
      'frozen_fields':['temperature','velocity'],'zero_marker':'red cross'},indent=2)+'\n')


if __name__=='__main__':
    generate() if '--generate' in sys.argv else ensure_figure()
