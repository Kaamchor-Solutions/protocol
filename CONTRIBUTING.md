# Contributing to the Kaamchor Protocol

Thank you for reading closely enough to want to change something. How a change is made
depends on which layer it touches (A6, `#a6-amendment-and-versioning`).

## Questions

Open an issue with the **Question about a principle** template. Say which principle, bright
line or section you mean (P1–P8, A0–A7, B1–B7, KP-C-001–004) and what situation raised the
question. Questions that the text cannot answer may end up in A7 (open questions).

## Layer B, the Doctrine: by proposal (KEP)

A Kaamchor Enhancement Proposal changes Layer B. The template is in
[`proposals/README.md`](proposals/README.md).

1. Copy the template to `proposals/KEP-NNN-short-title.md` (take the next free number).
2. Fill in what changes, why, which principles it serves, and the old → new text.
3. Open a pull request that adds only that file. Do not edit `doctrine/` in the same PR.
4. The proposal is open for comment for fourteen days, in the pull request.
5. The **Stewards** (the partners of Kaamchor) accept or decline it by majority. If accepted,
   a Steward applies the change to `doctrine/`, bumps the minor version in `CHANGELOG.md`, and
   marks the KEP Accepted with that version. Declined proposals are kept, marked Declined;
   they are part of the record.

## Layer A, the Constitution: not by pull request

Layer A is amended only by the Stewards under the partnership deed, and every amendment is a
major version. Pull requests that edit `constitution/` will be closed. If you think a principle
or bright line is wrong, open an issue and make the case; the Stewards may take it up.

## Layer C, the Playbooks, the build, and typos

Playbooks change by any Steward or Forward Deployed Engineer with one reviewer. From outside,
open an issue first. Fixes to the build pipeline (`build/`, `scripts/`) and plain typo fixes
are welcome as pull requests; run `python3 build/build.py --no-pdf` and
`python3 scripts/check_anchors.py dist/kaamchor-protocol.html` before you push.

## Licence of contributions

Text you contribute is licensed under CC BY 4.0, code under MIT, the same as the rest of the repository.
