# Slide draft v0.3

This revision expands the introduction and adds subsection navigation. The scientific content after the introduction is unchanged from v0.2.

The first four scientific slides form a five-minute explanation for a general audience:

- Renewed interest: historical MSRE experience, Generation IV research since the 2000s, and the motivations for molten salt reactors (75 seconds).
- Circulating liquid fuel: fuel dissolved in molten salt, fission heat, transport to an exchanger and return to the core (90 seconds).
- The MSFR: a common fuel cavity and surrounding pumps and heat exchangers (70 seconds).
- Development challenges: materials, radioactive equipment and the role of coupled calculations (65 seconds).

Two further slides explain heat/temperature/flow feedback and transported radioactive products before the existing sensitivity diagram, method comparison and thesis overview. The introduction totals approximately 11 minutes. The full talk has a provisional 57-minute speaking allocation, to be tested in rehearsal.

The public explanation follows the active thesis introduction and `chapters/background/sections/context/`: `architectures.tex`, `fast_spectrum.tex`, `advantages_challenges.tex` and `modelling_scope.tex`. The historical photo is from Rosenthal's ORNL report, as recorded in the thesis. The MSFR image is Figure 107 from IAEA TRS 489, credited to E. Merle / LPSC. Reused images remain unmodified, with hashes and source revisions in `assets/provenance.json`.

The circuit is an editable TikZ adaptation of the thesis's `figures/background/fuel_circuit.tex`. It separates the hot and cooled fuel paths by colour, labels the main equipment and distinguishes heat transfer to the secondary circuit from fuel circulation. Its second use adds precursor transport to the same physical circuit. The feedback diagram explains coupling paths without assigning their relative strength or feedback sign. Speaking notes distinguish the prescribed-flow 1D model from the solved-flow cavity and the different decay-heat treatments.

Every main section now has subsections. A contents slide appears at each subsection transition, showing the five sections and expanding the current section. The current subsection is highlighted. There are no duplicate section/subsection roadmaps at the same transition. Beamer generates the hierarchy and links from the section commands. Roadmaps and backups do not increment the main slide count.

Run `python tools/build.py` to create `output/pdf/phd-defense-draft-v0.3.pdf`. Earlier drafts remain available. Run `python tools/review_pdf.py` for private rendered review images.
