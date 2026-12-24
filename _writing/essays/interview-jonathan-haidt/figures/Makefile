# Build TikZ figures for the Jonathan Haidt interview (.tex -> .pdf -> .svg + .png)
SRC := $(wildcard *.tex)
PDF := $(SRC:.tex=.pdf)
SVG := $(SRC:.tex=.svg)
PNG := $(SRC:.tex=.png)

all: $(PDF) $(SVG) $(PNG)

%.pdf: %.tex
	pdflatex -interaction=nonstopmode -halt-on-error $< >/dev/null || (tail -30 $*.log; false)

%.svg: %.pdf
	pdftocairo -svg $< $@
	@python3 -c 'import re,sys; p=sys.argv[1]; t=open(p,encoding="utf-8").read(); f=lambda m: ("0" if (s:=f"{round(float(m.group(1)),2):.2f}".rstrip("0").rstrip("."))=="-0" else s); t=re.sub(r"(-?\d+\.\d{3,})",f,t); t=re.sub(r"[ \t]+"," ",t); t=re.sub(r">\s+<","><",t); open(p,"w",encoding="utf-8").write(t)' $@

%.png: %.pdf
	pdftocairo -png -r 300 -singlefile -transp $< $*

clean:
	rm -f *.aux *.log

.PHONY: all clean
