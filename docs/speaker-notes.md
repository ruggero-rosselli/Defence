# Speaking notes for draft v0.2

The deck retains GT SELTICS slides and their progressive reveals. These notes are preparation material, hidden from the audience PDF.

Working pacing: introduction 7 minutes, 1D application 10 minutes, direct cavity model 13 minutes, spatial adjoint 18 minutes, conclusion 5 minutes. This is a 53-minute planning allocation, subject to rehearsal. Contents pages mark each section transition. Backup slides are outside that allocation.

## Circulating liquid fuel

Introduce the circulating liquid-fuel architecture, then explain why transporting the fuel also transports neutron and heat sources. Source: thesis introduction and figures/background/fuel_circuit.pdf.

## Molten Salt Reactors

Retained from GT SELTICS. Follow the existing equations, plots and overlay sequence. See reuse-map.json for the source frame and draft-v0.2.md for numerical corrections.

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
