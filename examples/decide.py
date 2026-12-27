"""Check a downloaded EMBER checkpoint, then choose a move for each active person."""
import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

from ember_v1.contract import validate_actions, validate_observation
from ember_v1.student_run import StudentPolicy
from ember_v1.student_train import ClefLoraAdapter, config_from_protocol, load_protocol

HERE = Path(__file__).resolve().parent


def extract_verified(archive, destination, registry):
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        entry = next((m for m in registry.values() if m["sha256"] == digest), None)
        if entry is None:
            raise ValueError("Unknown checkpoint or damaged download. Download the ZIP again, "
                             "or compare its SHA-256 with examples/checkpoints.json.")
        stream.seek(0)
        with zipfile.ZipFile(stream) as source:
            for name, expected in entry["files"].items():
                if not name or Path(name).name != name or name in {".", ".."}:
                    raise ValueError("Invalid checkpoint filename")
                path = destination / name
                with source.open(name) as src, path.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
                with path.open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                        raise ValueError(f"Checksum mismatch for {name}")
    return entry


def decide(adapter, cfg, observation):
    obs = validate_observation(observation)
    actions = StudentPolicy(adapter, cfg, "ember").decide(obs).actions
    return validate_actions(obs, actions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="model ZIP from the GitHub release, still zipped")
    parser.add_argument("--observation", type=Path, default=HERE / "observation.json",
                        help="JSON file that describes the room (default: the sample room)")
    parser.add_argument("--verify-only", action="store_true", help="check the download on a CPU, then stop without loading the model")
    args = parser.parse_args()
    registry = json.loads((HERE / "checkpoints.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        checkpoint = Path(tmp)
        entry = extract_verified(args.archive, checkpoint, registry)
        if args.verify_only:
            print(f"Verified {entry['archive']} and {len(entry['files'])} inference files")
            return
        if entry["view"] != "joint":
            raise ValueError("This example expects a full-map EMBER checkpoint")
        obs = validate_observation(json.loads(args.observation.read_text(encoding="utf-8")))
        cfg = config_from_protocol(load_protocol())
        adapter = ClefLoraAdapter(cfg, checkpoint=checkpoint)
        print(json.dumps(decide(adapter, cfg, obs), sort_keys=True))


if __name__ == "__main__":
    main()
