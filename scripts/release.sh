#!/usr/bin/env bash
# Build the protocol and publish a GitHub release with the HTML, PDF and poster attached.
#
#   scripts/release.sh v2.0            # dry run: build and show what would be released
#   scripts/release.sh v2.0 --publish  # tag, push the tag, create the release
#
# Only a Steward runs this, after the version's CHANGELOG entry is merged to main.
# The tag must match the first "## vX.Y" heading of CHANGELOG.md.
set -euo pipefail

tag="${1:?usage: scripts/release.sh vX.Y [--publish]}"
publish="${2:-}"
cd "$(dirname "$0")/.."

head_version="$(grep -m1 -oE '^## v[0-9]+(\.[0-9]+)*' CHANGELOG.md | sed 's/^## //')"
if [[ "$head_version" != "$tag" ]]; then
  echo "CHANGELOG.md head is $head_version, not $tag. Add the changelog entry first." >&2
  exit 1
fi
cff_version="$(grep -E '^version:' CITATION.cff | sed -E 's/version: *"?([^"]*)"?/\1/')"
if [[ "v$cff_version" != "$tag" ]]; then
  echo "CITATION.cff version is $cff_version, not ${tag#v}. Update it (and date-released) first." >&2
  exit 1
fi
if [[ -n "$(git status --porcelain)" ]]; then
  echo "Working tree is not clean." >&2
  exit 1
fi
if [[ "$(git rev-parse --abbrev-ref HEAD)" != "main" ]]; then
  echo "Release from main only." >&2
  exit 1
fi

export KP_CHROME="${KP_CHROME:-$(command -v google-chrome || command -v chromium || true)}"
python3 build/build.py
python3 scripts/check_anchors.py dist/kaamchor-protocol.html

assets=(dist/kaamchor-protocol.html dist/kaamchor-protocol.pdf dist/kaamchor-protocol-poster.pdf)
for f in "${assets[@]}"; do
  [[ -s "$f" ]] || { echo "missing $f (is Chrome installed?)" >&2; exit 1; }
done

# Release notes: the CHANGELOG section for this version.
notes="$(mktemp)"
awk -v tag="$tag" '
  $0 ~ "^## " tag "([^0-9.]|$)" {on=1; next}
  /^## / && on {exit}
  on {print}
' CHANGELOG.md > "$notes"

echo "Release $tag with: ${assets[*]}"
echo "--- notes ---"; cat "$notes"; echo "-------------"

if [[ "$publish" != "--publish" ]]; then
  echo "Dry run. Re-run with --publish to tag and release."
  exit 0
fi

git tag -a "$tag" -m "The Kaamchor Protocol $tag"
git push origin "$tag"
gh release create "$tag" "${assets[@]}" --title "The Kaamchor Protocol $tag" --notes-file "$notes"
