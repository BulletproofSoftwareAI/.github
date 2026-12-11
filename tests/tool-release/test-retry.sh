#!/usr/bin/env bash
# Tests the with_retry wrapper of .github/workflows/tool-release.yml, the bounded retry around
# every cosign call of the signing step. The function is extracted from the workflow file itself
# (the lines between "# BEGIN with_retry" and "# END with_retry"), so the code tested is the code
# that runs. sleep is replaced by a recorder, so the test takes no real time, and the "cosign"
# runs are a fake command that fails a chosen number of times and logs its arguments.
# It also checks the wiring: every cosign call of the step goes through with_retry, the delays
# are 30, 60 and 120 seconds, and the step neither builds nor pushes anything.
# Usage: tests/tool-release/test-retry.sh [path/to/tool-release.yml]
set -euo pipefail

workflow="${1:-.github/workflows/tool-release.yml}"
[ -f "$workflow" ] || { echo "no workflow file at $workflow" >&2; exit 2; }

work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT

# The function body, with the YAML block indentation of its first line removed from every line.
awk '/^[[:space:]]*# BEGIN with_retry[[:space:]]*$/ { on = 1; next }
     /^[[:space:]]*# END with_retry[[:space:]]*$/   { on = 0; next }
     on' "$workflow" > "$work/block"
[ -s "$work/block" ] || { echo "no '# BEGIN with_retry' ... '# END with_retry' block in $workflow" >&2; exit 2; }
indent=$(sed -nE '1s/^([[:space:]]*).*/\1/p' "$work/block")
sed -E "s/^${indent}//" "$work/block" > "$work/with_retry.sh"
grep -qE '^with_retry\(\) \{' "$work/with_retry.sh" \
  || { echo "the with_retry block in $workflow does not define with_retry()" >&2; exit 2; }

fails=0
pass() { echo "ok     $1"; }
fail() { echo "FAIL   $1"; fails=$((fails + 1)); }

# run_case <failures before success, or "always"> <exit status of a failure> <RETRY_DELAYS>
# Runs with_retry around the fake command under set -euo pipefail, as the workflow does, and
# leaves: $work/out (stdout and stderr), $work/rc (exit status of the whole script),
# $work/calls (one line of arguments per fake run), $work/sleeps (one line per sleep).
run_case() {
  local failures="$1" code="$2" delays="$3"
  : > "$work/calls"; : > "$work/sleeps"
  set +e
  FAILURES="$failures" CODE="$code" RETRY_DELAYS="$delays" WORK="$work" \
    REF="ghcr.io/example/tool@sha256:1111111111111111111111111111111111111111111111111111111111111111" \
    bash -c '
      set -euo pipefail
      sleep() { echo "$*" >> "$WORK/sleeps"; }
      fake_cosign() {
        echo "$*" >> "$WORK/calls"
        local n; n=$(wc -l < "$WORK/calls")
        if [ "$FAILURES" = always ] || [ "$n" -le "$FAILURES" ]; then
          echo "Error: Post \"https://rekor.sigstore.dev/api/v1/log/entries\": status 500" >&2
          return "$CODE"
        fi
        echo "fake cosign ok"
      }
      # shellcheck disable=SC1091
      source "$WORK/with_retry.sh"
      with_retry "cosign attest" fake_cosign attest --yes "$REF"
      echo "AFTER-WITH-RETRY"
    ' > "$work/out" 2>&1
  echo $? > "$work/rc"
  set -e
}
rc() { cat "$work/rc"; }
calls() { wc -l < "$work/calls" | tr -d ' '; }
sleeps() { paste -sd' ' "$work/sleeps"; }
distinct_args() { sort -u "$work/calls" | wc -l | tr -d ' '; }

# 1. Success on the first attempt: one run, no wait, no warning.
run_case 0 1 "30 60 120"
if [ "$(rc)" = 0 ] && [ "$(calls)" = 1 ] && [ -z "$(sleeps)" ] && ! grep -q '::warning::' "$work/out" && grep -q AFTER-WITH-RETRY "$work/out"; then
  pass "first-attempt success: 1 run, no sleep"
else
  fail "first-attempt success (rc $(rc), $(calls) runs, sleeps '$(sleeps)')"
fi

# 2. Two Rekor failures, then success: three runs, waits of 30 then 60 s, and the step goes on.
run_case 2 1 "30 60 120"
if [ "$(rc)" = 0 ] && [ "$(calls)" = 3 ] && [ "$(sleeps)" = "30 60" ] && [ "$(grep -c '::warning::cosign attest failed' "$work/out")" = 2 ] && grep -q 'cosign attest succeeded on attempt 3 of 4' "$work/out" && grep -q AFTER-WITH-RETRY "$work/out"; then
  pass "transient failure: succeeds on attempt 3 after sleeping 30 and 60"
else
  fail "transient failure (rc $(rc), $(calls) runs, sleeps '$(sleeps)')"
fi

# 3. Every attempt fails: exactly four runs, waits of 30, 60, 120, a clear ::error::, the
#    command's own exit status, and set -e stops the script (nothing after it runs).
run_case always 7 "30 60 120"
if [ "$(rc)" = 7 ] && [ "$(calls)" = 4 ] && [ "$(sleeps)" = "30 60 120" ] && grep -qF '::error::cosign attest failed on all 4 attempts (last exit status 7) for ghcr.io/example/tool@sha256:' "$work/out" && ! grep -q AFTER-WITH-RETRY "$work/out"; then
  pass "persistent failure: 4 runs, sleeps 30 60 120, ::error::, exit 7, step stops"
else
  fail "persistent failure (rc $(rc), $(calls) runs, sleeps '$(sleeps)')"
fi

# 4. Every retry runs the same command on the same digest (the arguments never change).
if [ "$(distinct_args)" = 1 ] && grep -qx 'attest --yes ghcr.io/example/tool@sha256:1111111111111111111111111111111111111111111111111111111111111111' "$work/calls"; then
  pass "every attempt targets the same digest with the same arguments"
else
  fail "retries changed the arguments: $(sort -u "$work/calls" | paste -sd'|' -)"
fi

# 5. No delays configured: a single attempt, no wait.
run_case always 3 ""
if [ "$(rc)" = 3 ] && [ "$(calls)" = 1 ] && [ -z "$(sleeps)" ] && grep -q 'failed on all 1 attempts' "$work/out"; then
  pass "empty RETRY_DELAYS: 1 attempt, no sleep"
else
  fail "empty RETRY_DELAYS (rc $(rc), $(calls) runs)"
fi

# 6. A malformed delay list fails at once, before running the command.
run_case 0 1 "30 1m 120"
if [ "$(rc)" = 2 ] && [ "$(calls)" = 0 ] && grep -q "RETRY_DELAYS '30 1m 120' is not a list of whole seconds" "$work/out"; then
  pass "malformed RETRY_DELAYS refused before any run"
else
  fail "malformed RETRY_DELAYS (rc $(rc), $(calls) runs)"
fi

# 7. Wiring in the workflow: the delays are 30 60 120 (4 attempts), every cosign
#    sign/attest/verify/verify-attestation call goes through with_retry, and the step that signs
#    neither builds nor pushes (a retry must never move the release to another digest).
step=$(awk '/- name: Sign the digest and attest the SBOM/ { on = 1 } on && /^      - (name|uses):/ && !/Sign the digest/ { exit } on' "$workflow")
[ -n "$step" ] || { echo "no signing step in $workflow" >&2; exit 2; }
if grep -qE '^[[:space:]]+RETRY_DELAYS: "30 60 120"$' <<< "$step"; then
  pass 'RETRY_DELAYS is "30 60 120" (4 attempts)'
else
  fail 'RETRY_DELAYS is not "30 60 120"'
fi
bare=$(grep -E '^[[:space:]]*(quiet[[:space:]]+)?cosign[[:space:]]+(sign|attest|verify|verify-attestation)([[:space:]]|$)' <<< "$step" || true)
wrapped=$(grep -cE '^[[:space:]]*with_retry "cosign (sign|attest|verify|verify-attestation)" (quiet )?cosign (sign|attest|verify|verify-attestation) ' <<< "$step" || true)
# A call site must not swallow the wrapper's failure (with_retry ... || true, ... || :).
swallowed=$(grep -nE '^[[:space:]]*with_retry .*(\|\||;[[:space:]]*true|&[[:space:]]*$)' <<< "$step" || true)
cont=$(awk '/^[[:space:]]*with_retry / { on = 1 } on { print } on && !/\\$/ { on = 0 }' <<< "$step" | grep -E '\|\||(^|[[:space:]])true([[:space:]]|$)' || true)
if [ -z "$swallowed" ] && [ -z "$cont" ]; then
  pass "no with_retry call site swallows a failure (no || after it)"
else
  fail "a with_retry call site swallows a failure: ${swallowed:-$cont}"
fi
if [ -z "$bare" ] && [ "$wrapped" = 4 ]; then
  pass "all 4 cosign calls (sign, attest, verify, verify-attestation) go through with_retry"
else
  fail "cosign calls not wrapped (wrapped: $wrapped; bare: ${bare:-none})"
fi
# Only the run: script counts (the env block names steps.push, the step that pushed the digest).
script=$(awk '/^        run: \|/ { on = 1; next } on' <<< "$step" | grep -vE '^[[:space:]]*#' || true)
[ -n "$script" ] || { echo "the signing step has no run: script" >&2; exit 2; }
if grep -qE '(^|[^[:alnum:]_-])(docker|buildx|podman|crane|oras)([^[:alnum:]_-]|$)|cosign[[:space:]]+(copy|load|save)' <<< "$script"; then
  fail "the signing step builds or pushes"
else
  pass "the signing step neither builds nor pushes"
fi

if [ "$fails" -ne 0 ]; then
  echo "$fails retry check(s) failed" >&2
  exit 1
fi
echo "all retry checks passed"
