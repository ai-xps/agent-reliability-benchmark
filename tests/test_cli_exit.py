"""CLI exit codes must fail closed when a scored case fails."""

from agent_reliability.cli import _exit_code


def test_exit_code_is_zero_when_no_failures() -> None:
    assert _exit_code({"metrics": {"failures": []}}) == 0
    assert _exit_code({"metrics": {}}) == 0


def test_exit_code_is_one_when_a_scored_case_fails() -> None:
    payload = {"metrics": {"failures": [{"id": "HO-EO30"}]}}
    assert _exit_code(payload) == 1
