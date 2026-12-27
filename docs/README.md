# EMBER documentation

EMBER is a fire evacuation decision model. New here? [Try a decision](../README.md#try-a-decision) in the main README first.

| I want to… | Go to |
| --- | --- |
| Download and run a trained model | [Checkpoint guide](CHECKPOINTS.md) |
| Follow one decision through the code | [Walkthrough and glossary](GUIDE.md) |
| Know what the model reads, decides and gets wrong | [Model card](MODEL.md) |
| See every experiment and its results | [Experiments and results](EXPERIMENTS.md) |
| Read the story behind the research | [Two people. One doorway. Who moves first?](../blog/README.md) |
| Look up the T2 planner’s settings | [T2 rollout planner](P1_T2_ROLLOUT.md) |
| Change the code | [Contributing guide](../CONTRIBUTING.md) and [test policy](../AGENTS.md) |
| Report a vulnerability | [Security policy](../SECURITY.md) |

## What’s included

- The simulator, scenario generators and rule-based planners
- The model adapters, supervised training code and reinforcement learning code
- A synthetic sample room that runs on a CPU
- Five trained decision models, available as [release downloads](CHECKPOINTS.md)

## What’s not included

- Raw training runs, workstation logs and authorization records
- Private development history and collection tools tied to the original machine
- The EMBER2 models

Only the public examples and self-contained tests are meant to run from this checkout. Some historical runners and audit modules refer to files that aren’t in this repository, so expect them to fail here. The original development suite also covered operations and private evidence.
