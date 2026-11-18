"""Build the loop schematics and verification plot with the defence fonts."""
import json
from math import log10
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
    from matplotlib.ticker import FuncFormatter, LogFormatterMathtext, LogLocator, MultipleLocator, NullFormatter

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

    def log_grid(axis):
        def label_alternate_decades(value, _):
            exponent = round(log10(value))
            return rf'$10^{{{exponent}}}$' if exponent % 2 == 0 else ''

        axis.yaxis.set_major_locator(LogLocator(base=10, numticks=100))
        axis.yaxis.set_major_formatter(FuncFormatter(label_alternate_decades))
        axis.yaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10), numticks=100))
        axis.yaxis.set_minor_formatter(NullFormatter())
        axis.tick_params(axis='y', which='major', length=4)
        axis.tick_params(axis='y', which='minor', length=2, width=.45)
        axis.grid(axis='y', which='major', linewidth=.65, alpha=.28)
        axis.grid(axis='y', which='minor', linewidth=.30, alpha=.14)

    figure, axis = canvas(5.65)
    heat = '#f4ebda'
    energy = '#f6e9e7'
    box(axis, 6.05, 4.85, 'Neutronics', r'$\phi,\ c,\ k_{\mathrm{eff}}$', BLUE, PALETTE['cool_tint'], width=3.5)
    box(axis, 2.05, .83, 'Decay heat', r'$d_i$', INK, heat, width=3.5)
    box(axis, 11.95, .83, 'Energy balance', r'$T$', RED, energy, width=3.5)
    arrow(axis, (5.12, 4.39), (2.28, 1.31))
    arrow(axis, (6.63, 4.39), (11.0, 1.31))
    arrow(axis, (3.88, .83), (10.12, .83))
    arrow(axis, (12.85, 1.31), (7.89, 4.65), connection='arc3,rad=.25')
    label(axis, 2.25, 3.35, 'Precursor production\n' r'$\beta_i^h p_{\mathrm{fis}}$')
    label(axis, 6.95, 2.9, 'Prompt heat\n' r'$\bigl(1-\sum\nolimits_i\beta_i^h\bigr)p_{\mathrm{fis}}$')
    label(axis, 7, .41, r'Delayed heating \quad $\sum\nolimits_i\lambda_i^h d_i$')
    label(axis, 10.97, 4.97, 'Temperature feedback\n'
          r'$\Sigma^g_r(T)=\Sigma^g_r(T_{\mathrm{ref}})\bigl[1-\alpha_V(T-T_{\mathrm{ref}})\bigr]$')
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
    data_dir = ROOT.parent/'adjoint-msr-thesis/figures/msr1D/data'
    parameters = json.loads((data_dir/'direct_updates_20261005.json').read_text(encoding='utf-8'))['parameters']
    direct = json.loads((OUT/'direct-convergence.json').read_text(encoding='utf-8-sig'))
    assert direct['direct_id'] == study[0]['direct_id']
    figure = plt.figure(figsize=(14/2.54, 6.55/2.54), layout='constrained')
    layout = figure.add_gridspec(2, 2, width_ratios=(1.23, 1))
    temperature = figure.add_subplot(layout[0, 0])
    precursors = figure.add_subplot(layout[1, 0], sharex=temperature)
    convergence = figure.add_subplot(layout[0, 1])
    residual = figure.add_subplot(layout[1, 1], sharex=convergence)
    for axis in (temperature, precursors):
        axis.axvspan(*profiles['core_cm'], color=PALETTE['cool_tint'])
        axis.axvspan(*profiles['exchanger_cm'], color=heat)
        axis.margins(x=0)
    for region, name in [('core_cm', 'Core'), ('exchanger_cm', 'Exchanger')]:
        temperature.text(sum(profiles[region])/2, .04, name, transform=temperature.get_xaxis_transform(),
                         ha='center', va='bottom', fontsize=8)
    temperature.plot(profiles['x_cm'], profiles['temperature_K'], color=RED, lw=1.4)
    temperature.margins(y=.26)
    temperature.set_title('Fuel temperature (K)', loc='left', fontsize=10)
    temperature.tick_params(labelbottom=False, bottom=False)
    for group, colour, style, name, label_height in [
        (1, BLUE, '-', 'Group 1: long-lived', 2.58),
        (6, INK, '--', 'Group 6: short-lived', 1.85),
    ]:
        decay_rate = parameters['lambda_d'][group-1]
        activity = [decay_rate*value/1e9 for value in profiles[f'precursor_{group}_cm3']]
        precursors.plot(profiles['x_cm'], activity, color=colour,
                        ls=style, lw=1.2)
        precursors.text(589, label_height, name, ha='right', fontsize=7.5, color=colour)
    precursors.set_title(r'Delayed-neutron emission $\lambda_i c_i$', loc='left', fontsize=10)
    precursors.set(xlabel='Distance along the loop (cm)', ylabel=r'$10^9\,\mathrm{cm}^{-3}\,\mathrm{s}^{-1}$',
                   ylim=(0, 4.85), yticks=[0, 2, 4], xticks=range(0, 601, 100))
    iterations = direct['iteration']
    convergence.semilogy(iterations[1:], direct['relative_change'][1:], color=BLUE, lw=1.3, marker='o', ms=3)
    convergence.axhline(direct['tolerance'], color=INK, ls=':', lw=.8)
    convergence.text(1.1, 1.8*direct['tolerance'], 'Stopping tolerance', fontsize=8)
    convergence.set_title('Relative field update', loc='left', fontsize=10)
    convergence.tick_params(labelbottom=False, bottom=False)
    residual.semilogy(iterations, direct['residual_norm'], color=RED, lw=1.3, marker='o', ms=3)
    residual.set_title('Scaled coupled residual', loc='left', fontsize=10)
    residual.set(xlabel='Coupled iteration', xticks=iterations)
    for axis in (convergence, residual):
        log_grid(axis)
    for axis in (temperature, precursors, convergence, residual):
        axis.spines[['top', 'right']].set_visible(False)
    save(figure, 'temperature')

    figure, (updates_axis, residual_axis) = plt.subplots(1, 2, figsize=(14/2.54, 6.4/2.54),
                                                        layout='constrained')
    for row, colour, style, marker in zip(study[2:5], (INK, BLUE, RED), ('--', '-', '-.'), ('s', 'o', '^')):
        updates = row['max_relative_updates']
        iterations = range(1, len(updates)+1)
        updates_axis.semilogy(iterations, updates, ls=style, color=colour, marker=marker, ms=2.9,
                             label=rf"$\varepsilon={row['shift']:g}$")
        residual_axis.semilogy(iterations, row['residual_history'], ls=style, color=colour, marker=marker, ms=2.9)
    updates_axis.axhline(1e-13, ls=':', color=INK, lw=.7)
    updates_axis.text(12, 1.8e-13, r'Tolerance $10^{-13}$', fontsize=8)
    updates_axis.set_title('Maximum relative field update', loc='left', fontsize=10)
    residual_axis.set_title('Scaled coupled residual', loc='left', fontsize=10)
    updates_axis.legend(frameon=False, fontsize=8)
    for axis in (updates_axis, residual_axis):
        axis.set(xlabel='Coupled iteration', xlim=(.5, 31), xticks=range(5, 31, 5))
        axis.xaxis.set_minor_locator(MultipleLocator(1))
        axis.tick_params(axis='x', which='minor', length=2)
        axis.grid(axis='x', which='minor', linewidth=.30, alpha=.14)
        log_grid(axis)
        axis.spines[['top', 'right']].set_visible(False)
    save(figure, 'shift-study')

    fixed = json.loads((OUT/'fixed-budget-adjoint-summary.json').read_text(encoding='utf-8-sig'))
    assert fixed['settings']['direct_id'] == direct['direct_id']
    shifts = [row['shift'] for row in fixed['summary']]
    crossing = [row['target_crossings']['1e-12']['sustained'][0] for row in fixed['summary']]
    tails = [row['tail_residual_pooled'] for row in fixed['summary']]
    median = [tail['median'] for tail in tails]
    spread = [[mid-tail['q1'] for mid, tail in zip(median, tails)],
              [tail['q3']-mid for mid, tail in zip(median, tails)]]
    figure, (speed, floor) = plt.subplots(1, 2, figsize=(14/2.54, 5.60/2.54), layout='constrained')
    speed.plot(shifts, crossing, color=BLUE, marker='o', ms=4, lw=1.2)
    speed.set_title(r'Iterations to stay below $10^{-12}$', loc='left', fontsize=10)
    floor.errorbar(shifts, median, yerr=spread, color=RED, marker='o', ms=4,
                   lw=1.2, capsize=2.5)
    floor.set_title('Scaled residual floor', loc='left', fontsize=10)
    for axis in (speed, floor):
        axis.set(xscale='log', yscale='log', xlabel=r'Eigenvalue shift $\varepsilon$',
                 xticks=[1e-6, 1e-4, 1e-2, 1])
        axis.xaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10), numticks=100))
        axis.xaxis.set_minor_formatter(NullFormatter())
        axis.grid(axis='y', which='major', alpha=.20)
        axis.spines[['top', 'right']].set_visible(False)
    speed.set(ylim=(3, 145), yticks=[4, 10, 30, 100], yticklabels=['4', '10', '30', '100'])
    speed.yaxis.set_minor_formatter(NullFormatter())
    floor.set_ylim(1e-14, 1.1e-12)
    log_grid(floor)
    floor.yaxis.set_major_formatter(LogFormatterMathtext())
    save(figure, 'shift-floor')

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

    source = data_dir/'sensitivity_comparison_20261006.json'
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
