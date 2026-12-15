"""Small reproducible command line; no external research code is executed."""

import argparse
import json

from .data import prepare


def main():
    parser = argparse.ArgumentParser(description="QICK subset baseline pipeline")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ["prepare", "run"]:
        command = commands.add_parser(name)
        command.add_argument("--config", default="configs/m1.json")
        command.add_argument("--cache", default="data/qick")
        if name == "prepare":
            command.add_argument("--workers", type=int, default=3)
        else:
            command.add_argument("--output", required=True)
    args = parser.parse_args()
    with open(args.config) as handle:
        config = json.load(handle)
    if args.command == "prepare":
        plan, evidence = prepare(config, args.cache, workers=args.workers)
        print("Source plan:", plan["plan_sha256"])
        print("Cached waveform bytes:", evidence["cached_waveform_bytes"])
    else:
        from .experiment import run
        result = run(config, args.cache, args.output)
        print("Report:", args.output + "/REPORT.md")
        for name, m in result["comparison"]["metrics_by_model"].items():
            print("%s: balanced fidelity %.4f%%" % (name, 100 * m["balanced_fidelity"]))


if __name__ == "__main__":
    main()
