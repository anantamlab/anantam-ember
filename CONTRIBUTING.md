# Contributing to EMBER

Start with the [CPU example](README.md#run-it-locally). A useful first change might show a case where a wall hides an exit or where two people try to enter the same cell. Use a small synthetic room and describe what you expected to happen.

Read [AGENTS.md](AGENTS.md) before making changes. Keep scenario seeds, hidden state and future outcomes out of the model input. Keep evaluation data out of training. Never include access tokens, private checkpoints, raw logs or data from sealed evaluations in a patch.

## Local checks

Use Python 3.11 in an activated virtual environment. Run the tests closest to your change as you work.

```sh
python -m pip install -e ".[test]"
python -m pytest -q tests/test_human_view.py
```

Commit the changes locally. Before pushing, run the verifier on the clean commit. For the full tier add `--with-slow` to the run command. Follow [the test policy](AGENTS.md) for when that tier applies.

```sh
python scripts/verify_local.py run --python python
python scripts/verify_local.py status
```

Wait for PASS. If a test fails, keep the output, fix the problem and verify the new commit. GitHub Actions does not run these checks. Set `EMBER_VERIFY_REQUIRE=3.11` in your shell before pushing.

In your pull request, explain what changed and how to reproduce it. Include the verified commit, Python version, tier, pass and failure counts, errors, skips, expected failures, unexpected passes and exit code. Describe any result you could not reproduce. Use [private reporting](SECURITY.md) for security concerns.
