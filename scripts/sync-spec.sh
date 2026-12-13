#!/bin/sh
# Brings every public copy of the spec, the guides and the AI skill in step
# with their sources (Oms, 2026-12-11; one pipeline since 2026-12-13).
#
# Sources — edit only these:
#   docs/spec/*.md        the PUBLIC EDITION: file format, manifest, page APIs
#                         and what authors can rely on, curated by hand from
#                         the full (private) spec. Never copy viewer internals
#                         into it (spec/RELEASING.md).
#   docs/ai/SKILL.md      the Agent Skill instructions
#   <spec-public>/scripts/pweb.py   the pack/validate tool (public repo, MIT)
#
# This script copies flow.svg into docs/, then runs scripts/build-ai.py,
# which writes every generated copy:
#   docs/authoring.md, docs/authoring-essentials.md, docs/llms-full.txt,
#   docs/tools/pweb.py, docs/ai/authoring.md, docs/ai/portableweb.zip, and in
#   the public spec repo (github.com/portableweb/spec, main): spec/*.md and
#   skills/portableweb/.
# Check without changing anything:  python3 scripts/build-ai.py --check
#
# Run from the web repo root:  sh scripts/sync-spec.sh [path-to-public-spec-repo]
set -e
PUB="${1:-../spec-public}"
if [ ! -f "$PUB/scripts/pweb.py" ]; then
  echo "error: no public spec repo at $PUB (pass its path as the first argument)." >&2
  exit 1
fi
[ -f ../.github/profile/flow.svg ] && cp ../.github/profile/flow.svg docs/flow.svg
python3 scripts/build-ai.py "$PUB"
[ -d "$PUB/spec" ] && echo "Public spec repo at $PUB refreshed (review, commit, push main)."
python3 scripts/build-ai.py --check "$PUB"
