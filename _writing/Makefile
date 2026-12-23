# Writing pipeline for praz314159.github.io
#
# Common commands (run from _writing/, or with `make -C _writing ...`):
#   make figures ESSAY=nist-pqc     Build TikZ figures (.tex -> .pdf -> .svg + .png)
#   make preview ESSAY=nist-pqc     Build standalone local preview in .preview/<slug>/
#   make serve   ESSAY=nist-pqc     Live-reload preview server at http://localhost:8000
#   make publish ESSAY=nist-pqc     Compile essay into ../_posts/ and copy assets to ../assets/writing/<slug>/
#   make publish-all                Publish every essay with `published: true` in its front matter
#   make serve-site                 Build and serve the full site preview at http://127.0.0.1:4000

ESSAY ?= nist-pqc
PORT  ?= 8000
SITE_PORT ?= 4000

SITE_DIR    := ..
ESSAY_DIR   := essays/$(ESSAY)
FIG_DIR     := $(ESSAY_DIR)/figures
MEDIA_DIR   := $(ESSAY_DIR)/media
SCRIPT_DIR  := $(ESSAY_DIR)/scripts
PREVIEW_DIR := .preview/$(ESSAY)
ASSET_DIR   := $(SITE_DIR)/assets/writing/$(ESSAY)

.PHONY: help figures preview serve publish publish-all build-site serve-site

help:
	@echo "Targets:"
	@echo "  make figures ESSAY=<slug>   Compile TikZ figures for an essay"
	@echo "  make preview ESSAY=<slug>   Build local preview HTML"
	@echo "  make serve   ESSAY=<slug>   Serve local preview with live reload (PORT=8000)"
	@echo "  make publish ESSAY=<slug>   Compile essay into ../_posts/ and ../assets/writing/<slug>/"
	@echo "  make publish-all            Publish all essays marked 'published: true'"
	@echo "  make serve-site             Build and preview the full site at http://127.0.0.1:4000"

tools/node_modules: tools/package.json
	npm install --prefix tools --silent && touch $@

figures:
	@if [ -f "$(FIG_DIR)/Makefile" ]; then \
		$(MAKE) -C "$(FIG_DIR)"; \
	fi

preview: tools/node_modules
	@mkdir -p "$(PREVIEW_DIR)/figures" "$(PREVIEW_DIR)/media"
	@if ls "$(FIG_DIR)"/*.svg >/dev/null 2>&1; then \
		for f in "$(FIG_DIR)"/*.svg; do \
			case "$$(basename "$$f")" in arrow-options.svg|worlds-citadel.svg) continue;; esac; \
			cp "$$f" "$(PREVIEW_DIR)/figures/"; \
		done; \
	fi
	@if ls "$(MEDIA_DIR)"/* >/dev/null 2>&1; then \
		cp "$(MEDIA_DIR)"/* "$(PREVIEW_DIR)/media/"; \
	fi
	@if ls "$(SCRIPT_DIR)"/*.js >/dev/null 2>&1; then \
		cp "$(SCRIPT_DIR)"/*.js "$(PREVIEW_DIR)/"; \
	fi
	pandoc macros.md "$(ESSAY_DIR)/essay.md" \
		--from markdown --to html5 \
		--template tools/preview-template.html \
		--math-method=mathjax --wrap=none \
		| node tools/render-math.mjs \
		| node tools/size-figures.mjs "$(FIG_DIR)" \
		| node tools/sidenotes.mjs \
		> "$(PREVIEW_DIR)/index.html.tmp" && mv "$(PREVIEW_DIR)/index.html.tmp" "$(PREVIEW_DIR)/index.html"

serve: preview
	python3 tools/serve.py "$(ESSAY)" "$(PORT)"

publish: tools/node_modules figures
	@DATE=$$(sed -n 's/^date:[[:space:]]*\([0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]\).*/\1/p' "$(ESSAY_DIR)/essay.md" | head -n 1); \
	if [ -z "$$DATE" ]; then \
		echo "Error: $(ESSAY_DIR)/essay.md must have a 'date: YYYY-MM-DD' front-matter field to publish." >&2; \
		exit 1; \
	fi; \
	SLUG=$$(sed -n 's/^slug:[[:space:]]*\([^[:space:]]*\).*/\1/p' "$(ESSAY_DIR)/essay.md" | head -n 1); \
	if [ -z "$$SLUG" ]; then SLUG="$(ESSAY)"; fi; \
	mkdir -p "$(SITE_DIR)/_posts"; \
	if ls "$(FIG_DIR)"/*.svg >/dev/null 2>&1; then \
		mkdir -p "$(ASSET_DIR)"; \
		for f in "$(FIG_DIR)"/*.svg; do \
			case "$$(basename "$$f")" in arrow-options.svg|worlds-citadel.svg) continue;; esac; \
			cp "$$f" "$(ASSET_DIR)/"; \
		done; \
	fi; \
	if ls "$(MEDIA_DIR)"/* >/dev/null 2>&1; then \
		mkdir -p "$(ASSET_DIR)"; \
		cp "$(MEDIA_DIR)"/* "$(ASSET_DIR)/"; \
	fi; \
	if ls "$(SCRIPT_DIR)"/*.js >/dev/null 2>&1; then \
		mkdir -p "$(ASSET_DIR)"; \
		cp "$(SCRIPT_DIR)"/*.js "$(ASSET_DIR)/"; \
	fi; \
	OUT="$(SITE_DIR)/_posts/$$DATE-$$SLUG.html"; \
	rm -f "$(SITE_DIR)/_posts/"*"-$$SLUG.html"; \
	pandoc macros.md "$(ESSAY_DIR)/essay.md" \
		--from markdown --to html5 \
		--template tools/post-template.html \
		--metadata "slug=$$SLUG" \
		--math-method=mathjax --wrap=none \
		| node tools/render-math.mjs \
		| node tools/size-figures.mjs "$(FIG_DIR)" --prefix "/assets/writing/$(ESSAY)/" \
		| node tools/sidenotes.mjs \
		> "$$OUT.tmp" && mv "$$OUT.tmp" "$$OUT"; \
	echo "Published $$OUT"

publish-all:
	@for dir in essays/*/; do \
		slug=$$(basename "$$dir"); \
		if grep -qE '^published:[[:space:]]*true([[:space:]]*$$|#)' "$$dir/essay.md" 2>/dev/null; then \
			$(MAKE) publish ESSAY="$$slug"; \
		fi; \
	done

build-site:
	python3 tools/preview_site.py

serve-site:
	python3 tools/preview_site.py --serve "$(SITE_PORT)"
