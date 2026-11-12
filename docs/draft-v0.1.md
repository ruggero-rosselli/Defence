# Slide draft v0.1

Prepared on 13 November 2026 from the agreed narrative and the source revisions in `sources.lock.json`.

The presentation is in English, following the earlier talks. Its audience-facing text demonstrates reactivity sensitivities only. Power-peaking and maximum-temperature sensitivities remain perspectives until new results are supplied and checked. The end of the presentation is isolated in `slides/06-conclusion.tex`, so those results can be added there later.

## Material reused

The CEA theme and `graphics/` directory are copied from `beamercea` at revision `9c749778e0c4ddbd8392aaae2e4391d00f680685`. Local fixes preserve package-level `@` command names, close the optional-subtitle conditional before the author metadata, remove stray semicolons after low-level PGF text commands, and use current Beamer's native appendix counters to separate main and backup numbering. The layout, branding and fonts are preserved. The upstream repository is untouched and its README is retained in this directory. The title date follows the thesis cover metadata: 7 December 2026.

Figures are copied from the active thesis and recorded individually with SHA-256 hashes in `assets/provenance.json`. The input/state/response explanation, Lagrangian construction, cavity specification and partitioned solution sequence adapt material from the GT SELTICS and SINET talks. Numerical plots and tabulated results follow the updated thesis rather than earlier presentation exports.

The short tables are editable LaTeX. Values transcribed from the thesis are rounded for display. Scalar cavity values are converted from dimensionless reactivity to pcm by multiplication by 100000. Scaled derivatives and dimensional derivatives are labelled separately.

## Build and review

Run `python tools/build.py` from any directory. The build uses XeLaTeX and the upstream theme's font selection (Poppins when installed, otherwise Arial). Two passes establish numbering. The PDF and its checksum are written to `output/pdf/`.

The source is self-contained: building the slides does not require sibling source clones or access to `fisso`. The optional provenance-refresh script requires the original thesis clone and verifies reused figures against it.

Speaking notes are embedded in the Beamer source, with a reading copy in `speaker-notes.md`. They explain transitions, physical interpretation, numerical qualifications and approximate pacing. They are hidden in the audience PDF.

This is a draft for scientific and presentation review. Rehearsal is still needed to measure speaking time and decide where to shorten the argument.
