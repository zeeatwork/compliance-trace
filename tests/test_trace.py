from pathlib import Path

from compliance_trace.__main__ import main
from compliance_trace.trace import build_matrix, load

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample.yaml"


def rows_by_id():
    return {r.requirement: r for r in build_matrix(load(SAMPLE))}


def test_covered_requirement():
    row = rows_by_id()["REQ-01"]
    assert row.control == "CTRL-01"
    assert row.tests == ["TEST-01"]
    assert row.evidence == ["EV-01"]
    assert row.covered


def test_uncovered_requirement_is_flagged(capsys):
    row = rows_by_id()["REQ-05"]
    assert row.control == "CTRL-03"
    assert row.tests == []
    assert row.evidence == []
    assert not row.covered

    exit_code = main([str(SAMPLE)])
    out = capsys.readouterr().out
    req05_line = next(line for line in out.splitlines() if line.startswith("REQ-05"))
    assert req05_line.count("MISSING") == 2
    assert "GAP" in req05_line
    assert exit_code == 1
