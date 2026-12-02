# The Kaamchor Protocol

A citable framework for integrating networks, data, intelligence and interfaces into an
organization's everyday work, at any size and any budget, with a person keeping the final say.

**Read it:** <https://bekaamchor.com/protocol> ·
web edition built from this repo: <https://kaamchor-solutions.github.io/protocol/>
(goes live after review) · current version **v1.0**, last amended 8 November 2026.

![The Kaamchor Protocol, web edition](docs/media/protocol.png)

This repository is the canonical text. The web page, the PDF and the one-page poster are all
generated from the Markdown here by `build/build.py`.

## What is in it

The protocol has three layers. Each changes at a different speed and by a different route.

| Layer | Folder | What it holds | How it changes |
|---|---|---|---|
| **A. The Constitution** | [`constitution/`](constitution/) | A0 preamble, A1 the word "protocol", A2 scope, A3 definitions, A4 eight principles (P1–P8), A5 five bright lines, A6 amendment and versioning, A7 open questions | Rarely, by the Stewards. Major version. |
| **B. The Doctrine** | [`doctrine/`](doctrine/) | B1 four domains, B2 six seams, B3 cross-cutting layers, B4 scale tiers T0–T3, B5 normative requirements, B6 current defaults, B7 conformance | By written proposal (KEP). Minor version. |
| **C. Playbooks** | [`playbooks/`](playbooks/) | KP-C-001 engagement lifecycle, KP-C-002 conformance statement template, KP-C-003 technology notes, KP-C-004 roadmap method | By a Steward or engineer, reviewed by one other. No version change. |

Also here: [`proposals/`](proposals/) (the KEP template), [`CHANGELOG.md`](CHANGELOG.md) (one
entry per version) and [`build/`](build/) (the pipeline, poster layout and diagrams).

The eight principles, in short: integrate, don't replace; fit the budget, never the reverse;
two paths for everything; data stays where it belongs; earn every return; pair the domain with
the engineer; plan in SMART goals; leave it legible.

![The one-page poster](docs/media/poster.png)

## How to cite

Name the version you read; the text changes between versions and the changelog records how.

Plain:

> The partners of Kaamchor. *The Kaamchor Protocol*, version 1.0, 8 November 2026.
> https://bekaamchor.com/protocol. Licensed CC BY 4.0.

BibTeX:

```bibtex
@misc{kaamchor_protocol_v1_0,
  author       = {{The partners of Kaamchor}},
  title        = {The Kaamchor Protocol},
  version      = {1.0},
  year         = {2026},
  month        = nov,
  url          = {https://bekaamchor.com/protocol},
  howpublished = {\url{https://github.com/Kaamchor-Solutions/protocol}},
  note         = {Licensed CC BY 4.0}
}
```

GitHub also reads [`CITATION.cff`](CITATION.cff) and offers "Cite this repository".

### Stable anchors

Every section of the web edition has an anchor that stays the same across versions. Point a
citation at one with `<page>#<anchor>`, for example
`https://kaamchor-solutions.github.io/protocol/#p4`.

| What | Anchor |
|---|---|
| Layers | `#layer-a`, `#layer-b`, `#layer-c`, `#changelog` |
| Principles P1–P8 | `#p1` … `#p8` |
| Constitution | `#a0-preamble`, `#a1-on-the-word-protocol`, `#a2-scope`, `#a3-definitions`, `#a4-principles`, `#a5-bright-lines`, `#a6-amendment-and-versioning`, `#a7-open-questions` |
| Doctrine | `#b1-the-four-domains`, `#b2-the-six-seams`, `#b3-cross-cutting-layers`, `#b4-scale-tiers`, `#b5-normative-requirements`, `#b6-current-defaults`, `#b7-conformance` |
| Playbooks | `#kp-c-001-engagement-lifecycle`, `#kp-c-002-conformance-statement-template`, `#kp-c-003-technology-notes`, `#kp-c-004-roadmap-method` |
| Subsections | `#<section>-<heading>`, e.g. `#b2-the-six-seams-data-intelligence` |

A section's anchor is its file name in lower case, so renaming a source file breaks links;
don't. CI fails the build if any internal link points at a missing anchor or if one of the
anchors above disappears.

## How to build

Needs Python 3.9+. For the PDFs, a Chrome or Chromium on the path (or `KP_CHROME=/path/to/chrome`).

```sh
python3 build/build.py            # HTML + PDF + poster into dist/
python3 build/build.py --no-pdf   # HTML only
python3 scripts/check_anchors.py dist/kaamchor-protocol.html
```

The first run creates `build/.venv` and installs the `markdown` package there; if that fails,
a small built-in converter is used. Outputs:

- `dist/kaamchor-protocol.html` — the whole protocol in one self-contained file
- `dist/kaamchor-protocol.pdf` — the same, printed by headless Chrome
- `dist/kaamchor-protocol-poster.html` and `.pdf` — the one-page card

Version and date come from the first `## ` heading of `CHANGELOG.md`. More detail, including
how to add a diagram, is in [`build/README.md`](build/README.md).

## What this is not

- Not a standard body's specification. It is an account of how one small team works, published
  so that clients and others can hold us to it.
- Not a certification. Using or quoting the text does not let anyone claim conformance with it;
  under A6 that would take a separate decision by the Stewards.
- Not finished. A7 lists the questions it has not settled.

## Licence

- The text of the protocol (everything outside `build/` and `scripts/`) is licensed under
  [Creative Commons Attribution 4.0 International](LICENSE) (CC BY 4.0). Attribute it to
  "The partners of Kaamchor" and name the version.
- The build pipeline in `build/` and the scripts in `scripts/` are under the [MIT licence](LICENSE-CODE).

## Contributing

Questions about a principle are welcome as issues. Changes to Layer B go through a written
proposal; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Who builds this

Built by [Kaamchor](https://bekaamchor.com/?utm_source=github&utm_medium=readme&utm_campaign=protocol),
a small team that connects the tools a business already uses to AI, with a person keeping the
final say. If this looks like a problem you have,
[book a free 30-minute call](https://bekaamchor.com/contact?utm_source=github&utm_medium=readme&utm_campaign=protocol)
or write to [hello@bekaamchor.com](mailto:hello@bekaamchor.com).
More: [demos](https://github.com/Kaamchor-Solutions/demos) ·
[all Kaamchor repos](https://github.com/Kaamchor-Solutions).
