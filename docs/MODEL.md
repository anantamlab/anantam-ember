# Model card: EMBER with a human view

[Documentation](README.md) / Model card

This model chooses a move for one simulated person at a time, using only what that person can see and remember. In its reported test it evacuated 303 of 352 people, the same number as the rule-based planner that taught it.

The weights aren’t available for download. For models you can run, see the [five full-map checkpoints](CHECKPOINTS.md).

> [!WARNING]
> This is research software for simulated environments. It has no validation for real buildings, real people or emergency guidance.

## What the model sees

- **Nearby cells.** The person stands at the centre of a 9 × 9 window, which is a sight radius of four cells. Walls hide the cells behind them.
- **Memory.** Terrain and exits seen earlier stay in the input. Other people’s past locations don’t.
- **Immediate surroundings.** The input lists the four neighbouring cells, the person’s last action and what happened.
- **Movement rules.** The input states the rules of the simulation.
- **A route hint.** A planner estimates routes from what the person knows. The hint stays in the input even when no filter removes illegal moves.

The model never sees global coordinates, building dimensions or the simulator’s random seed.

## What it decides

The model scores five options in this order: east, north, south, stay, west. Every active person gets a choice before the simulator resolves the step.

## Model details

| Component | Recorded value |
| --- | --- |
| Base model | `unsloth/Qwen3.5-2B` at `fffbc0d8711cf87df6d1f97938c5e50ef94aadc7` |
| Trained parts | Low-rank adaptation (LoRA) and a five-option Clef decision head |
| Supervised parent | `s0`, trained to imitate a planner with the same view |
| Selected checkpoint | `human-pov-ppo-llm-u20`, update 20 of 64 |
| Checkpoint file table SHA-256 | `fa49b0d765ea545fde6ea72d63885fbbdf4639a1db5f0d5bd6e6dd8a7ba6d04f` |

The [imitation code](../src/ember_v1/human_dagger.py), [PPO implementation](../src/ember_v1/human_ppo.py) and [training settings](../data/rl/human-view-settings.json) are in this repository. The checkpoint and training rows aren’t. The [recorded file hashes](../examples/human-view-identity.json) identify the original model. The archived checkpoint lacks the critic and optimizer state needed to resume training exactly.

## Results

We chose the checkpoint on one set of scenarios, froze it, then tested it once on a separate reporting set. That set covers 352 people in 32 families, with a limit of 48 steps. A family is a group of related building layouts.

| Decision maker | Evacuated | Casualties | Still inside | Utility |
| --- | ---: | ---: | ---: | ---: |
| Learned model, raw | 303 (86.08%) | 27 | 22 | 0.6605 |
| Learned model, illegal moves filtered out | 303 (86.08%) | 27 | 22 | 0.6605 |
| Rule-based teacher | 303 (86.08%) | 28 | 21 | 0.6570 |
| Random legal moves | 99 (28.12%) | 132 | 121 | −0.7266 |

**Utility** combines the three outcomes. Start with the number evacuated, subtract 2 for each casualty and 0.75 for each person still inside, then divide by the number of people. For the raw model, that is `(303 - 2 × 27 - 0.75 × 22) / 352 = 0.660511`.

The totals count people, so scenarios with larger crowds carry more weight. You can check every figure against the [outcome counts](../examples/results.json).

### Blocked moves

About 21.20% of the raw model’s attempted moves were blocked. None of them hit a wall, a boundary or fire. Every block came from other people: an occupied cell, a competing claim or a closed loop of people trying to take each other’s cells. The teacher had a similar rate, at 20.79%.

## What we don’t know yet

- **Does it depend on the route hint?** We haven’t tested the model without it. Removing the hint in the CPU example changes the input but doesn’t measure performance.
- **Did reinforcement learning help?** We compared the selected model with its supervised parent only on the selection scenarios, not on fresh ones.
- **Would another training seed agree?** We used one.

## Limits

The simulation doesn’t model panic or smoke that limits visibility. These results say nothing about real-world safety and don’t establish performance on EMBERBench. They also can’t be compared directly with the full-map results. [Experiments and failures](EXPERIMENTS.md) explains how the two tasks differ.
