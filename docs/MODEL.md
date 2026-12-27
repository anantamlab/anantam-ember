# Model card: EMBER

[Documentation](README.md) / Model card

EMBER is a fire evacuation **decision model** built on Qwen3.5-2B. It reads a map of a simulated building and decides the next move for each person inside. This card covers the [five models you can download](CHECKPOINTS.md).

> [!WARNING]
> EMBER works in simulation only. It has no validation for real buildings, real people or emergency guidance.

## What it reads

- The step number and the size of the building
- The rules, such as how the fire spreads and who wins when two people choose the same cell
- A map of walls, exits, fire and people
- The position of each person who needs a decision

It can’t see the random numbers that decide where the fire spreads next. You can print the exact input with `ember-v1 encode examples/observation.json`.

## What it decides

For each active person, EMBER scores five moves in this order: east, north, south, stay, west. The highest score wins. If two moves tie, the alphabetically first one wins. The simulator then moves everyone at once.

## Model details

| Part | Value |
| --- | --- |
| Base model | `unsloth/Qwen3.5-2B` at `fffbc0d8711cf87df6d1f97938c5e50ef94aadc7`, kept frozen |
| Trained parts | LoRA adapter (rank 16, alpha 16) and the Clef decision head |
| Input limit | 16,384 tokens |
| Group size | Up to 100 people per input. Larger crowds are split. |
| V1 training data | 23,913 examples from 58 building families, chosen from planner demonstrations |
| V1 validation data | 2,130 examples from 6 other families |
| V1 training length | About 128.7 million tokens and 3,580 steps |

## Results

Each table covers different buildings and people, so compare numbers only inside one table.

**Run 19 · 148 matched cases**

| Who made the decisions | Evacuated |
| --- | ---: |
| Base model, before training | 2.54% |
| V1 | 15.16% |
| V1 with illegal moves filtered out | 23.46% |
| V1 with the filter and conflict repair | 27.37% |

**Run 22 · 473 people**

| Model | Evacuated | Casualties | Unresolved |
| --- | ---: | ---: | ---: |
| V1 | 197 | 114 | 162 |
| R22 PPO | 193 | 114 | 166 |
| R22 PPO + CF | 197 | 104 | 172 |

An unresolved person is still inside when time runs out. See [every experiment](EXPERIMENTS.md) for the full record, including R20 and R21.

## Known limits

- **It walks into things.** Both R22 models had more than 81% of their attempted moves blocked. About half of all attempts hit a wall or the edge of the map.
- **Raw decisions aren’t filtered.** A valid move name can still be a blocked move. Filtering out illegal moves raised V1 from 15.16% to 23.46% in Run 19.
- **Trial-and-error training didn’t clearly help.** No run established that it gets more people out than V1.
- **The simulation is simple.** It has no smoke, heat, panic or human judgement.
- **The final evaluation is still sealed.** These results come from development experiments.
