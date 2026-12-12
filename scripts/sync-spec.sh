#!/bin/sh
# The PortableWeb specification is maintained here, in the website
# (Oms, 2026-12-11): docs/spec/*.md are the originals, served as
#   https://portableweb.org/spec/CONTAINER.md, /spec/MANIFEST.md,
#   /spec/AUTHORING.md, /spec/AUTHORING-ESSENTIALS.md
# This script makes the copies:
#   docs/authoring.md, docs/authoring-essentials.md  (short, stable addresses)
#   docs/tools/pweb.py                               (the pack/validate tool, from the spec repo)
#   docs/flow.svg                                    (the banner the spec files show)
#   <spec repo>/spec/*.md                            (old links land there: IANA, the datatracker
#                                                     drafts -00/-01, the W3C CG; each copy opens
#                                                     with a note pointing here)
# The spec repo keeps the IETF Internet-Draft snapshots (ietf/); the IETF
# draft is cut from docs/spec/*.md at a release (spec/RELEASING.md).
# Run from the web repo root:  sh scripts/sync-spec.sh [path-to-spec-repo]
set -e
SPEC="${1:-../spec}"
cp docs/spec/AUTHORING.md docs/authoring.md
cp docs/spec/AUTHORING-ESSENTIALS.md docs/authoring-essentials.md
mkdir -p docs/tools
cp "$SPEC/scripts/pweb.py" docs/tools/pweb.py
[ -f ../.github/profile/flow.svg ] && cp ../.github/profile/flow.svg docs/flow.svg
for f in CONTAINER MANIFEST AUTHORING AUTHORING-ESSENTIALS; do
  {
    printf '> **This is not the maintained copy.** The PortableWeb specification lives at\n'
    printf '> [portableweb.org/spec/](https://portableweb.org/spec/); the current version of this\n'
    printf '> document is <https://portableweb.org/spec/%s.md>. This repository keeps the\n' "$f"
    printf '> IETF Internet-Draft snapshots; copies here may lag and will become pointers.\n\n'
    cat "docs/spec/$f.md"
  } > "$SPEC/spec/$f.md"
done
echo "Copied docs/spec/*.md to docs/authoring*.md and $SPEC/spec/ (with the pointer note); pweb.py to docs/tools/; flow.svg to docs/."
