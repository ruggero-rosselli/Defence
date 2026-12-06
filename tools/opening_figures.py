"""Editable opening schematics, exported as vector PDFs with Latin Modern text.

Coordinates and canvas dimensions are in centimetres. Change labels and positions
here, then run `python tools/opening_figures.py`. The deck build also checks these
figures. Unchanged, committed PDFs can be used without installing Matplotlib.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
from physics_palette import PHYSICS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'authored' / 'opening'
NAMES = ('fission.pdf', 'npp-schematic.pdf', 'fuel-circuit.pdf', 'solid-fuel.pdf',
         'solid-fuel-muted.pdf', 'liquid-fuel.pdf', 'liquid-fuel-muted.pdf',
         'coupled-physics.pdf')
RED, BLUE, INK = '#e3001a', '#3d4a82', '#262626'
PALETTE = {'fuel_tint': '#fff1f3', 'fuel_fragments': '#f9cdd2', 'cool_tint': '#f3f4f9', 'outline': '#777777', 'coolant': '#edf5fb', 'cladding': '#bfc5cc', 'pellet': '#676b73', 'pellet_outline': '#41464e'}


def source_hash():
    # Canonical newlines keep the committed figure cache portable across checkouts.
    inputs = [Path(__file__), ROOT / 'tools/physics_palette.py', ROOT / 'requirements-figures.txt', ROOT / 'defensefonts.sty']
    content = ''.join(p.read_text(encoding='utf-8') for p in inputs)
    return hashlib.sha256((content + json.dumps(PHYSICS, sort_keys=True)).encode('utf-8')).hexdigest()


def ensure_figures(force=False):
    manifest = OUT / 'build.json'
    if not force and manifest.exists():
        record = json.loads(manifest.read_text(encoding='utf-8'))
        if record.get('source_sha256') == source_hash() and all(
            (OUT / name).exists() and hashlib.sha256((OUT / name).read_bytes()).hexdigest()
            == record.get('outputs', {}).get(name) for name in NAMES
        ):
            print('Opening figures: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    str(Path(__file__).resolve()), '--generate'], cwd=ROOT, check=True)


def generate(only_fuel=False):
    from copy import copy
    # Matplotlib runs LaTeX in a temporary directory; expose the shared font policy.
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, PathPatch, FancyBboxPatch, Polygon
    from matplotlib.path import Path as MplPath

    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}',
        'font.family': 'serif', 'font.serif': ['Latin Modern Roman'],
        'font.size': 9, 'text.color': INK, 'text.usetex': True,
        'savefig.transparent': True,
    })
    OUT.mkdir(parents=True, exist_ok=True)

    def canvas(width, height):
        fig = plt.figure(figsize=(width / 2.54, height / 2.54))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(0, height))
        ax.set_aspect('equal')
        ax.axis('off')
        return fig, ax

    def text(ax, x, y, label, **kwargs):
        ax.text(x, y, label, ha='center', va='center', **kwargs)

    def arrow(ax, start, end, colour=BLUE, width=1.1):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
                                    mutation_scale=9, linewidth=width,
                                    color=colour, shrinkA=0, shrinkB=0))

    def save(fig, name, close=True):
        fig.savefig(OUT / name, backend='pgf')
        if close:
            plt.close(fig)

    if not only_fuel:
        # A single fission, followed by the possibility of further fissions.
        fig, ax = canvas(7.2, 3.9)
        ax.add_patch(Circle((1.9, 2.05), .68, edgecolor=RED, facecolor=PALETTE['fuel_tint'], lw=1.2))
        text(ax, 1.9, 2.05, 'Uranium\n235')
        ax.add_patch(Circle((.35, 2.05), .055, color=BLUE))
        arrow(ax, (.43, 2.05), (1.19, 2.05))
        text(ax, .65, 1.57, 'Neutron')
        arrow(ax, (2.64, 2.05), (3.12, 2.05), colour=INK)
        for x, y, radius in [(3.58, 2.38, .30), (3.72, 1.58, .24)]:
            ax.add_patch(Circle((x, y), radius, edgecolor=RED, facecolor=PALETTE['fuel_fragments'], lw=1))
        text(ax, 3.58, 3.16, 'Smaller\nnuclei')
        for start, end in [((3.95, 2.46), (4.95, 2.75)),
                           ((4.00, 2.03), (5.25, 2.05)),
                           ((4.00, 1.60), (4.85, 1.23))]:
            arrow(ax, start, end)
            ax.add_patch(Circle(end, .055, color=BLUE))
        text(ax, 5.55, 3.16, 'Neutrons', color=BLUE)
        arrow(ax, (4.85, 1.09), (4.85, .77))
        text(ax, 4.85, .37, 'Can cause\nfurther fissions')
        save(fig, 'fission.pdf')

        # Illustrative PWR plant: separate primary water and steam/water circuits.
        # Functional layout checked against the NRC educational PWR schematic.
        fig, ax = canvas(6.9, 4.3)

        def line(points, colour, width=1.3):
            ax.plot(*zip(*points), color=colour, lw=width,
                    solid_capstyle='round', solid_joinstyle='round')

        # Primary circuit between the reactor vessel and the steam generator.
        line([(1.25, 2.45), (2.1, 2.45)], RED)
        line([(2.1, 1.55), (1.25, 1.55)], BLUE)
        arrow(ax, (1.55, 2.45), (1.92, 2.45), RED)
        arrow(ax, (1.92, 1.55), (1.55, 1.55), BLUE)
        ax.add_patch(FancyBboxPatch((.30, 1.30), .95, 1.45,
                                   boxstyle='round,pad=0,rounding_size=0.22',
                                   facecolor=PALETTE['fuel_tint'], edgecolor=INK, lw=1.0))
        for x in [.55, .76, .97]:
            line([(x, 1.60), (x, 2.35)], RED, 2.3)
        text(ax, .78, .98, 'Reactor', fontsize=9)

        ax.add_patch(FancyBboxPatch((2.1, 1.30), .65, 1.65,
                                   boxstyle='round,pad=0,rounding_size=0.18',
                                   facecolor=PALETTE['cool_tint'], edgecolor=INK, lw=1.0))
        # A small coil indicates heat exchange, without joining the fluids.
        line([(2.10, 2.45), (2.48, 2.45), (2.32, 2.23),
              (2.48, 2.00), (2.32, 1.78), (2.48, 1.55), (2.10, 1.55)], RED, 1.0)
        text(ax, 2.40, 3.69, 'Steam\ngenerator', fontsize=9)

        # Steam drives the turbine, which drives the electrical generator.
        line([(2.42, 2.95), (2.42, 3.10), (3.70, 3.10)], RED)
        arrow(ax, (3.02, 3.10), (3.48, 3.10), RED)
        ax.add_patch(Polygon([(3.70, 3.32), (4.45, 3.56),
                              (4.45, 2.64), (3.70, 2.88)],
                             facecolor=PALETTE['cool_tint'], edgecolor=INK, lw=1))
        text(ax, 3.94, 4.02, 'Turbine', fontsize=8.5)
        line([(4.45, 3.10), (5.02, 3.10)], INK, 1.8)
        ax.add_patch(Circle((5.37, 3.10), .35, facecolor='white', edgecolor=INK, lw=1))
        text(ax, 5.37, 3.10, r'\textbf{G}', fontsize=9)
        text(ax, 5.45, 4.02, 'Generator', fontsize=8.5)
        arrow(ax, (5.75, 3.10), (6.55, 3.10), BLUE, 1.4)
        text(ax, 6.05, 2.60, 'Electricity', color=BLUE, fontsize=9)

        # Exhaust steam condenses; feedwater returns to the steam generator.
        line([(4.12, 2.74), (4.12, 1.50)], RED)
        arrow(ax, (4.12, 2.30), (4.12, 1.83), RED)
        ax.add_patch(Rectangle((3.47, .67), 1.30, .83,
                               facecolor=PALETTE['cool_tint'], edgecolor=INK, lw=1))
        line([(3.62, 1.09), (4.62, 1.09)], BLUE, 1)
        text(ax, 4.12, .26, 'Condenser', fontsize=9)
        line([(3.47, .92), (2.42, .92), (2.42, 1.30)], BLUE)
        arrow(ax, (3.16, .92), (2.73, .92), BLUE)
        arrow(ax, (4.90, 1.09), (6.12, 1.09), INK, 1.1)
        text(ax, 5.88, .63, 'Cooling', fontsize=9)
        save(fig, 'npp-schematic.pdf')

        # Functional circulating-fuel circuit. Heat transfer is a separate grey arrow.
        fig, ax = canvas(12.0, 4.3)
        def pipe(vertices, codes, colour):
            ax.add_patch(PathPatch(MplPath(vertices, codes), fill=False,
                                   edgecolor=colour, lw=2.5, capstyle='round'))
        M, L, Q = MplPath.MOVETO, MplPath.LINETO, MplPath.CURVE3
        pipe([(2, 2), (2, 3.1), (2, 3.35), (2.25, 3.35),
              (7.45, 3.35), (7.7, 3.35), (7.7, 3.1), (7.7, 2)],
             [M, L, Q, Q, L, Q, Q, L], RED)
        pipe([(7.7, 2), (7.7, .9), (7.7, .65), (7.45, .65),
              (2.25, .65), (2, .65), (2, .9), (2, 2)],
             [M, L, Q, Q, L, Q, Q, L], BLUE)
        for x, width, title, label, colour in [
            (2, 3.20, 'Core', 'Fission heats the salt', PALETTE['fuel_tint']),
            (7.7, 3.30, 'Heat exchanger', 'Heat leaves the fuel', PALETTE['cool_tint'])
        ]:
            ax.add_patch(Rectangle((x - width/2, 1.48), width, 1.04,
                                   edgecolor=PALETTE['outline'], facecolor=colour, lw=.8))
            text(ax, x, 2.19, r'\textbf{' + title + '}', fontsize=10)
            text(ax, x, 1.78, label, fontsize=9)
        arrow(ax, (4.5, 3.35), (5.1, 3.35), RED, 1.3)
        arrow(ax, (6.6, .65), (6.0, .65), BLUE, 1.3)
        ax.add_patch(Circle((4.8, .65), .24, edgecolor=BLUE, facecolor='white', lw=1))
        arrow(ax, (4.94, .65), (4.66, .65), BLUE, 1)
        text(ax, 4.8, .15, 'Pump')
        text(ax, 4.8, 3.86, 'Hot fuel salt', color=RED, fontsize=10)
        text(ax, 7.4, .18, 'Cooled fuel salt', color=BLUE, fontsize=10)
        arrow(ax, (9.43, 2), (9.95, 2), INK, 1.2)
        text(ax, 10.9, 2, 'Heat to a\nseparate\ncircuit', fontsize=9.5)
        save(fig, 'fuel-circuit.pdf')

    # Longitudinal cutaway of a clad fuel rod beside flowing fuel salt.
    # This is an illustrative fuel arrangement, not a dimensioned reactor design.
    fig, ax = canvas(14.2, 4.3)
    ax.add_patch(Rectangle((.55, .65), 5.65, 2.90,
                           facecolor=PALETTE['coolant'], edgecolor='none'))
    # The metal sleeve surrounds a stack of separate ceramic pellets.
    ax.add_patch(Rectangle((2.50, .65), 1.10, 2.90,
                           facecolor=PALETTE['cladding'], edgecolor=PALETTE['outline'], lw=.8))
    ax.add_patch(Rectangle((2.64, .65), .82, 2.90,
                           facecolor='white', edgecolor='none'))
    for y in [.70, 1.40, 2.10, 2.80]:
        ax.add_patch(FancyBboxPatch((2.68, y), .74, .62,
                                   boxstyle='round,pad=0,rounding_size=0.06',
                                   facecolor=PALETTE['pellet'], edgecolor=PALETTE['pellet_outline'], lw=.7))
    for x in [1.25, 5.50]:
        arrow(ax, (x, 1.0), (x, 3.12), BLUE, 1.6)
    # Heat passes from the solid fuel through the cladding to the coolant.
    arrow(ax, (2.84, 1.75), (1.87, 1.75), RED, 1.2)
    arrow(ax, (3.27, 1.75), (4.27, 1.75), RED, 1.2)
    text(ax, 1.30, 3.96, 'Coolant flow', color=BLUE, fontsize=11)
    text(ax, 4.65, 3.96, 'Cladding', fontsize=11)
    ax.plot([4.13, 3.56, 3.56], [3.80, 3.80, 3.25], color=INK, lw=.7)
    text(ax, 3.05, .20, 'Solid fuel pellets', fontsize=11)

    # Fuel is distributed throughout the flowing liquid rather than in pellets.
    ax.add_patch(Rectangle((8.15, .65), 5.30, 2.90,
                           facecolor=PALETTE['fuel_tint'], edgecolor='none'))
    for x in [8.15, 13.45]:
        ax.plot([x, x], [.65, 3.55], color=PALETTE['outline'], lw=1.0)
    for x, y in [(8.70, 1.05), (9.40, 1.55), (8.90, 2.45),
                 (9.60, 3.10), (11.65, 1.05), (12.50, 1.75),
                 (11.75, 2.55), (12.85, 3.15), (9.85, 2.15), (12.95, 1.05)]:
        ax.add_patch(Circle((x, y), .045, facecolor=RED, edgecolor='none'))
    arrow(ax, (10.80, 1.0), (10.80, 3.12), RED, 1.6)
    text(ax, 10.80, 3.96, 'Fuel flow', color=RED, fontsize=11)
    text(ax, 10.80, .20, 'Dissolved fuel', fontsize=11)
    # Separate panels keep each caption aligned with its own diagram in Beamer.
    fig.set_size_inches(7.1 / 2.54, 4.3 / 2.54)
    for name, left in [('solid-fuel', 0), ('liquid-fuel', 7.1)]:
        ax.set_xlim(left, left + 7.1)
        save(fig, name + '.pdf', close=False)
        veil = ax.add_patch(Rectangle((left, 0), 7.1, 4.3, facecolor='white',
                                      edgecolor='none', alpha=.82, zorder=100))
        save(fig, name + '-muted.pdf', close=False)
        veil.remove()
    plt.close(fig)


    if not only_fuel:
        # The opening groups delayed-neutron and decay-heat inventories together.
        fig = plt.figure(figsize=(14.3 / 2.54, 6.1 / 2.54))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 14.3), ylim=(-1.1, 5))
        ax.axis('off')
        from matplotlib.patches import FancyBboxPatch
        for x, y, label, tint in [
            (2.7, 3.9, 'Neutronics', PHYSICS['neutronics']),
            (11.4, 3.9, 'Fission products', PHYSICS['decay_heat']),
            (2.7, 0, 'Energy balance', PHYSICS['energy']),
            (11.4, 0, 'Fluid mechanics', PHYSICS['flow']),
        ]:
            panel = FancyBboxPatch((x - 1.65, y - .46), 3.3, .92,
                                       boxstyle='round,pad=.02,rounding_size=.08',
                                       facecolor=tint, edgecolor=BLUE, lw=1)
            ax.add_patch(panel)
            if label == 'Fission products':
                panel.set_facecolor(PHYSICS['dnp'])
                lower = Rectangle((x-1.67, y-.48), 3.34, .48,
                                  facecolor=PHYSICS['decay_heat'], edgecolor='none')
                lower.set_clip_path(panel)
                ax.add_patch(lower)
                border = copy(panel)
                border.set_facecolor('none')
                ax.add_patch(border)
            ax.text(x, y, label, ha='center', va='center', fontsize=12)

        def coupling(start, end, label, position, rotation=0):
            ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
                                       mutation_scale=10, color=INK, lw=1.1))
            ax.text(*position, label, ha='center', va='center',
                    fontsize=10, rotation=rotation,
                    bbox=dict(facecolor='white', edgecolor='none', pad=2))

        coupling((4.4, 4.12), (9.7, 4.12), 'Fission', (7.05, 4.40))
        coupling((9.7, 3.67), (4.4, 3.67), 'Delayed neutrons', (7.05, 3.38))
        coupling((2.1, 3.4), (2.1, .49), 'Prompt heat', (1.05, 1.95), 90)
        coupling((3.3, .49), (3.3, 3.4), 'Thermal feedback', (4.05, 1.95), 90)
        coupling((10.5, 3.4), (4.4, .49), 'Decay heat', (7.25, 2.1))
        coupling((4.4, .22), (9.7, .22), 'Buoyancy', (7.05, .52))
        coupling((9.7, -.22), (4.4, -.22), 'Heat advection', (7.05, -.56))
        coupling((11.4, .49), (11.4, 3.4), 'Transport', (12.2, 1.95), 90)
        save(fig, 'coupled-physics.pdf')

    record = {'source_sha256': source_hash(), 'matplotlib': mpl.__version__,
              'tex_engine': 'pdflatex', 'font': 'Latin Modern Roman; 10 pt text design below 11 pt',
              'outputs': {name: hashlib.sha256((OUT / name).read_bytes()).hexdigest()
                          for name in NAMES}}
    (OUT / 'build.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(f'Opening figures: generated {4 if only_fuel else len(NAMES)} vector PDFs', flush=True)


if __name__ == '__main__':
    if '--generate' in sys.argv or '--fuel-only' in sys.argv:
        generate(only_fuel='--fuel-only' in sys.argv)
    else:
        ensure_figures(force='--force' in sys.argv)
