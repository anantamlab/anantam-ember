# Working on EMBER

This repository contains EMBER decision models. See the [checkpoint guide](docs/CHECKPOINTS.md) for model downloads. Start with the [documentation](docs/README.md) and the [model card](docs/MODEL.md). Keep examples self-contained and use synthetic rooms in tests.

## Test before pushing

1. Use Python 3.11 and install `python -m pip install -e ".[test]"`. The optional PPO tests also need PyTorch. The CPU release check used PyTorch 2.8.0.
2. Run focused tests while editing. Keep failing results and fix the cause. Never remove, skip or weaken a test to get a pass.
3. Commit first. On a clean tree run `python scripts/verify_local.py run --with-slow` before a release or changes to simulation, generators, teachers, collection, expansion or training pipelines. For other changes the default tier, `python scripts/verify_local.py run`, suffices. Use the activated Python 3.11 environment.
4. Check `python scripts/verify_local.py status`. Push only a verified PASS with `EMBER_VERIFY_REQUIRE=3.11`. Include the SHA, Python version, tier, all test counts and exit code in the pull request. Preserve the local log. GitHub Actions stays disabled.

## Research integrity

Keep training, selection and reporting scenarios separate. The simulator must stay independent of any hidden evaluator. Never put private simulator state into policy inputs. Keep weights, raw data and credentials out of Git.

For work on the original research campaign, collection, GPU training and cloud jobs require a frozen plan and explicit owner authorization. No prior attempt may be restarted under a new checkout. The final panel stays sealed. The public snapshot provides no access to those resources.
