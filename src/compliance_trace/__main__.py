"""CLI: python -m compliance_trace data/sample.yaml"""

import argparse
import sys

from compliance_trace.trace import build_matrix, format_matrix, load


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="compliance_trace", description="Print a compliance trace matrix.")
    parser.add_argument("path", help="YAML file with controls, requirements, tests and evidence")
    args = parser.parse_args(argv)

    rows = build_matrix(load(args.path))
    print(format_matrix(rows))
    # Exit 1 when any requirement is uncovered, so this can act as a check.
    return 0 if all(r.covered for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
