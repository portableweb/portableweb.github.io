#!/bin/sh
# The public edition of the PortableWeb specification (Oms, 2026-12-11),
# served as
#   https://portableweb.org/spec/CONTAINER.md, /spec/MANIFEST.md,
#   /spec/AUTHORING.md, /spec/AUTHORING-ESSENTIALS.md
# This script makes the copies:
#   docs/authoring.md, docs/authoring-essentials.md  (short, stable addresses)
#   docs/tools/pweb.py                               (the pack/validate tool, from the spec repo)
#   docs/flow.svg                                    (the banner the spec files show)
#   docs/llms-full.txt, docs/ai/authoring.md, docs/ai/portableweb.zip  (scripts/build-ai.py)
# docs/spec/*.md is the PUBLIC EDITION: file format, manifest, page APIs and
# what authors can rely on, curated by hand from the full (private) spec in
# the spec repo. Never copy viewer internals into it (spec/RELEASING.md).
# Run from the web repo root:  sh scripts/sync-spec.sh [path-to-spec-repo] [path-to-public-spec-worktree]
set -e
SPEC="${1:-../spec}"
cp docs/spec/AUTHORING.md docs/authoring.md
cp docs/spec/AUTHORING-ESSENTIALS.md docs/authoring-essentials.md
mkdir -p docs/tools
cp "$SPEC/scripts/pweb.py" docs/tools/pweb.py
[ -f ../.github/profile/flow.svg ] && cp ../.github/profile/flow.svg docs/flow.svg
# The public spec repo (github.com/portableweb/spec, branch main) carries the
# same public edition. When its worktree exists beside this repo
# (git -C ../spec worktree add ../spec-public main), refresh it too.
PUB="${2:-../spec-public}"
if [ -d "$PUB/spec" ]; then
  for f in CONTAINER MANIFEST AUTHORING AUTHORING-ESSENTIALS; do cp "docs/spec/$f.md" "$PUB/spec/$f.md"; done
  mkdir -p "$PUB/scripts" && cp "$SPEC/scripts/pweb.py" "$PUB/scripts/pweb.py"
  echo "Refreshed the public spec repo at $PUB (review, commit, push main)."
fi
echo "Copied docs/spec/AUTHORING*.md to docs/authoring*.md; pweb.py to docs/tools/; flow.svg to docs/."
# The AI-facing files: llms-full.txt, ai/authoring.md, ai/portableweb.zip
# (built from the public edition, pweb.py and docs/ai/SKILL.md).
python3 scripts/build-ai.py
