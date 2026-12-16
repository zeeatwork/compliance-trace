"""Load controls, requirements, tests and evidence and build a trace matrix."""

import csv
from dataclasses import dataclass, field
from pathlib import Path

MISSING = "MISSING"
LISTS = ("controls", "requirements", "tests", "evidence")


@dataclass
class TraceRow:
    requirement: str
    control: str | None
    tests: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)

    @property
    def covered(self) -> bool:
        return bool(self.control and self.tests and self.evidence)


def _read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        # Drop empty cells so a blank link reads the same as a missing one.
        return [{k: v for k, v in row.items() if v} for row in csv.DictReader(f)]


def load(path: str | Path) -> dict:
    """Read a folder of CSV files: controls, requirements, tests, evidence, organization.

    A missing list file counts as an empty list.
    """
    folder = Path(path)
    if not folder.exists():
        raise FileNotFoundError(f"{folder} does not exist")
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder of CSV files")
    data = {name: _read_csv(folder / f"{name}.csv") for name in LISTS if (folder / f"{name}.csv").exists()}
    org_file = folder / "organization.csv"
    if org_file.exists():
        rows = _read_csv(org_file)
        if rows and "name" in rows[0]:
            data["organization"] = rows[0]["name"]
    return data


def build_matrix(data: dict) -> list[TraceRow]:
    control_ids = {c["id"] for c in data.get("controls", [])}
    rows = []
    for req in data.get("requirements", []):
        rid = req["id"]
        control = req.get("control")
        rows.append(
            TraceRow(
                requirement=rid,
                # A control that isn't defined counts as missing.
                control=control if control in control_ids else None,
                tests=[t["id"] for t in data.get("tests", []) if t.get("requirement") == rid],
                evidence=[e["id"] for e in data.get("evidence", []) if e.get("requirement") == rid],
            )
        )
    return rows


def format_matrix(rows: list[TraceRow]) -> str:
    headers = ["Requirement", "Control", "Tests", "Evidence", "Status"]
    table = [
        [
            r.requirement,
            r.control or MISSING,
            ", ".join(r.tests) or MISSING,
            ", ".join(r.evidence) or MISSING,
            "OK" if r.covered else "GAP",
        ]
        for r in rows
    ]
    widths = [max(len(h), *(len(row[i]) for row in table)) for i, h in enumerate(headers)]

    def line(cells: list[str]) -> str:
        return "  ".join(c.ljust(w) for c, w in zip(cells, widths)).rstrip()

    out = [line(headers), line(["-" * w for w in widths])]
    out += [line(row) for row in table]
    covered = sum(r.covered for r in rows)
    gaps = len(rows) - covered
    out.append("")
    out.append(f"{covered}/{len(rows)} covered, {gaps} gap{'s' if gaps != 1 else ''}")
    return "\n".join(out)
