"""Redraw the three saved thermal-hydraulic adjoint fields with one plot style."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/adjoint-pressure'
NAMES = ('velocity', 'pressure', 'temperature')


def source_hash():
    paths = [Path(__file__), OUT/'pressure.json', OUT/'fields.npz', OUT/'fields-provenance.json', ROOT/'defencefonts.sty',
             ROOT/'requirements-figures.txt']
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()


def ensure_figure():
    manifest = OUT/'build.json'
    if manifest.exists():
        record = json.loads(manifest.read_text())
        if record['source_sha256'] == source_hash() and all((OUT/f'{n}.pdf').exists() and record.get('outputs',{}).get(n)==hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES):
            print('Thermal-hydraulic adjoint maps: up to date', flush=True)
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
    from matplotlib.ticker import FixedLocator, FormatStrFormatter, AutoMinorLocator
    mpl.rcParams.update({'pgf.texsystem':'pdflatex', 'pgf.rcfonts':False,
        'pgf.preamble':r'\usepackage[T1]{fontenc}\usepackage{defencefonts}\usepackage{amsmath}',
        'font.family':'serif', 'font.serif':['Latin Modern Roman'],
        'font.size':12, 'text.usetex':True, 'savefig.transparent':True})
    record = json.loads((OUT/'pressure.json').read_text())
    xy = np.asarray(record['vertices']); pressure = np.asarray(record['pressure'])
    assert len(pressure) == len(xy) and np.isfinite(pressure).all()
    assert pressure.min() < 0 < pressure.max()
    mesh = tri.Triangulation(xy[:,0],xy[:,1],record['triangles'])
    with np.load(OUT/'fields.npz',allow_pickle=False) as saved:
        gx,gy,ux,uy,temperature=(saved[k].copy() for k in ('grid_x','grid_y','ux','uy','temperature'))
    assert ux.shape==uy.shape==(len(gy),len(gx))
    assert len(temperature)==len(xy)
    assert all(np.isfinite(a).all() for a in (gx,gy,ux,uy,temperature))
    # Identical canvases, square axes, ticks and colourbar geometry in all panels.
    width,height=222.2362213,270.4252014
    labels={'velocity':r'$\|u^*\|$ ($10^{-7}\,\mathrm{s\,kg^{-1}\,m^{-1}}$)',
            'pressure':r'$p^*$ ($10^{-3}\,\mathrm{kg^{-1}}$)',
            'temperature':r'$T^*$ ($10^{-11}\,\mathrm{J^{-1}}$)'}
    limits={'velocity':(0,9),'pressure':(-10,10),'temperature':(0,1.6)}
    ticks={'velocity':[0,2,4,6,8],'pressure':[-10,-5,0,5,10],
           'temperature':[0,.4,.8,1.2,1.6]}
    for name in NAMES:
        fig = plt.figure(figsize=(width/72,height/72))
        ax = fig.add_axes([48.188976/width,1-154.204727/height,125.858265/width,125.858265/height])
        vmin,vmax=limits[name]
        if name=='velocity':
            image=ax.pcolormesh(gx,gy,np.hypot(ux,uy)/1e-7,shading='gouraud',
                cmap='viridis',vmin=vmin,vmax=vmax,rasterized=True)
            ax.streamplot(gx,gy,ux,uy,density=1.6,color='white',linewidth=.65,
                          arrowsize=.65,broken_streamlines=True)
        else:
            values,cmap=(pressure/1e-3,'RdBu_r') if name=='pressure' else (temperature/1e-11,'jet')
            image=ax.tripcolor(mesh,values,shading='gouraud',cmap=cmap,
                              vmin=vmin,vmax=vmax,rasterized=True)
        ax.set(aspect='equal',xlim=(0,2),ylim=(0,2),xlabel=r'$x_1$ (m)',ylabel=r'$x_2$ (m)')
        for axis in (ax.xaxis,ax.yaxis):
            axis.set_major_locator(FixedLocator([0,.5,1,1.5,2]))
            axis.set_major_formatter(FormatStrFormatter('%g'))
            axis.set_minor_locator(AutoMinorLocator(2))
        ax.tick_params(which='major',direction='in',length=3,labelsize=11)
        ax.tick_params(which='minor',direction='in',length=1.5)
        ax.grid(which='major',color='.45',alpha=.35,lw=.4)
        ax.xaxis.labelpad=3; ax.yaxis.labelpad=3
        bar=fig.colorbar(image,cax=fig.add_axes([48.24/width,1-213.12/height,126/width,8.64/height]),
                        orientation='horizontal',ticks=ticks[name],extend='max' if name=='temperature' else 'neither')
        bar.ax.tick_params(labelsize=10,length=2,direction='out')
        bar.ax.xaxis.set_major_formatter(FormatStrFormatter('%g'))
        bar.set_label(labels[name],labelpad=3,fontsize=12)
        fig.savefig(OUT/f'{name}.pdf',dpi=400)
        plt.close(fig)
    (OUT/'build.json').write_text(json.dumps({'source_sha256':source_hash(),
        'outputs':{n:hashlib.sha256((OUT/f'{n}.pdf').read_bytes()).hexdigest() for n in NAMES},
        'display_limits':limits,'display_scales':{'velocity':1e-7,'pressure':1e-3,'temperature':1e-11},
        'data_ranges':{'velocity_grid':[float(np.hypot(ux,uy).min()),float(np.hypot(ux,uy).max())],
                       'pressure':[float(pressure.min()),float(pressure.max())],
                       'temperature':[float(temperature.min()),float(temperature.max())]},
        'temperature_saturation':'Colourbar upper extension denotes values above 1.6e-11 J^-1.'},indent=2)+'\n')


if __name__ == '__main__':
    generate() if '--generate' in sys.argv else ensure_figure()
