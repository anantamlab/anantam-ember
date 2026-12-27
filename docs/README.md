# EMBER documentation

New here? [Try a decision](../README.md#try-a-decision) in the main README, then follow it through the code with the [walkthrough](GUIDE.md).

| I want to… | Go to |
| --- | --- |
| Download and run a trained model | [Checkpoint guide](CHECKPOINTS.md) |
| Understand what one person sees | [Walkthrough and glossary](GUIDE.md) |
| Check the human-view results and their limits | [Model card](MODEL.md) and [aggregate counts](../examples/results.json) |
| Learn what we tried and what failed | [Experiments and failures](EXPERIMENTS.md) |
| Read the story behind the research | [Two people. One doorway. Who moves first?](../blog/README.md) |
| Look up the T2 planner’s settings | [T2 rollout planner](P1_T2_ROLLOUT.md) |
| Change the code | [Contributing guide](../CONTRIBUTING.md) and [test policy](../AGENTS.md) |
| Report a vulnerability | [Security policy](../SECURITY.md) |

## What’s included

- The simulator, scenario generators and rule-based planners
- The observer that works out what each person can see
- The model adapters, supervised training code and reinforcement learning code
- A synthetic sample room that runs on a CPU
- [Aggregate results](../examples/results.json) from the completed human-view report
- Five trained full-map checkpoints, available as [release downloads](CHECKPOINTS.md)

## What’s not included

- The human-view checkpoint and its training rows
- Raw training runs, workstation logs and authorization records
- Private development history and collection tools tied to the original machine

Only the public examples and self-contained tests are meant to run from this checkout. Some historical runners and audit modules refer to files that aren’t in this repository, so expect them to fail here. The original development suite also covered operations and private evidence.
