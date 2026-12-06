"""Redraw the thesis adjoint pressure using a symmetric, zero-centred colour map."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/adjoint-pressure'


def source_hash():
    paths = [Path(__file__), OUT/'pressure.json', ROOT/'defensefonts.sty',
             ROOT/'requirements-figures.txt']
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()


def ensure_figure():
    manifest = OUT/'build.json'
    if manifest.exists() and (OUT/'pressure.pdf').exists():
        record = json.loads(manifest.read_text())
        if record['source_sha256'] == source_hash() and record['output_sha256'] == hashlib.sha256((OUT/'pressure.pdf').read_bytes()).hexdigest():
            print('Adjoint pressure: up to date', flush=True)
            return
    python = ROOT/'.venv'/('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python), __file__, '--generate'], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix()+os.pathsep+os.environ.get('TEXINPUTS','')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    import matplotlib.tri as tri
    import numpy as np
    from math import ceil, floor, log10
    mpl.rcParams.update({'pgf.texsystem':'pdflatex', 'pgf.rcfonts':False,
        'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath}',
        'font.family':'serif', 'font.serif':['Latin Modern Roman'],
        'font.size':12, 'text.usetex':True, 'savefig.transparent':True})
    record = json.loads((OUT/'pressure.json').read_text())
    xy = np.asarray(record['vertices']); pressure = np.asarray(record['pressure'])
    assert len(pressure) == len(xy) and np.isfinite(pressure).all()
    assert pressure.min() < 0 < pressure.max()
    mesh = tri.Triangulation(xy[:,0],xy[:,1],record['triangles'])
    maximum = float(np.abs(pressure).max())
    unit = 10**floor(log10(maximum))
    limit = ceil(maximum/unit)*unit
    # Match the original panel's canvas and axes, keeping neighbouring maps aligned.
    width,height=222.2362213,270.4252014
    fig = plt.figure(figsize=(width/72,height/72))
    ax = fig.add_axes([48.188976/width,1-154.204727/height,125.858265/width,125.858265/height])
    image = ax.tripcolor(mesh,pressure,shading='gouraud',cmap='RdBu_r',
        vmin=-limit,vmax=limit,rasterized=True)
    ax.set(aspect='equal',xlim=(0,2),ylim=(0,2),xticks=[0,1,2],yticks=[0,1,2],
           xlabel=r'$x_1$ (m)',ylabel=r'$x_2$ (m)')
    ax.tick_params(direction='in',length=3)
    ax.xaxis.labelpad=3; ax.yaxis.labelpad=3
    bar = fig.colorbar(image,cax=fig.add_axes([48.24/width,1-213.12/height,126/width,8.64/height]),
        orientation='horizontal',ticks=[-limit,0,limit])
    bar.ax.tick_params(labelsize=10,length=2)
    bar.set_label(r'$p^*$ ($\mathrm{kg}^{-1}$)',labelpad=3)
    fig.savefig(OUT/'pressure.pdf',dpi=400)
    plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({'source_sha256':source_hash(),
        'output_sha256':hashlib.sha256((OUT/'pressure.pdf').read_bytes()).hexdigest(),
        'colormap':'RdBu_r','limits':[-limit,limit],
        'data_min':float(pressure.min()),'data_max':float(pressure.max())},indent=2)+'\n')


if __name__ == '__main__':
    generate() if '--generate' in sys.argv else ensure_figure()
