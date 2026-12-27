"""Inspect a synthetic observation through one person's eyes, without a model."""
import argparse
import json
from pathlib import Path

from ember_v1.human_encoding import encode_view
from ember_v1.human_view import HumanObserver, ViewConfig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--person", default="P10", help="active person ID (P10 or P2)")
    parser.add_argument("--radius", type=int, choices=range(1, 16), default=4)
    parser.add_argument("--no-hints", action="store_true", help="omit the rule-based route estimate")
    args = parser.parse_args()
    observation = json.loads(Path(__file__).with_name("observation.json").read_text(encoding="utf-8"))
    observer = HumanObserver(ViewConfig(radius=args.radius, hints=not args.no_hints))
    views = observer.observe(observation)
    if args.person not in views:
        parser.error(f"choose an active person from {', '.join(sorted(views))}")
    print(encode_view(views[args.person]))


if __name__ == "__main__":
    main()
