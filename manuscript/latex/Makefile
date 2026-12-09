# Build Elsevier Q1 LaTeX Manuscript (ba-routing-review)

TEX = pdflatex -interaction=nonstopmode -halt-on-error
BIB = bibtex

all: main.pdf

main.pdf: main.tex sections/*.tex ../../references/review_bibliography.bib
	$(TEX) main.tex
	$(BIB) main
	$(TEX) main.tex
	$(TEX) main.tex
	$(TEX) main.tex
	$(TEX) main.tex

clean:
	rm -f *.aux *.bbl *.blg *.fdb_latexmk *.fls *.log *.out *.spl *.toc sections/*.aux

.PHONY: all clean
