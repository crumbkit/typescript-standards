#!/bin/sh
# check calls each test function by name, which shellcheck cannot follow.
# shellcheck disable=SC2329
# Tests scripts/compliance-results.sh, which turns the results of CI's jobs
# into the results file of standards.toml's suite `gates`. Each test prints
# "ok" or "FAIL" with its name, and the script exits 1 when any test fails.
set -u
cd "$(dirname "$0")/.." || exit 2
out=$(mktemp)
err=$(mktemp)
trap 'rm -f "$out" "$err"' EXIT
failed=0
status=0

exits() { [ "$status" -eq "$1" ]; }
says() { grep -q -- "$1" "$err"; }
prints() { [ "$(cat "$out")" = "$1" ]; }
quiet() { [ ! -s "$out" ]; }

# check <name> <test function> runs the function and reports the test.
check() {
  if "$2"; then
    echo "ok   $1"
  else
    echo "FAIL $1"
    echo "  exit $status; stdout:"
    sed 's/^/    /' "$out"
    echo "  stderr:"
    sed 's/^/    /' "$err"
    failed=1
  fi
}

# results <argument>... runs the script, keeping its exit status in $status,
# its standard output in $out and its standard error in $err.
results() {
  sh scripts/compliance-results.sh "$@" >"$out" 2>"$err"
  status=$?
}

every_job_passes() {
  results lane=success groups=success pins=success
  exits 0 && prints '{
  "schema": "trew/results/v1",
  "rules": [
    {"id": "gates/lane", "result": "pass"},
    {"id": "gates/groups", "result": "pass"},
    {"id": "gates/pins", "result": "pass"}
  ]
}'
}

a_failed_job_fails_its_case() {
  results pins=success groups=failure lane=success
  exits 0 && prints '{
  "schema": "trew/results/v1",
  "rules": [
    {"id": "gates/lane", "result": "pass"},
    {"id": "gates/groups", "result": "fail", "output": "the groups job failed; its log in this workflow run says why"},
    {"id": "gates/pins", "result": "pass"}
  ]
}'
}

a_job_that_did_not_run_is_not_run() {
  results lane=cancelled groups=skipped pins=success
  exits 0 && prints '{
  "schema": "trew/results/v1",
  "rules": [
    {"id": "gates/lane", "result": "not_run", "code": "typescript-standards::gates::cancelled", "message": "The lane job was cancelled, so this run did not judge it."},
    {"id": "gates/groups", "result": "not_run", "code": "typescript-standards::gates::skipped", "message": "The groups job was skipped, so this run did not judge it."},
    {"id": "gates/pins", "result": "pass"}
  ]
}'
}

an_unknown_job_is_refused() {
  results lane=success groups=success pins=success standards-gate=success
  exits 2 && quiet && says "the job 'standards-gate' is not a case of the suite gates; the cases are: lane groups pins"
}

two_jobs_in_one_argument_are_refused() {
  results "lane groups=success" pins=success
  exits 2 && quiet && says "the job 'lane groups' is not a case of the suite gates"
}

an_unknown_result_is_refused() {
  results lane=success groups=neutral pins=success
  exits 2 && quiet && says "the job 'groups' has the result 'neutral'"
}

a_missing_job_is_refused() {
  results lane=success groups=success
  exits 2 && quiet && says "the job 'pins' has no result; give pins=<result>"
}

a_job_given_twice_is_refused() {
  results lane=success groups=success pins=success groups=failure
  exits 2 && quiet && says "the job 'groups' is given twice"
}

an_argument_without_a_result_is_refused() {
  results lane=success groups pins=success
  exits 2 && quiet && says "the argument 'groups' is not <job>=<result>"
}

check "every job passes" every_job_passes
check "a failed job fails its case" a_failed_job_fails_its_case
check "a job that did not run is not_run" a_job_that_did_not_run_is_not_run
check "an unknown job is refused" an_unknown_job_is_refused
check "two jobs in one argument are refused" two_jobs_in_one_argument_are_refused
check "an unknown result is refused" an_unknown_result_is_refused
check "a missing job is refused" a_missing_job_is_refused
check "a job given twice is refused" a_job_given_twice_is_refused
check "an argument without a result is refused" an_argument_without_a_result_is_refused

exit "$failed"
