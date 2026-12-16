from pathlib import Path

from compliance_trace.__main__ import main
from compliance_trace.trace import build_matrix, load

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample"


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


EXPECTED_MATRIX = """\
Requirement  Control  Tests    Evidence  Status
-----------  -------  -------  --------  ------
REQ-01       CTRL-01  TEST-01  EV-01     OK
REQ-02       CTRL-01  TEST-02  EV-02     OK
REQ-03       CTRL-02  TEST-03  EV-03     OK
REQ-04       CTRL-02  TEST-04  EV-04     OK
REQ-05       CTRL-03  MISSING  MISSING   GAP

4/5 covered, 1 gap
"""


def test_cli_prints_full_matrix(capsys):
    # Same output as the Usage example in README.md.
    exit_code = main([str(SAMPLE)])
    assert capsys.readouterr().out == EXPECTED_MATRIX
    assert exit_code == 1


def test_bad_path_exits_2_with_error(tmp_path, capsys):
    not_a_folder = tmp_path / "sample.yaml"
    not_a_folder.write_text("", encoding="utf-8")
    missing = tmp_path / "nope"

    assert main([str(not_a_folder)]) == 2
    err = capsys.readouterr().err
    assert err == f"error: {not_a_folder} is not a folder of CSV files\n"

    assert main([str(missing)]) == 2
    err = capsys.readouterr().err
    assert err == f"error: {missing} does not exist\n"
