# Project build configuration. Ignore user/system rc files when invoking this.
$pdf_mode = 1;
$out_dir = 'output/pdf';
$aux_dir = 'build/latex';
$emulate_aux = 1;
$pdflatex = 'pdflatex -synctex=1 -interaction=nonstopmode -halt-on-error -file-line-error %O %S';
# latexmk detects biblatex and runs Biber and further TeX passes as required.
$max_repeat = 8;
