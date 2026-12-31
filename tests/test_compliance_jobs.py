"""CI's `compliance` job passes GitHub's `needs` to trew's compliance.yml,
whose `trew results from-jobs` gives each rule and case that a `[[job]]` of
standards.toml judges that job's result.
"""

import tomllib
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
TREW = "crumbkit/trew/.github/workflows/compliance.yml@"


def standards() -> dict[str, Any]:
    return tomllib.loads((ROOT / "standards.toml").read_text())


def jobs() -> dict[str, Any]:
    found: dict[str, Any] = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    return found


def test_each_lane_job_judges_its_case_and_the_python_job_its_rules() -> None:
    read = standards()
    assert read["schema"] == "trew/standards/v3"
    assert [(job["name"], job["judges"]) for job in read.get("job", [])] == [
        ("lane", ["gates/lane"]),
        ("groups", ["gates/groups"]),
        ("pins", ["gates/pins"]),
        (
            "python",
            [
                "python-standards/PY-2",
                "python-standards/PY-3",
                "python-standards/PY-4",
                "python-standards/PY-5",
                "python-standards/PY-6",
                "gates/python",
            ],
        ),
        # The docs-tree job's results file gives REPO-6, REPO-8 and REPO-9
        # their results, so its entry judges nothing; compliance.yml fails
        # when a job of `needs` has no entry.
        ("docs-tree", []),
    ]


def test_every_rule_of_the_tests_group_is_judged_by_a_job() -> None:
    """A rule that an index in standards/ puts in the group `testing`, whose
    title is Tests, fails this test until a `[[job]]` judges it, so the
    page's Tests cell reads current when the jobs ran."""
    judged = {rule for job in standards().get("job", []) for rule in job["judges"]}
    tests_group = [
        f"{index['standard']}/{rule}"
        for path in sorted((ROOT / "standards").glob("*.toml"))
        for index in [tomllib.loads(path.read_text())]
        for rule, value in index["rules"].items()
        # trew/index/v2 maps a rule to its group; v3 and newer to a table
        # that holds the group and the profile.
        if (value["group"] if isinstance(value, dict) else value) == "testing"
    ]
    assert tests_group != []
    assert [rule for rule in tests_group if rule not in judged] == []


def test_compliance_passes_the_lane_jobs_results_from_every_run_on_main() -> None:
    compliance = jobs()["compliance"]
    assert compliance["needs"] == ["lane", "groups", "pins", "python", "docs-tree"]
    assert compliance["if"] == (
        "!cancelled()"
        " && github.event_name != 'pull_request'"
        " && github.event_name != 'merge_group'"
        " && github.ref == 'refs/heads/main'"
    )
    assert compliance["uses"].startswith(TREW)
    assert compliance["uses"] == jobs()["standards"]["uses"]
    # GitHub's expression, which the test names as plain text.
    assert compliance["with"] == {
        "needs": "${{ toJSON(needs) }}",
        "results-artifact": "docs-tree",
    }


def test_the_pull_request_gate_reads_the_docs_tree_results_and_no_needs() -> None:
    """`!cancelled()` keeps the gate running when docs-tree fails, so it
    finds no results file and fails, where a skipped job would pass."""
    standards_job = jobs()["standards"]
    assert standards_job["needs"] == ["docs-tree"]
    assert standards_job["if"] == (
        "!cancelled() && github.event_name == 'pull_request'"
    )
    assert standards_job["uses"].startswith(TREW)
    assert standards_job["with"] == {"gate": True, "results-artifact": "docs-tree"}


def test_docs_tree_runs_ungated_at_the_commit_the_index_names() -> None:
    """Without `gate`, docs-tree uploads its results in every run, and the
    pin moves with the index's commit."""
    docs_tree = jobs()["docs-tree"]
    index = tomllib.loads((ROOT / "standards" / "repo-standards.toml").read_text())
    assert docs_tree["uses"] == (
        "crumbkit/standards/.github/workflows/docs-tree.yml@" + index["commit"]
    )
    assert "with" not in docs_tree
    assert "if" not in docs_tree


def test_no_job_or_script_of_its_own_writes_a_results_file() -> None:
    assert "results" not in jobs()
    assert "compliance-results" not in WORKFLOW.read_text()
    assert not (ROOT / "scripts" / "compliance-results.sh").exists()
    assert not (ROOT / "tests" / "compliance-results.sh").exists()
