# Slide draft v0.2

Prepared on 13 November 2026. This version uses `GT_SELTICS_26/gt_seltics_26.tex` as the presentation base, rather than reconstructing its explanations in a different layout.

## Sequence and navigation

The five sections are Introduction, 1D circulating-fuel model, CNRS benchmark in FreeFEM, Adjoint method application, and Conclusion. A contents page appears at the start of each section, highlights the current section and keeps the remaining sequence visible. The entries come from Beamer's section commands, so edits to the section structure update the contents automatically. These navigation pages do not increment the content-slide counter.

The original input/state/response diagram, progressive equation reveals, variational formulation, coupling diagram, benchmark comparisons, adjoint solution scheme, field galleries, sensitivity table, publications and closing layout are retained. `reuse-map.json` identifies the inherited source frames. The title and institutional metadata are adapted to the defense. The original appendix is retained with shorter titles and constrained figure dimensions.

A brief circulating-fuel introduction and seven 1D slides are added using the thesis's circuit diagram, equations, fields, convergence plot and sensitivity tables. The original method comparison is separated from the input/state/response diagram to keep both readable. The additional spatial assessment uses the thesis's gravity and lid sensitivities and numerical qualifications. New power-peaking or maximum-temperature results remain outside the current claims and can be added before the conclusion.

## Scientific corrections to inherited material

- The prompt fission source includes the factor `1 - sum(beta_i)`.
- The generic tangent-method chain rule includes explicit parameter dependence of the response.
- The adjoint coupling equation uses the signs obtained from the inherited Lagrangian. Its power contribution is a derivative of the power constraint.
- The volumetric heat-capacity input is labelled `rho c_p`, and the thermal expansion coefficient is labelled `alpha_V`.
- The scalar table uses the thesis's updated Prandtl and Schmidt finite-difference values. The Schmidt FD uses a relative step of 0.01; the ordinary nonzero-parameter step is 0.0001.
- Selected FreeFEM reactivity-sweep values follow the active thesis. The paper citation is not used to attribute unpublished updated P1-SUPG numbers.
- Earlier project-status and internship wording is replaced by the stationary thesis scope. The former CEA email address is omitted.

Main inherited field and benchmark plots preserve the GT exports and their original axes and units. The ten nuclear-data backup plots use the corresponding updated thesis figures within the inherited slide layouts, avoiding obscured legends in the earlier exports. Numerical summary claims and explicitly updated tables are also taken from the active thesis. The source of every reused figure is recorded in `assets/provenance.json`.

## Build

Run `python tools/build.py`. This version uses pdfLaTeX, matching the original presentation, followed by Biber and two further LaTeX passes. The PDF is `output/pdf/phd-defense-draft-v0.2.pdf`. The earlier v0.1 PDF is retained as a versioned draft.

The corrected CEA Beamer theme remains the structure. The IP Paris logo comes from the GT repository. Source repositories and calculation work on `fisso` remain untouched.
