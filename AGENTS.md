# Defense project conventions

- Use British English throughout the presentation and speaking notes: modelling, behaviour, analyse, normalise, stabilise, and dates such as 7 December 2026. Preserve official names and exact publication titles.
- Use the shared latexindent configuration in `.latexindent.yaml`. `python tools/build.py` formats changed authored TeX files before compiling. VS Code also formats LaTeX on save.
- Keep the single current PDF at `output/pdf/defense.pdf`. Render and visually inspect affected slides after layout changes.
- Automatically use the git-checkpoint skill and a lighter agent to commit and push substantial, coherent changes after validation. Batch minor visual experiments rather than checkpointing every tweak. Honour explicit requests to keep a particular experiment local.
