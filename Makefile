PDF := AndreaRutledge.pdf

.PHONY: pdf public unseal version ats-check check-public setup clean
# Full CV if private/ (encrypted submodule) is present, public variant otherwise.
# Decrypts private/ first; fails rather than silently building the public variant
# when the submodule is present but this machine has no key.
pdf: unseal version
	latexmk

# Version stamp from the git tag (YYYY-MM-DD[.N]) or last commit date + (draft)
version:
	@echo "CV version: $$(tools/cv-version)"

unseal:
	@if [ -f private/Makefile ]; then $(MAKE) -s -C private unseal; fi

# Public variant even when private/ is present -> build/public/AndreaRutledge.pdf
public: version
	latexmk -outdir=build/public -usepretex='\def\cvpublic{}'

ats-check: pdf
	tools/ats-check $(PDF)

check-public:
	tools/check-public --commits

# One-time per clone: fetch private data (if you have access), enable hooks, decrypt.
setup:
	git config core.hooksPath .githooks
	-git submodule update --init private
	@if [ -f private/Makefile ]; then git -C private config core.hooksPath .githooks && $(MAKE) -s -C private unseal; fi

clean:
	latexmk -C
	rm -rf build version.tex
