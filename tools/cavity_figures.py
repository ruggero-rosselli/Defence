"""Vector figures for the coupled cavity application."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from opening_figures import BLUE, INK, RED, ROOT
from physics_palette import PHYSICS

OUT = ROOT / 'assets/authored/cavity'
STAGES = ('thermal', 'flux', 'precursors', 'normalise')
NAMES = ('discrepancies', 'lid', 'lid-profile', *(f'split-{stage}' for stage in STAGES))
LID_STUDY = OUT / 'lid-study.json'


def source_hash():
    sources = (Path(__file__), ROOT / 'tools/opening_figures.py',
               ROOT / 'defensefonts.sty', ROOT / 'tools/physics_palette.py', ROOT / 'requirements-figures.txt', LID_STUDY)
    return hashlib.sha256(''.join(path.read_text(encoding='utf-8')
                                  for path in sources).encode() + json.dumps(PHYSICS, sort_keys=True).encode()).hexdigest()


def ensure_figures():
    manifest = OUT / 'build.json'
    if manifest.exists():
        record = json.loads(manifest.read_text(encoding='utf-8'))
        if record['source_sha256'] == source_hash() and all(
            (OUT / f'{name}.pdf').exists() and
            hashlib.sha256((OUT / f'{name}.pdf').read_bytes()).hexdigest()
            == record['outputs'].get(name) for name in NAMES
        ):
            print('Cavity figures: up to date', flush=True)
            return
    python = ROOT / '.venv' / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    subprocess.run([str(python) if python.exists() else sys.executable,
                    __file__], cwd=ROOT, check=True)


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
    from matplotlib.ticker import FixedLocator, LogFormatterMathtext, LogLocator, NullFormatter

    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}',
        'font.family': 'serif', 'font.serif': ['Latin Modern Roman'],
        'font.size': 10, 'text.color': INK, 'text.usetex': True,
        'savefig.transparent': True,
    })
    pale_blue, pale_green, pale_gold = '#e7eff5', '#e6efe8', '#f5eddd'
    muted = '#7b7d86'
    OUT.mkdir(parents=True, exist_ok=True)

    def canvas(width, height):
        fig = plt.figure(figsize=(width / 2.54, height / 2.54))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(0, height))
        ax.set_aspect('equal')
        ax.axis('off')
        return fig, ax

    def arrow(ax, start, end, colour=BLUE):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
                                    mutation_scale=10, linewidth=1.3, color=colour,
                                    shrinkA=0, shrinkB=0))

    def save(fig, name):
        fig.savefig(OUT / f'{name}.pdf')
        plt.close(fig)

    blocks = (
        ('Flow and heat', r'$u^{*,n+1},\,p^{*,n+1},\,T^{*,n+1}$' + '\n' + r'update $P^*$', PHYSICS['flow']),
        ('Neutron fluxes', r'$\phi^{*,n+1}$', PHYSICS['neutronics']),
        ('DNPs', r'$c^{*,n+1}$', PHYSICS['dnp']),
        ('Normalise', r'$\phi^{*,n+1},\,c^{*,n+1}$', '#f1f1f1'),
    )
    for step, stage in enumerate(STAGES):
        fig, ax = canvas(15, 4.15)
        for index, (title, fields, tint) in enumerate(blocks):
            x = .22 + index * 3.83
            active = index == step
            colour = BLUE if active else muted
            block = FancyBboxPatch((x, 1.35), 3.04, 1.52,
                                        boxstyle='round,pad=0.07,rounding_size=0.09',
                                        edgecolor=colour, facecolor=tint if index <= step else '#fafafa',
                                        linewidth=1.55 if active else .65)
            ax.add_patch(block)
            if index == 0:
                # This solve contains both flow and energy; retain both identities.
                energy_half = Rectangle((x+1.52, 1.28), 1.59, 1.66,
                                        fc=PHYSICS['energy'], ec='none')
                energy_half.set_clip_path(block)
                ax.add_patch(energy_half)
            ax.text(x + 1.52, 2.48, title, ha='center', va='center',
                    fontweight='bold', color=INK if index <= step else muted)
            ax.text(x + 1.52, 1.89, fields, ha='center', va='center',
                    color=INK if index <= step else muted, fontsize=9)
            if index < 3:
                arrow(ax, (x + 3.16, 2.10), (x + 3.71, 2.10),
                      BLUE if index < step else '#bbbbbf')
        if step >= 1:
            ax.text(5.57, 3.98, r'Current $c^{*,n}$', color=BLUE,
                    ha='center', va='top')
            arrow(ax, (5.57, 3.55), (5.57, 2.99))
        if step == 3:
            ax.plot([13.23, 13.23, 1.74], [1.2, .46, .46], color=BLUE, lw=1.1)
            arrow(ax, (1.74, .46), (1.74, 1.2))
            ax.text(7.49, .15, 'Next iteration', ha='center', va='center', color=BLUE)
        save(fig, f'split-{stage}')

    fig, ax = canvas(6.25, 5.75)
    ax.add_patch(Rectangle((1.06, .64), 4.04, 4.04, fc=pale_blue, ec=INK, lw=1.15))
    ax.plot([1.06, 5.10], [4.68, 4.68], color=RED, lw=2.15, solid_capstyle='butt')
    arrow(ax, (1.39, 5.03), (4.78, 5.03), RED)
    ax.text(3.08, 5.47, r'$u_{\mathrm{lid}}e_1$', ha='center', va='center', color=RED)
    for x in (1.06, 5.10):
        ax.plot(x, 4.68, 'o', ms=7, mfc='white', mec=RED, mew=1.4, zorder=5)
    ax.text(.85, 2.65, r'$u=0$', ha='center', va='center', rotation=90)
    ax.text(5.30, 2.65, r'$u=0$', ha='center', va='center', rotation=270)
    ax.text(3.08, .25, r'$u=0$', ha='center', va='center')
    arrow(ax, (3.08, 2.93), (3.08, 4.53))
    ax.text(3.28, 3.41, r'$n$', color=BLUE, va='center')
    save(fig, 'lid')

    study = json.loads(LID_STUDY.read_text(encoding='utf-8'))
    width = study['lid_length_m']
    amplitude = study['nominal_peak_speed_mps']
    ramp_width = width * next(case['ramp_fraction_per_side'] for case in study['cases']
                             if case['profile'] == 'smooth')
    x = np.linspace(0, width, 601)
    s = np.clip(np.minimum(x, width - x) / ramp_width, 0, 1)
    speed = amplitude * s**3 * (10 - 15*s + 6*s**2)
    fig = plt.figure(figsize=(6.7 / 2.54, 5.3 / 2.54))
    ax = fig.add_axes([.22, .22, .74, .71])
    ax.plot(x, speed, color=BLUE, lw=1.7, label='Tapered')
    ax.hlines(amplitude, 0, width, color=RED, linestyles='--', lw=1.1, label='Sharp')
    ax.set(xlim=(0, width), ylim=(-.015, .6), xticks=(0, .5, 1, 1.5, 2),
           yticks=(0, .25, .5), xlabel=r'Position along lid (m)',
           ylabel=r'Lid speed (m/s)')
    ax.grid(color='#d4d7df', linewidth=.45)
    ax.set_axisbelow(True)
    ax.legend(loc='lower center', frameon=False, fontsize=8.5)
    save(fig, 'lid-profile')

    # Chapter 5 family maxima and individual discrepancies, in percent.
    nuclear = [
        ('Neutron diffusion', 0.000775, BLUE),
        ('Total cross-sections', 0.0582, BLUE),
        ('Fission cross-sections', 0.00308, BLUE),
        ('Scattering transfers', 0.0508, BLUE),
        (r'Precursor decay $\lambda_i$', 9.13, BLUE),
        (r'Delayed fractions $\beta_i$', 2.16, BLUE),
    ]
    scalars = [
        (r'Fission power $P_{\mathrm{fis}}$', 7.39578e-5, INK),
        (r'Thermal expansion $\alpha_V$', 1.73166e-5, INK),
        (r'Cooling $\gamma$', 0.0122029, INK),
        (r'Heat capacity $\rho c_p$', 0.0331011, INK),
        (r'Gravity $g$', 0.1238756, BLUE),
        (r'Viscosity $\nu$', 0.262013, INK),
        (r'Prandtl $\mathrm{Pr}$', 1.12913, INK),
        (r'Schmidt $\mathrm{Sc}$', 5.27117, INK),
        (r'Lid speed $u_{\mathrm{lid}}$', 5.04504, RED),
    ]
    fig = plt.figure(figsize=(14.5 / 2.54, 5.1 / 2.54))
    for left, title, rows in ((.22, 'Nuclear data', nuclear), (.70, 'Scalar inputs', scalars)):
        ax = fig.add_axes([left, .20, .28, .69])
        ax.set_title(title, fontsize=10.5, pad=6)
        ax.set_xscale('log')
        ax.set_xlim(1e-5, 50)
        ax.set_ylim(len(rows) - .5, -.5)
        ax.set_yticks(range(len(rows)), labels=[label for label, _, _ in rows])
        ax.tick_params(axis='y', length=0, pad=5, labelsize=8.5)
        ax.tick_params(axis='x', labelsize=8)
        ax.xaxis.set_major_locator(FixedLocator([1e-5, 1e-3, 1e-1, 10]))
        ax.xaxis.set_major_formatter(LogFormatterMathtext(base=10))
        ax.xaxis.set_minor_locator(LogLocator(base=10, subs=(1,)))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.grid(axis='x', which='major', color='#d4d7df')
        ax.set_axisbelow(True)
        for spine in ('left', 'right', 'top'):
            ax.spines[spine].set_visible(False)
        for row, (_, value, colour) in enumerate(rows):
            ax.plot(value, row, 'o', ms=4.2, color=colour)
            if value < 0.001:
                mantissa, exponent = f'{value:.2e}'.split('e')
                label = r'$%s\times10^{%d}$' % (mantissa, int(exponent))
            else:
                label = f'{value:.3g}'
            ax.annotate(label, (value, row), xytext=(4, 0),
                        textcoords='offset points', va='center', color=colour, fontsize=7.7)
    fig.text(.60, .035, r'Relative difference from finite differences (\%)',
             ha='center', fontsize=9)
    save(fig, 'discrepancies')

    (OUT / 'build.json').write_text(json.dumps({
        'source_sha256': source_hash(),
        'outputs': {name: hashlib.sha256((OUT / f'{name}.pdf').read_bytes()).hexdigest()
                    for name in NAMES},
    }, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    generate()
