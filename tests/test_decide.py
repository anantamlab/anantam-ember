"""Public checkpoint integrity and the model decision interface."""
import hashlib
import json
from pathlib import Path
import runpy
import zipfile

import pytest

from ember_v1.student_train import MockDecisionAdapter, config_from_protocol, load_protocol

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
demo = runpy.run_path(str(EXAMPLES / "decide.py"))


def test_inference_returns_only_active_people():
    obs = json.loads((EXAMPLES / "observation.json").read_text())
    cfg = config_from_protocol(load_protocol())
    actions = demo["decide"](MockDecisionAdapter(), cfg, obs)
    assert set(actions) == {"P10", "P2"}
    with pytest.raises(ValueError):
        demo["decide"](MockDecisionAdapter(), cfg, dict(obs, seed=0))


def test_verify_only_extracts_known_weights(tmp_path):
    archive = tmp_path / "model.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("weights", b"fixture")
        z.writestr("../ignored", b"unsafe")
    entry = {"sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
             "files": {"weights": hashlib.sha256(b"fixture").hexdigest()}}
    dest = tmp_path / "out"
    dest.mkdir()
    assert demo["extract_verified"](archive, dest, {"fixture": entry}) == entry
    assert (dest / "weights").read_bytes() == b"fixture"
    assert not (tmp_path / "ignored").exists()
    archive.write_bytes(b"damaged")
    with pytest.raises(ValueError, match="Unknown checkpoint"):
        demo["extract_verified"](archive, dest, {"fixture": entry})
