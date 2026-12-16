"""CLI: python -m compliance_trace data/sample"""

import argparse
import sys

from compliance_trace.trace import build_matrix, format_matrix, load


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="compliance_trace", description="Print a compliance trace matrix.")
    parser.add_argument("path", help="folder of CSV files with controls, requirements, tests and evidence")
    args = parser.parse_args(argv)

    try:
        data = load(args.path)
    except (FileNotFoundError, NotADirectoryError) as e:
        # Exit 2, not 1, so a bad path can't be mistaken for a trace gap.
        print(f"error: {e}", file=sys.stderr)
        return 2

    rows = build_matrix(data)
    print(format_matrix(rows))
    # Exit 1 when any requirement is uncovered, so this can act as a check.
    return 0 if all(r.covered for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
