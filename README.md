# Andrea Rutledge: CV

LaTeX source for my CV (Site Reliability / Platform Engineering), based on the
[Wenneker Resume/CV template](http://www.LaTeXTemplates.com) (CC BY-NC-SA 3.0).

The **public build** (placeholders for photo, contact details and references) is
produced by GitHub Actions on every push. Download it from the latest workflow
run's artifacts, or from [Releases](../../releases) for tagged versions.

## Building

Requires TeX Live (pdfLaTeX, latexmk) with the `memoir`, `flowfram`, `hyperxmp`,
`ragged2e`, `accsupp` and `xcharter` packages.

```sh
make            # AndreaRutledge.pdf: full CV if private/ is checked out, public variant otherwise
make public     # build/public/AndreaRutledge.pdf: always the public variant
make ats-check  # compare text extraction across 6 PDF parsers (see below)
```

### Private data

Personal details live in a **private** repository mounted at `private/` as a
git submodule. There they are additionally **encrypted with
[age](https://age-encryption.org)** to per-machine keys, so the hosting provider
only ever stores ciphertext. `make` decrypts them first, and fails, rather than
silently building the public variant, if this machine has no key. `cv_15.tex` loads `private/personal.tex` when it exists and falls
back to [`personal.example.tex`](personal.example.tex), which defines the same
macros (`\cvphoto`, `\cvemail`, `\cvphone`, `\cvaddress`, `\cvreferences`).

```sh
git clone --recurse-submodules <this repo>   # with access to the private repo
make setup                                   # (existing clone) fetch private/ and enable git hooks
```

Without access, the submodule is simply absent and the public variant is built.

### Leak guard

`tools/check-public` fails if tracked files contain email addresses or phone
numbers, if image files are tracked, or (with `--commits`) if any commit uses a
non-noreply email. It runs as a pre-commit and pre-push hook (enabled with
`make setup`) and in CI.

## ATS check

`make ats-check` extracts the PDF's text with poppler (default and `-layout`),
MuPDF, Apache PDFBox (the PDF engine used by Apache Tika), pdfminer.six and pypdf,
and reports:

- metadata
- junk characters
- words run together
- skill levels surviving as text
- metadata keywords present in the text
- hyphen-split words
- column reading order

The skill bars are drawn with TikZ, so they produce no junk characters. Each
skill carries a PDF `/ActualText` of the form "Skill (N+ years)", so parsers that
read it get the level as plain words.
