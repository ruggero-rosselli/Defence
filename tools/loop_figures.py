"""Build the loop schematics and verification plot with the defence fonts."""
import json
import os
from pathlib import Path

from opening_figures import BLUE, INK, PALETTE, RED

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/authored/loop'


def generate():
    os.environ['TEXINPUTS'] = ROOT.as_posix() + os.pathsep + os.environ.get('TEXINPUTS', '')
    import matplotlib as mpl
    mpl.use('pgf')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    mpl.rcParams.update({
        'pgf.texsystem': 'pdflatex', 'pgf.rcfonts': False, 'text.usetex': True,
        'pgf.preamble': r'\usepackage[T1]{fontenc}\usepackage{defensefonts}\usepackage{amsmath}',
        'font.family': 'serif', 'font.size': 10, 'text.color': INK,
    })
    OUT.mkdir(parents=True, exist_ok=True)

    def canvas(height=3.9):
        figure = plt.figure(figsize=(14/2.54, height/2.54))
        axis = figure.add_axes([0, 0, 1, 1], xlim=(0, 14), ylim=(0, height))
        axis.axis('off')
        return figure, axis

    def label(axis, x, y, value, **kwargs):
        axis.text(x, y, value, ha='center', va='center', **kwargs)

    def box(axis, x, y, title, detail, colour, fill, width=3):
        axis.add_patch(FancyBboxPatch((x-width/2, y-.41), width, .82,
                       boxstyle='round,pad=.03,rounding_size=.08',
                       ec=colour, fc=fill, lw=.8))
        label(axis, x, y+.15, title)
        label(axis, x, y-.19, detail, fontsize=9)

    def arrow(axis, start, end, colour=INK, connection='arc3'):
        axis.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
                       connectionstyle=connection, mutation_scale=9,
                       color=colour, lw=.85, shrinkA=0, shrinkB=0))

    def save(figure, name):
        figure.savefig(OUT / f'{name}.pdf')
        plt.close(figure)

    figure, axis = canvas()
    heat = '#f4ebda'
    energy = '#f6e9e7'
    box(axis, 7, 3.3, 'Neutronics', r'$\phi,\ c,\ k_{\mathrm{eff}}$', BLUE, PALETTE['cool_tint'])
    box(axis, 3.15, .62, 'Decay heat', r'$d_i$', INK, heat)
    box(axis, 10.85, .62, 'Energy balance', r'$T$', RED, energy)
    arrow(axis, (5.75, 2.85), (3.55, 1.11))
    arrow(axis, (7.55, 2.84), (10.1, 1.11))
    arrow(axis, (4.72, .62), (9.28, .62))
    arrow(axis, (12.0, 1.09), (8.56, 3.34), RED, 'arc3,rad=.25')
    label(axis, 3.35, 2.4, 'Precursor production')
    label(axis, 7.8, 1.85, 'Prompt heat')
    label(axis, 7, .93, 'Delayed heating')
    label(axis, 11.5, 3.25, 'Temperature feedback', color=RED)
    save(figure, 'coupling')

    figure, axis = canvas(2.9)
    box(axis, 2, 1.95, 'Energy balance', r'Update $T^*$', RED, energy)
    box(axis, 7, 1.95, 'Decay heat', r'Find $d^*$ and $P^*$', INK, heat)
    box(axis, 12, 1.95, 'Neutronics', r'Shifted solve for $\varphi^*$', BLUE, PALETTE['cool_tint'])
    arrow(axis, (3.57, 1.95), (5.43, 1.95))
    arrow(axis, (8.57, 1.95), (10.43, 1.95))
    axis.plot([12, 12, 2], [1.5, .38, .38], color=BLUE, lw=.85)
    arrow(axis, (2, .38), (2, 1.48), BLUE)
    label(axis, 7, .71, 'Normalise and repeat', color=BLUE)
    save(figure, 'adjoint-sweep')

    study = [json.loads(line) for line in (OUT/'reference-probe.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    profiles = study[-1]['direct_profiles']
    figure, axis = plt.subplots(figsize=(14/2.54, 4.0/2.54), layout='constrained')
    for lo, hi, tint, name in [(25, 325, PALETTE['cool_tint'], 'Core'), (375, 575, heat, 'Exchanger')]:
        axis.axvspan(lo, hi, color=tint)
        axis.text((lo+hi)/2, .95, name, transform=axis.get_xaxis_transform(),
                  ha='center', va='top', fontsize=9)
    axis.plot(profiles['x_cm'], profiles['temperature_K'], color=RED, lw=1.4)
    axis.margins(x=0, y=.21)
    axis.set(xlabel='Distance along the loop (cm)', ylabel='Fuel temperature (K)')
    axis.spines[['top', 'right']].set_visible(False)
    save(figure, 'temperature')

    figure, axis = plt.subplots(figsize=(14/2.54, 4.0/2.54), layout='constrained')
    for row, colour, style in zip(study[2:5], (INK, BLUE, RED), ('--', '-', '-.')):
        updates = row['max_relative_updates']
        axis.semilogy(range(1, len(updates)+1), updates, ls=style, color=colour,
                      label=rf"$\varepsilon={row['shift']:g}$")
    axis.axhline(1e-13, ls=':', color=INK, lw=.7)
    axis.set(xlabel='Coupled sweep', ylabel='Max. rel. field update')
    axis.legend(frameon=False, fontsize=8)
    axis.grid(alpha=.18)
    axis.spines[['top', 'right']].set_visible(False)
    save(figure, 'shift-study')

    figure, axis = canvas(2.8)
    for y, end, name in [(2.0, 6.1, 'Reference'), (.75, 7.55, 'Perturbed')]:
        axis.add_patch(Rectangle((2.6, y-.18), 10.6, .36, fc='#eeeeee', ec='none'))
        axis.add_patch(Rectangle((3.15, y-.18), end-3.15, .36, fc=PALETTE['cool_tint'], ec=BLUE, lw=.8))
        axis.add_patch(Rectangle((10.1, y-.18), 2, .36, fc=heat, ec=INK, lw=.8))
        label(axis, 1.28, y, name)
    axis.add_patch(Rectangle((6.1, .57), 1.45, .36, fc=RED, ec='none', alpha=.25))
    label(axis, 4.55, 2.44, 'Core')
    label(axis, 11.1, 2.44, 'Exchanger')
    arrow(axis, (6.1, 1.3), (7.55, 1.3), RED)
    label(axis, 6.83, 1.6, r'$\delta\ell_{\mathrm{core}}$', color=RED)
    save(figure, 'outlet')

    source = ROOT.parent/'adjoint-msr-thesis/figures/msr1D/data/sensitivity_comparison_20261006.json'
    rows = json.loads(source.read_text(encoding='utf-8'))['rows']
    figure, axis = plt.subplots(figsize=(14/2.54, 3.95/2.54), layout='constrained')
    families = [('Global inputs', [row for row in rows if not row['parameter'].startswith('beta_')]),
                ('Delayed neutrons', [row for row in rows if row['parameter'].startswith('beta_') and not row['parameter'].startswith('beta_heat_')]),
                ('Decay heat', [row for row in rows if row['parameter'].startswith('beta_heat_')])]
    for i, (_, group) in enumerate(families):
        offsets = [(j-(len(group)-1)/2)*.058 for j in range(len(group))]
        for offset, row in zip(offsets, group):
            core = row['parameter'] == 'core_length'
            axis.scatter(i + offset, row['relative_gap_percent'], s=23, color=RED if core else BLUE)
            if core:
                axis.annotate('Core length', (i+offset, row['relative_gap_percent']),
                              xytext=(11, 0), textcoords='offset points', va='center', color=RED, fontsize=8)
    axis.axhline(.01, color=INK, lw=.7, ls='--')
    axis.set(yscale='log', ylim=(3e-6, .027), xlim=(-.45, 2.45),
             ylabel=r'Relative difference (\%)', xticks=range(len(families)),
             xticklabels=[label for label, _ in families])
    axis.grid(axis='y', alpha=.18)
    axis.spines[['top', 'right']].set_visible(False)
    save(figure, 'verification')


if __name__ == '__main__':
    generate()
