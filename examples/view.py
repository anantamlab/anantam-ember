"""Show what one person sees in a synthetic room, as the text a model would read. No model runs."""
import argparse
import json
from pathlib import Path

from ember_v1.human_encoding import encode_view
from ember_v1.human_view import HumanObserver, ViewConfig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--person", default="P10", help="whose view to show: P10 or P2 (default: P10)")
    parser.add_argument("--radius", type=int, choices=range(1, 16), default=4, metavar="CELLS",
                        help="how far the person can see, from 1 to 15 cells (default: 4)")
    parser.add_argument("--no-hints", action="store_true", help="leave out the ROUTE line, which holds the planner's estimate")
    args = parser.parse_args()
    observation = json.loads(Path(__file__).with_name("observation.json").read_text(encoding="utf-8"))
    observer = HumanObserver(ViewConfig(radius=args.radius, hints=not args.no_hints))
    views = observer.observe(observation)
    if args.person not in views:
        parser.error(f"choose an active person from {', '.join(sorted(views))}")
    print(encode_view(views[args.person]))


if __name__ == "__main__":
    main()
