# compliance-trace

The start of a compliance traceability engine for medical and finance software.
It links **controls → requirements → tests → evidence** and prints a trace matrix
that marks any missing link as `MISSING`.

> All data in `data/sample/` is fake. "Acme Fictional Clinic" and every person,
> system and file named there are made up. The controls are written in plain words
> and are not copied from any regulation.

## Setup

Requires Python 3.12 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```bash
python -m compliance_trace data/sample
```

```
Requirement  Control  Tests    Evidence  Status
-----------  -------  -------  --------  ------
REQ-01       CTRL-01  TEST-01  EV-01     OK
REQ-02       CTRL-01  TEST-02  EV-02     OK
REQ-03       CTRL-02  TEST-03  EV-03     OK
REQ-04       CTRL-02  TEST-04  EV-04     OK
REQ-05       CTRL-03  MISSING  MISSING   GAP

4/5 covered, 1 gap
```

A requirement is **covered** when it has a known control, at least one test and at
least one evidence item. The command exits with code `1` if any requirement is
uncovered, and `0` if all are covered, so it can be used as a check. If the path
doesn't exist or isn't a folder, it prints a one-line error and exits with code `2`.

## Data format

The data is a folder of CSV files, one per list. Each file has a header row, and
each item links upward by ID:

| File               | Columns                      | ID format | Links to             |
|--------------------|------------------------------|-----------|----------------------|
| `controls.csv`     | `id,title,description`       | `CTRL-01` | (top level)          |
| `requirements.csv` | `id,control,text`            | `REQ-01`  | `control` → CTRL-xx  |
| `tests.csv`        | `id,requirement,name`        | `TEST-01` | `requirement` → REQ-xx |
| `evidence.csv`     | `id,requirement,file`        | `EV-01`   | `requirement` → REQ-xx |
| `organization.csv` | `name`                       | —         | (one row)            |

The files are read with Python's built-in `csv` module, so there are no runtime
dependencies. Text that contains commas or double quotes must be quoted in the
standard CSV way (a `"` inside quoted text is written as `""`). An empty cell counts
as missing, and a missing list file counts as an empty list.

## Tests

```bash
pytest
```

- `test_covered_requirement`: REQ-01 links to its control, test and evidence.
- `test_uncovered_requirement_is_flagged`: REQ-05 (retention) shows `MISSING` for
  tests and evidence, and the CLI exits with code 1.
- `test_cli_prints_full_matrix`: the CLI prints exactly the matrix shown under
  Usage above.
- `test_bad_path_exits_2_with_error`: a file or a missing path prints a one-line
  error and exits with code 2.

## License

MIT. See [LICENSE](LICENSE).
