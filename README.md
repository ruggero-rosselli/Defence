# PhD defense

Preparation of Ruggero Rosselli's 45–60 minute doctoral defense on adjoint sensitivity methods for coupled molten-salt-reactor models.

The current draft uses GT SELTICS as its presentation base, with a five-minute general introduction drawn from the thesis, a dedicated 1D section and updating contents pages at every subsection transition.

- [Review PDF](output/pdf/phd-defense-draft-v0.3.pdf)
- [Slide source](defense.tex) and the section files under `slides/`
- [Speaking notes](docs/speaker-notes.md)
- [Draft provenance and build information](docs/draft-v0.3.md)
- [Slide reuse map](docs/reuse-map.json)

- [Proposed narrative](docs/narrative.md): message, logical progression, timing and omissions.
- [Evidence and source notes](docs/evidence.md): supporting results, numerical qualifications and reuse decisions.
- [Repository inventory](docs/sources.md): what belongs locally and what stays on `fisso`.
- [Source revisions](sources.lock.json): exact Git revisions used for this first reading.

## Workspace

```text
Documents/
  Defense/                         # This repository
  Defense-sources/                 # Independent source clones
    adjoint-msr-thesis/
    beamercea/
    GT_SELTICS_26/
    SINET_26/
    PHYSOR_2026/
```

The source clones retain their own histories and remotes. They are not nested repositories or submodules of `Defense`. The defense repository will contain its own authored material and the source assets actually used, with their provenance recorded.

The CEA Beamer structure comes from `beamercea`. The English draft retains the original progressive reveals and ten backup slides. Its five sections cover the introduction, 1D loop, spatial direct model, spatial adjoint and conclusion. It targets approximately 57 minutes before questions, subject to rehearsal. Additional response sensitivities can be incorporated near the end when results are available.

## Build the slides

Run `python tools/build.py`. pdfLaTeX and Biber produce a self-contained PDF under `output/pdf/`, alongside `SHA256SUMS`. The sibling source clones are not needed to build the deck. Earlier PDFs remain available as versioned drafts.

Calculation repositories stay on `fisso`. Changes in working calculation trees do not automatically become defense results: results used in the talk must be identified and checked separately.

## Source checkout

On another machine, create a sibling `Defense-sources` directory and clone the five repositories listed in `sources.lock.json` from `https://github.com/ruggero-rosselli/<repository>.git`. The lock records the revisions used for the initial narrative; later source updates should be recorded when they affect the argument or results.
