import argparse
import json
from pathlib import Path

import sparkoptimizer as so


def main() -> int:
    parser = argparse.ArgumentParser(prog="sparkoptimizer")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan")
    scan.add_argument("path")
    scan.add_argument("--format", choices=("terminal", "json"), default="terminal")

    explain = sub.add_parser("explain")
    explain.add_argument("plan")

    benchmark = sub.add_parser("benchmark")
    benchmark.add_argument("pipeline")

    args = parser.parse_args()

    if args.command == "scan":
        report = so.analyze(Path(args.path))
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            report.show()
        return 0

    if args.command == "explain":
        text = Path(args.plan).read_text(encoding="utf-8")
        print("Execution-plan explanation is available in the MVP only for static source findings.")
        print("Physical-plan details were not used to create savings estimates:")
        print(text[:4000])
        return 0

    print(
        "Benchmark MVP: use pytest benchmarks or Spark infrastructure for executable measurements."
    )
    print("No savings are claimed without measured execution metrics.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
