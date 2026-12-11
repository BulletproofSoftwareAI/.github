#!/usr/bin/env bash
# Checks the release-tag pattern of .github/workflows/tool-release.yml (env TAG_PATTERN) against
# tags it must accept (SemVer and PEP 440 pre-releases) and tags it must refuse. The pattern is
# read from the workflow file itself and matched with bash's =~, exactly as the workflow does.
# Usage: tests/tool-release/test-tag-pattern.sh [path/to/tool-release.yml]
set -euo pipefail

workflow="${1:-.github/workflows/tool-release.yml}"
[ -f "$workflow" ] || { echo "no workflow file at $workflow" >&2; exit 2; }

# The one line "  TAG_PATTERN: '<pattern>'" (a YAML single-quoted scalar with no quote inside).
count=$(grep -cE '^[[:space:]]+TAG_PATTERN:' "$workflow" || true)
[ "$count" -eq 1 ] || { echo "expected one TAG_PATTERN line in $workflow, found $count" >&2; exit 2; }
TAG_PATTERN=$(sed -nE "s/^[[:space:]]+TAG_PATTERN:[[:space:]]*'([^']+)'[[:space:]]*$/\1/p" "$workflow")
[ -n "$TAG_PATTERN" ] || { echo "the TAG_PATTERN line in $workflow is not a single-quoted pattern" >&2; exit 2; }

# The check in the workflow must use this pattern, not a copy of it.
# shellcheck disable=SC2016  # a literal line of the workflow, not an expansion
grep -qF '[[ "$TAG" =~ $TAG_PATTERN ]]' "$workflow" \
  || { echo "$workflow does not check the tag with \$TAG_PATTERN" >&2; exit 2; }

good=(
  # SemVer, the form the eight adopting repositories already use
  v0.1.0 v1.2.3 v10.20.30 v1.0.0-rc.1 v1.0.0-alpha v1.0.0-alpha.1 v1.0.0-0.3.7
  v1.0.0-x.7.z.92 v1.0.0-beta-2 v1.2.3-dev v2.0.0-dev15
  # PEP 440 pre-releases, the form bulletproof-compliance uses
  v0.1.0.dev15 v0.1.0.dev0 v1.2.3a1 v1.2.3b2 v1.2.3rc1 v1.2.3rc10 v1.2.3rc1.dev2 v1.2.3a1.dev0
)
# shellcheck disable=SC2016  # 'v1.2.3$(id)' is a literal hostile tag
bad=(
  "" v 1.2.3 V1.2.3 v1.2 v1 v1.2.3.4 "v1.2.3 " " v1.2.3" v1.2.3- v1.2.3-. v1.2.3-rc..1
  v1.2.3-rc. v1.2.3+build.1 v1.2.3-rc1+build v1.2.3.dev v1.2.3.devX v1.2.3dev1
  v1.2.3rc v1.2.3a v1.2.3c1 v1.2.3pre1 v1.2.3.rc1 v1.2.3rc1rc2 v1.2.3.dev1.dev2 v1.2.3.post1
  v1.2.3-rc/1 "v1.2.3-rc;id" 'v1.2.3$(id)' v1.2.3/../x latest main v1.2.3$'\n'
)

fails=0
for tag in "${good[@]}"; do
  if [[ "$tag" =~ $TAG_PATTERN ]]; then echo "ok     accepts '$tag'"
  else echo "FAIL   should accept '$tag'"; fails=$((fails + 1)); fi
done
for tag in "${bad[@]}"; do
  if [[ "$tag" =~ $TAG_PATTERN ]]; then echo "FAIL   should refuse '$tag'"; fails=$((fails + 1))
  else echo "ok     refuses '$tag'"; fi
done

total=$(( ${#good[@]} + ${#bad[@]} ))
if [ "$fails" -ne 0 ]; then
  echo "$fails of $total tag checks failed" >&2
  exit 1
fi
echo "all $total tag checks passed (${#good[@]} accepted, ${#bad[@]} refused)"
