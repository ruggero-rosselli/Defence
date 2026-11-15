# PhD defense

Preparation of Ruggero Rosselli's 45–60 minute doctoral defense on adjoint sensitivity methods for coupled molten-salt-reactor models.

The current draft uses GT SELTICS as its presentation base, with a five-minute general introduction drawn from the thesis, a dedicated 1D section and updating contents pages at every subsection transition.

- [Review PDF](output/pdf/defense.pdf)
- [Slide source](defense.tex) and the section files under `slides/`
- [Talk script](docs/talk-script.md): the spoken argument, developed before the accompanying slides.
- [Slide-specific speaking cues](docs/speaker-notes.md)
- [Draft provenance and build information](docs/draft-v0.3.md)
- [Slide reuse map](docs/reuse-map.json)

- [Proposed narrative](docs/narrative.md): message, logical progression, timing and omissions.
- [Evidence and source notes](docs/evidence.md): supporting results, numerical qualifications and reuse decisions.
- [Repository inventory](docs/sources.md): what belongs locally and what stays on `fisso`.
- [Source revisions](sources.lock.json): exact Git revisions used for this first reading.

## Workspace

```text
Documents/
  Projects/
    PhD/
      Defense/                     # This repository
      adjoint-msr-thesis/
      beamercea/
      GT_SELTICS_26/
      PHYSOR_2026/
      SINET_26/
```

The source clones retain their own histories and remotes. They are not nested repositories or submodules of `Defense`. The defense repository will contain its own authored material and the source assets actually used, with their provenance recorded.

The CEA Beamer structure comes from `beamercea`. The English draft retains the original progressive reveals and ten backup slides. Its five sections cover the introduction, 1D loop, spatial direct model, spatial adjoint and conclusion. It targets approximately 57 minutes before questions, subject to rehearsal. Additional response sensitivities can be incorporated near the end when results are available.

## Build the slides

The title, subtitle, author, date and venue (`\defenseplace`) are set in `defense.tex`. The cover layout and full jury list are in `slides/titlepage.tex`, following the English title and jury membership recorded in the thesis's `frontmatter/covers/metadata.tex`. The cover retains the CEA theme's background and original CEA/ISAS logo placement. The square IPP emblem sits beside CEA/ISAS at the top, at the same 24 mm height. It is a vector-preserving extraction from the official IP Paris print artwork; source and crop details are in `graphics/branding/provenance.json`. The title spans the available width, with the jury below in two compact columns and shortened affiliations. The presentation labels Grégoire Allaire as thesis director and Maria-Adela Puscas, Cyril Patricot and François Madiot as supervisors. The CEA theme itself has no dedicated venue field.

The single current PDF is `output/pdf/defense.pdf`. Every build updates that file. Earlier draft PDFs remain in Git history.

From the repository root, run:

```powershell
python tools/build.py
```

The build wrapper first runs `latexindent` on changed authored TeX sources, using the shared two-space configuration in `.latexindent.yaml`. VS Code uses the same configuration and formats LaTeX on save. Run `python tools/format_tex.py` to format changed sources separately, or pass specific source paths. Formatter logs stay in `build/format/`. British English is the project convention, saved in `AGENTS.md`.

The versioned `latexmkrc` selects pdfLaTeX, enables SyncTeX and lets latexmk run Biber and repeat LaTeX until references and the contents converge. Auxiliary files go to `build/latex/`. The PDF and SyncTeX file go to `output/pdf/`. The wrapper also refreshes `SHA256SUMS` and `build-info.json`. Requirements: Python 3 and a TeX installation providing latexmk, latexindent, pdfLaTeX and Biber (tested with TeX Live 2026).

In VS Code, open this repository folder, then `defense.tex`. Use **LaTeX Workshop: Build LaTeX project** (`Ctrl+Alt+B`). The workspace recipe **Defense (project latexmk recipe)** runs the same Python entry point. **View LaTeX PDF** (`Ctrl+Alt+V`) opens the stable PDF in an editor tab and supports SyncTeX. The extension is recommended in `.vscode/extensions.json`.

The underlying command is `latexmk -norc -r latexmkrc defense.tex`. `-norc` excludes machine-specific rc files. Running that directly builds the same PDF but does not refresh the wrapper's checksum/build metadata. The sibling source clones are not needed to compile. Git tracks source and recipe revisions, so PDF filenames no longer need version numbers.

Calculation repositories stay on `fisso`. Changes in working calculation trees do not automatically become defense results: results used in the talk must be identified and checked separately.

## Source checkout

On another machine, clone the five repositories as siblings of `Defense`. Use the clone URLs in `sources.lock.json`. The local paths are relative to the directory containing the lock file. The lock records the revisions used for the initial narrative; later source updates should be recorded when they affect the argument or results.
