# EMBER with a human view

[Documentation](README.md) / Model card

[Download the five full-map policies](CHECKPOINTS.md) or read on for the separate partial-view experiment.

The selected policy makes one choice for one simulated person at a time. Every active person gets a choice before the simulator resolves the step. The five output options, in model order, are east, north, south, stay and west.

## Inputs

At the default radius of four cells the person sits at the centre of a 9 × 9 window. Walls obscure cells. Memory retains previously seen terrain and exits. It does not keep a record of other people’s past locations.

The model also sees movement rules, the last action and its outcome, the four neighbouring cells and a route hint. A planner computes that hint from the person’s knowledge. Even when the model acts without a legal-move filter, the hint remains. The model sees no global coordinates, building dimensions or simulator seed.

## Which model?

| Component | Recorded value |
| --- | --- |
| Base | `unsloth/Qwen3.5-2B` at `fffbc0d8711cf87df6d1f97938c5e50ef94aadc7` |
| Trained components | Low-rank adaptation (LoRA) and a five-option Clef decision head |
| Supervised parent | `s0`, trained to imitate a planner with the same view |
| Selected actor | `human-pov-ppo-llm-u20`, update 20 of 64 |
| Actor file table SHA-256 | `fa49b0d765ea545fde6ea72d63885fbbdf4639a1db5f0d5bd6e6dd8a7ba6d04f` |

The human-view checkpoint and training rows are unavailable for download. [Recorded inference file hashes](../examples/human-view-identity.json) identify the original model. See the [imitation code](../src/ember_v1/human_dagger.py), [PPO implementation](../src/ember_v1/human_ppo.py) and [training settings](../data/rl/human-view-settings.json). The archived actor lacks the critic and optimizer state needed to resume training exactly.

## How to read the results

The team chose the checkpoint on one set of scenarios, froze it, then used a separate reporting set once. [The outcome counts](../examples/results.json) cover 352 people across 32 families, with at most 48 steps. A family groups related building layouts. The report counts people, so larger crowds carry more weight.

To compute utility, subtract two points per casualty and 0.75 points per unresolved person from the evacuation count. Divide by the number of people. For the raw model, `(303 - 2 × 27 - 0.75 × 22) / 352 = 0.660511`. Both the model and the teacher evacuated 86.08%. The model had one fewer casualty and one more unresolved person.

About 21.20% of the raw model’s attempted moves were blocked. None hit a wall or crossed a boundary. A move can still fail because another person occupies the destination.

## Open questions

- Would the policy still find exits without the route hint? Removing it from the sample changes the input. It does not measure model performance.
- Would the selected policy beat its supervised parent on fresh scenarios? Only the selection set included that comparison.
- Would another training seed give the same result? The experiment used one.

The simulation does not model panic or smoke-limited visibility. These results cannot establish real-world safety or performance on EMBERBench. See [experiments and failures](EXPERIMENTS.md) for the differences between the older full-map task and this one.
