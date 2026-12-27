# EMBER documentation

| I want to… | Start here |
| --- | --- |
| Download a trained model | [Weights and GPU inference](CHECKPOINTS.md) |
| Read the research journal | [Two people. One doorway. Who moves first?](../blog/README.md) |
| Try one decision | [Interactive README](../README.md#try-a-decision) |
| Understand a person’s view | [Walkthrough and glossary](GUIDE.md) |
| Check the results and limits | [Model card](MODEL.md) and [aggregate counts](../examples/results.json) |
| See what went wrong | [Experiments and failures](EXPERIMENTS.md) |
| Change the code | [Contributing](../CONTRIBUTING.md) and [local verification](../AGENTS.md) |
| Report a vulnerability | [Security](../SECURITY.md) |

## What ships in this snapshot

The package includes the simulator, scenario generators, planners, partial-view observer, model adapters and reinforcement learning code. The CPU example uses a synthetic observation. [Aggregate results](../examples/results.json) are an extract of the completed human-view report. See [the experiment history](EXPERIMENTS.md) for the earlier full-map work.

The snapshot excludes private development history, workstation logs, authorization records, collection tools tied to the original host, raw training runs and the human-view checkpoint. Five trained full-map checkpoints are available as [release downloads](CHECKPOINTS.md). Historical runners and audit modules can reference inputs outside this distribution. Only the public examples and self-contained tests are intended to run from this checkout. The original development suite also covers operations and private evidence.

The [T2 configuration](P1_T2_ROLLOUT.md) records the settings checked by the rollout planner tests.
