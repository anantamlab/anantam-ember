# EMBER documentation

| I want to… | Start here |
| --- | --- |
| Try one decision | [Interactive README](../README.md#try-a-decision) |
| Understand a person’s view | [Walkthrough and glossary](GUIDE.md) |
| Check the results and limits | [Model card](MODEL.md) and [aggregate counts](../examples/results.json) |
| See what went wrong | [Experiments and failures](EXPERIMENTS.md) |
| Change the code | [Contributing](../CONTRIBUTING.md) and [local verification](../AGENTS.md) |
| Report a vulnerability | [Security](../SECURITY.md) |

## What ships in this snapshot

The package includes the simulator, scenario generators, planners, partial-view observer, model adapters and reinforcement learning code. The CPU example uses a synthetic observation. [Aggregate results](../examples/results.json) are an extract of the completed human-view report. See [the experiment history](EXPERIMENTS.md) for the earlier full-map work.

The snapshot excludes private development history, workstation logs, authorization records, collection tools tied to the original host, training runs and model weights. Historical runners and audit modules can reference inputs outside this distribution. Only the public examples and self-contained tests are intended to run from this checkout. The original development suite also covers operations and private evidence.

The [T2 configuration](P1_T2_ROLLOUT.md) records the settings checked by the rollout planner tests.
