# Contributing to EMBER

Thanks for helping to improve EMBER. If this is your first change, [run the CPU example](README.md#run-it-locally), then add a small case you find interesting. For example, show a wall hiding an exit or two people trying to enter the same cell. Use a small synthetic room and describe what you expected to happen.

Found a security problem? Follow the [security policy](SECURITY.md) instead of opening a public issue or pull request.

## Before you start

Read the [test policy and research rules](AGENTS.md). Three rules protect the experiments:

- Keep scenario seeds, hidden state and future outcomes out of the model’s input.
- Keep evaluation data out of training.
- Never include access tokens, private checkpoints, raw logs or data from sealed evaluations in a change.

## Test as you work

Use Python 3.11 in an activated virtual environment. Install the test dependencies, then run the tests closest to your change.

```sh
python -m pip install -e ".[test]"
python -m pytest -q tests/test_human_view.py
```

## Verify before you push

GitHub Actions doesn’t run these checks, so you need to run them on your machine.

1. Commit your changes locally. The verifier needs a clean commit.
2. Run the verifier.

   ```sh
   python scripts/verify_local.py run --python python
   python scripts/verify_local.py status
   ```

   Add `--with-slow` to the `run` command if your change needs the full tier. The [test policy](AGENTS.md#test-before-pushing) explains when it does.

3. Wait for `PASS`. If a test fails, keep the output, fix the problem and verify the new commit.
4. Set `EMBER_VERIFY_REQUIRE=3.11` in your shell, then push.

## Open a pull request

Explain what changed, why, and how to reproduce it. Mention any result you couldn’t reproduce. Then include these details from the verifier:

- commit SHA, Python version and tier
- counts for passed, failed, errors, skipped, expected failures and unexpected passes
- exit code
