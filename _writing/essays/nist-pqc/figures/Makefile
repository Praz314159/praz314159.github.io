# Build each figure: .tex -> .pdf -> .svg + .png
SRC := $(wildcard *.tex)
PDF := $(SRC:.tex=.pdf)
SVG := $(SRC:.tex=.svg)
PNG := $(SRC:.tex=.png)

all: $(PDF) $(SVG) $(PNG)

%.pdf: %.tex
	pdflatex -interaction=nonstopmode -halt-on-error $< >/dev/null || (tail -30 $*.log; false)

%.svg: %.pdf
	pdftocairo -svg $< $@

%.png: %.pdf
	pdftocairo -png -r 300 -singlefile -transp $< $*

clean:
	rm -f *.aux *.log

.PHONY: all clean
