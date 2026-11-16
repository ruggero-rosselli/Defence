# Evidence for the initial narrative

These notes refer to the source revisions in [sources.lock.json](../sources.lock.json). Paths below are relative to the thesis clone unless another repository is named. This is a reading and provenance record; no new calculation was run.

## Main scientific support

| Point | Source | Qualification |
| --- | --- | --- |
| Stationary prescribed-power sensitivity problem; multiplication factor is solved | `chapters/introduction/main.tex`; `chapters/background/sections/choices.tex` | The operating constraint defines the derivative. |
| Relevant precedent and differentiated velocity | `chapters/background/sections/sensitivity/reactor_applications.tex` | The manuscript compares with Perkó's constrained criticality work and Jeong's loop and spatial work. Avoid a broad claim that coupled adjoints are new. |
| Lagrangian cancellation and per-response adjoint | `chapters/optimisation/sections/sensitivity.tex` | Explicit parameter derivatives still require derivation and implementation. |
| Neutronics compatibility, power multiplier and normalisation | `chapters/msr1D/sections/lagrangian.tex` | The isolated singular neutronics equation and the complete coupled problem have different roles. No general existence theorem for the spatial coupled adjoint is established. |
| Sixteen 1D sensitivities, all discrepancies below 0.01% | `chapters/msr1D/sections/numerical.tex`; `tables/sens_various.tex`, `tables/sens_dnps.tex`, `tables/sens_dhps.tex` within that chapter | Centred FD, with selected perturbation plateaus. Thirty-two perturbed direct calculations. Agreement at the chosen discretisation does not establish spatial convergence. |
| Core-length derivative | `chapters/msr1D/sections/numerical.tex`, subsection “Example of sensitivity calculation: core length” | Move the outlet only; hold inlet, total circuit length, exchanger and power fixed. This is a specific interface displacement. |
| Model differences between applications | `chapters/msr1D/sections/model.tex`; `chapters/benchmark_cnrs/sections/model.tex` | The loop includes decay-heat transport and prescribed velocity. The cavity solves momentum, omits separate decay-heat inventories, and uses density-only feedback and volumetric cooling. |
| Direct benchmark evidence | `chapters/benchmark_cnrs/sections/results.tex`, “Assessment” | Temperature profile discrepancies ≤0.37%; most other profile discrepancies <2%, with stated exceptions up to 3.42%. Reactivity or its change stays within 3.2 pcm of the tabulated CEA diffusion results. These are code comparisons, not exact-reference errors. |
| Spatial adjoint solution strategy | `chapters/adjoint_freefem/sections/implementation.tex` | Block Gauss–Seidel, with separate flux and precursor source solves and reusable matrices. Approximately ten coupled iterations at the demonstration point. |
| Gravity sensitivity | `chapters/adjoint_freefem/sections/results.tex`; `tables/scalars_reactivity.tex` within that chapter | Relative discrepancy 0.1238756%, rounded to 0.124%. Tests a path through momentum; no frozen-flow-versus-coupled error comparison is supplied. |
| 103 sensitivity comparisons | `chapters/adjoint_freefem/sections/results.tex` | Forward FD; normally a relative perturbation of 1e-4, with stated exceptions. One adjoint plus integrals versus 103 additional direct calculations. A wall-clock factor is not provided. |
| Maximum discrepancy 0.0582% | Same results section, caption for `fig:freefem-adjoint-fd-operators` | Applies to diffusion coefficients, total and fission cross-sections, and scattering transfers. Does not cover every parameter family. |
| Lid sensitivity discrepancy | Same results section; `tables/scalars_reactivity.tex` | 5.045%. Corner singularities are a plausible contributor, not an isolated proven cause. Other discrepancies include weak sensitivities and delayed-neutron fractions. |
| Continuous/discrete distinction and SUPG | `chapters/adjoint_freefem/sections/implementation.tex`, “Continuous and discrete adjoints” | Stabilisation follows continuous derivation. Sensitivity post-processing omits explicit parameter derivatives of SUPG terms. |
| Scope of conclusions and perspectives | `chapters/conclusions/main.tex` | Additional responses, optimisation, covariance propagation and detailed reactor-code integration remain developments or applications to pursue. |

## Candidate physical examples

The loop's power and exchanger-temperature sensitivities have negative signs, consistent with negative temperature feedback. Increasing heat transfer has a positive reactivity sensitivity. The delayed-neutron fractions reduce reactivity through transport away from the core. The delayed-heat fractions have smaller positive sensitivities because moving heat deposition outside the core reduces core temperature in this model.

These are possible explanations to choose among, rather than an instruction to include every example. In the spatial application, gravity provides the most direct manuscript-supported illustration of sensitivity through the solved flow. Power also connects the imposed operating condition to its scalar adjoint multiplier through `d(reactivity)/d(P_fis) = -P*`.

## Earlier presentation material

`GT_SELTICS_26/gt_seltics_26.tex` and `SINET_26/sinet_2026.tex` already explain inputs, state and responses, introduce the Lagrangian, and present the cavity and adjoint solution sequence. These can supply explanations and assets after the narrative is agreed. The GT presentation additionally collects neutron-data sensitivity plots in its appendix.

Their main order is sensitivity introduction, cavity/direct benchmark, then adjoint application. The 1D work appears largely as previous work in an overview. The proposed defense gives that application an explicit role in establishing and testing the constrained formulation.

The PHYSOR repository contains an earlier SINET source as well as the paper and posters. These versions should not be treated as independent evidence merely because they occur in separate repositories.

Before reusing presentation material:

- Replace “previously/currently” project-status wording with the completed thesis scope.
- Check numerical figures against the active thesis and distinguish earlier unstabilised P2 exports from the updated P1–SUPG results.
- Use the thesis's qualified treatment of remaining discrepancies and continuous/discrete derivatives.
- Check notation, units and constraints. In particular, the scalar cavity table uses dimensionless reactivity, while many plots use pcm, and the 1D tables report scaled sensitivities.
- Update personal and event metadata when authoring the defense. Existing presentation dates and professional contact addresses are historical.

## Material not adopted as results

The cavity working tree on `fisso` contains ongoing convergence and finite-difference work. It was inspected only for Git status. Its uncommitted results or methods have not been incorporated into this argument. If later calculations resolve a discrepancy, record the code revision, settings and output before updating the defense claim.

No new simulations, slide compilation or figure reproduction was needed for this narrative draft. Detailed proofs, all appendices, and excluded thesis drafts have not been exhaustively audited.

## Corrections retained from the earlier presentations

- The prompt fission source includes the factor `1 - sum(beta_i)`.
- The generic tangent-method chain rule includes explicit parameter dependence of the response.
- The adjoint coupling equation uses the signs obtained from the inherited Lagrangian. Its power contribution is a derivative of the power constraint.
- The volumetric heat-capacity input is labelled `rho c_p`, and the thermal expansion coefficient is labelled `alpha_V`.
- The scalar table uses the thesis's updated Prandtl and Schmidt finite-difference values. The Schmidt FD uses a relative step of 0.01; the ordinary nonzero-parameter step is 0.0001.
- Selected FreeFEM reactivity-sweep values follow the active thesis. The paper citation is not used to attribute unpublished updated P1-SUPG numbers.
- Earlier project-status and internship wording is replaced by the stationary thesis scope. The former CEA email address is omitted.

Main inherited field and benchmark plots preserve the GT exports and their original axes and units. The ten nuclear-data backup plots use the corresponding updated thesis figures within the inherited slide layouts, avoiding obscured legends in the earlier exports. Numerical summary claims and explicitly updated tables are also taken from the active thesis. The source of every reused figure is recorded in `assets/provenance.json`.

## Scope of the solid-fuel comparison

The opening cutaway is a generic clad fuel rod with a separate coolant. It does not specify coolant properties, dimensions, bundle geometry or boiling. It can illustrate the common separation of fuel and coolant in PWR/BWR fuel and selected oxide- or nitride-fuel fast-reactor designs. It is not a universal fuel drawing. SFR fuel can also be metallic. HTR/VHTR coated-particle fuel in graphite requires its own schematic and is not represented by the pellet-and-metal-cladding cutaway. Keep the public opening focused on solid versus dissolved, circulating fuel rather than cycling through reactor families.

Primary references checked on 16 November 2026:

- [JAEA fuel safety overview](https://www.jaea.go.jp/04/anzen/en/group/fsrg/index_e.html): pellets and metallic cladding in light-water reactors.
- [GIF sodium fast reactors](https://www.gen-4.org/generation-iv-criteria-and-technologies/sodium-fast-reactor-sfr): sodium coolant; mixed-oxide or metallic fuel.
- [GIF lead fast reactors](https://www.gen-4.org/generation-iv-criteria-and-technologies/lead-fast-reactors-lfr): lead/lead-bismuth coolant; MOX or nitride fuel; fuel pins and cladding.
- [GIF very high temperature reactors](https://www.gen-4.org/generation-iv-criteria-and-technologies/very-high-temperature-reactor-vhtr): TRISO fuel with helium cooling.

## Opening power-plant schematic

The authored Python sketch is an illustrative pressurised-water plant: primary water transfers heat through a steam generator to a separate steam/water circuit, a turbine drives an electrical generator, and exhaust steam condenses before water returns. The condenser rejects heat to cooling. Pumps and auxiliary systems are omitted at this introductory level. This is an example of using reactor heat for electricity generation, not a layout claimed for every reactor type. Functional reference: [NRC, Pressurized Water Reactors](https://www.nrc.gov/reactors/power/pwrs).
