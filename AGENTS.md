# Working on EMBER

These rules apply to everyone who changes this repository, including coding agents. For background, read the [documentation](docs/README.md) and the [model card](docs/MODEL.md). For model downloads, see the [checkpoint guide](docs/CHECKPOINTS.md).

Keep examples self-contained and use synthetic rooms in tests.

## Test before pushing

1. **Set up.** Use Python 3.11 and run `python -m pip install -e ".[test]"`. The optional PPO tests also need PyTorch. The CPU release check used PyTorch 2.8.0.
2. **Test while you edit.** Run focused tests. If one fails, keep the result and fix the cause. Never remove, skip or weaken a test to get a pass.
3. **Commit, then verify.** Run the verifier on a clean tree in the activated Python 3.11 environment.

   | Change | Command |
   | --- | --- |
   | A release, or changes to simulation, generators, teachers, collection, expansion or training pipelines | `python scripts/verify_local.py run --with-slow` |
   | Anything else | `python scripts/verify_local.py run` |

4. **Check the result.** Run `python scripts/verify_local.py status`. Push only a verified `PASS`, with `EMBER_VERIFY_REQUIRE=3.11` set.
5. **Report it.** In the pull request, include the SHA, Python version, tier, all test counts and exit code. Preserve the local log.

GitHub Actions stays disabled.

## Research integrity

- Keep training, selection and reporting scenarios separate.
- Keep the simulator independent of any hidden evaluator.
- Never put private simulator state into policy inputs.
- Keep weights, raw data and credentials out of Git.

These rules also apply to work on the original research campaign:

- Collection, GPU training and cloud jobs require a frozen plan and explicit owner authorization.
- Never restart a prior attempt under a new checkout.
- The final panel stays sealed.

The public snapshot provides no access to those resources.
