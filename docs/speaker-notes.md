# Speaking notes for draft v0.3

The deck retains GT SELTICS slides and their progressive reveals. These notes are preparation material, hidden from the audience PDF.

Working pacing: introduction 11 minutes, 1D application 10 minutes, direct cavity model 13 minutes, spatial adjoint 18 minutes, conclusion 5 minutes. This is a 57-minute planning allocation, subject to rehearsal. The first four scientific slides allocate exactly 5 minutes to the public-facing explanation (75 + 90 + 70 + 65 seconds). The two coupling slides then take about 2 minutes, leaving 4 minutes for sensitivity methods and the thesis objectives. Roadmaps update at every subsection and are outside those speaking allocations. Backup slides are outside the main allocation.

## Renewed interest in molten salt reactors

75 seconds. Nuclear fission supplies heat, which can produce electricity or serve industrial processes. Introduce molten salt reactors as a family of reactor concepts rather than a single design. Explain that molten means liquid at operating temperature. The Oak Ridge experiment shows that circulating fuel has an experimental history. Research returned in the 2000s through Generation IV, with interest in high-temperature heat, low pressure and fuel use. Actinides are heavy elements such as uranium and plutonium. These are motivations, not demonstrated benefits of every design. Sources: thesis background, context/architectures.tex and context/fast_spectrum.tex, citing Rosenthal (2010), IAEA (2023) and Tiberga (2020).

## Circulating liquid fuel

90 seconds. Define fission as splitting a heavy nucleus, releasing heat and neutrons that can sustain further fissions. In the liquid-fuel designs considered here the fissile material is dissolved in the salt. Follow the circuit slowly: fission heats the liquid in the core, the moving salt carries the heat to an exchanger, heat crosses to a separate circuit, and the cooled fuel returns. The pump sets circulation. The heat can ultimately supply electricity or industrial processes. Fuel salt and secondary fluid remain separate. This is a functional schematic, not the geometry of a particular reactor. Salt-cooled solid-fuel concepts also exist but are outside the thesis scope. Source: thesis introduction and background, fuel_circuit.tex.

## The Molten Salt Fast Reactor

70 seconds. Connect the simple loop to the reference MSFR: the core is the central common volume and the pumps and heat exchangers are arranged around it. Fast means that the neutron population is not deliberately slowed by a moderator such as graphite. Only explain enough to identify this reactor family. The open cavity permits spatial circulation and mixing, so heat and neutron sources need not be uniform. The thesis develops methods motivated by this configuration and tests them in simpler models. Do not present the 1D loop or the square cavity as a full MSFR simulation. Source: thesis background, context/fast_spectrum.tex and figures/background/msfr_iaea_source.md.

## Development challenges

65 seconds. The four opening slides total five minutes. Describe corrosion as the hot salt attacking structural materials, requiring compatible alloys and control of salt chemistry. Moving radioactive fuel also changes maintenance and handling. Historical moderated experiments do not demonstrate a large fast cavity. Calculations therefore help develop and compare designs, alongside the experimental work still needed. This is the transition to the thesis: what must a model include when the fuel itself moves? Source: thesis background, context/advantages_challenges.tex, and thesis introduction.

## Heat, temperature and fuel motion

60 seconds. First explain heat generation. Temperature changes alter the nuclear coefficients, through density and, where represented, Doppler effects. Then follow the thermal-hydraulic pair: hotter salt can drive buoyancy, and motion redistributes heat. These paths form feedback, so a change in heat removal affects more than the temperature alone. The sketch identifies coupling paths, not their relative strength or sign. The 1D application later prescribes the velocity, whereas the cavity solves the momentum balance. Sources: thesis introduction, coupled-physics description and modelling scope.

## Radioactive products move with the fuel

60 seconds. A precursor is a radioactive product that later decays. A small part of the neutron source comes from delayed decays, and radioactive decays also release heat. The fuel can carry these products away from their production sites before they decay. A delayed neutron emitted outside the core does not contribute in the same way as one emitted inside. This makes circulation relevant to the neutron balance, even in a stationary calculation. The 1D application includes separate delayed-neutron and decay-heat inventories. The cavity retains its benchmark assumption of local heat deposition, so it has no separate decay-heat inventory. Sources: thesis introduction and coupled-physics model.

## Sensitivity Analysis

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity analysis methods

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Overview of the PhD Work

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## 1D circulating-fuel model

The loop is the first implementation of the coupled constrained sensitivity problem. The MSFR-based data define a simplified model rather than a resolved reactor. Source: thesis, 1D model.

## 1D model: neutronics and precursors

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## 1D model: decay heat and temperature

The loop includes transported decay heat. H is active in the exchanger, fission in the core. The simple temperature law is the one used in this numerical application. Source: thesis msr1D model and numerical application.

## Lagrangian formulation of the loop adjoint

Explain the cancellation of the induced state variation, with the explicit parameter derivative evaluated at fixed direct and adjoint solutions. The power multiplier enforces compatibility of the singular neutronics source problem. The spatial application later expands the same construction using the original GT slides.

## 1D results: heat and precursor transport

Use the original large paired-plot layout. Point out delayed heating outside the core and the short-lived versus long-lived precursor profiles. Figures are reused from the active thesis reference calculation.

## 1D results: coupled adjoint solution

The 1D source iteration uses an eigenvalue shift. Distinguish this from the flux-precursor splitting in the later FreeFEM application. A homogeneous adjoint eigenmode initialises the iteration. Source: thesis numerical application.

## 1D results: reactivity sensitivities

Core length means moving only the outlet while inlet, total loop length, exchanger and power are held fixed. The comparison verifies sensitivities at the chosen mesh, not spatial convergence. Negative power and exchanger-temperature sensitivities reflect negative temperature feedback. Source: active thesis tables. Transition to a model that solves the velocity response.

## The FreeFEM Code

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## CNRS Benchmark Description

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Neutronics Model Equations

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Thermal Hydraulics Model Equations

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Variational Formulation of the Problem

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## FreeFEM implementation

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Overview of the benchmark results

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Overview of the benchmark results

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Overview of the benchmark results

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## The Lagrangian Functional

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Adjoint Equations

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity Calculation

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Adjoint Solution Scheme

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Results: Six-Groups Adjoint Fluxes

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Results: Eight-Groups Adjoint DNPs

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Results: Adjoint Thermal Hydraulics

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Results: Sensitivities to Scalar Parameters

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Results: sensitivities through the flow

Gravity provides evidence for the differentiated flow path. No paired frozen-flow error measurement is claimed. Lid discrepancies also persist in refined uncoupled tests. Both results come from the thesis scalar table and results discussion.

## Assessment of the coupled sensitivities

The 0.0582 percent bound applies only to the listed operator-data families. The continuous/discrete distinction does not by itself explain the remaining differences. There is no measured wall-clock speedup in the manuscript. Source: thesis adjoint results.

## Conclusion and perspectives

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Relevant publications

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Closing page

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Diffusion coefficients

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Total cross-sections

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Scattering transfers

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Fission cross-sections

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Prompt neutron spectrum

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Delayed neutron spectrum

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Neutron yield

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Fission energy

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Delayed-neutron fractions

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

## Sensitivity: Delayed-neutron decay constants

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.
