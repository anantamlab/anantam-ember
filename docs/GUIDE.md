# Follow one decision

[Documentation](README.md) / Walkthrough

See what one simulated person sees, change their view and find the code behind each step. This walkthrough runs on a CPU and never loads a trained model.

[Set up the repository](../README.md#run-it-locally), then run:

```sh
python examples/view.py --radius 2
```

Every run starts from step 8 of the same [synthetic room](../examples/observation.json), with nothing remembered from earlier steps.

## Read the map

```text
..E..
#....
#.@P.
.....
....E
```

North is at the top.

| Symbol | Meaning |
| --- | --- |
| `@` | You |
| `P` | Another active person |
| `E` | Exit |
| `.` | Clear floor |
| `#` | Wall or the edge of the map |
| `F` | Fire |
| `?` | A cell you know nothing about |

One exit is two rows up. The other is two rows down and two columns to the right. The output shows them as `EXITS -2,+0;+2,+2`, with rows first and columns second. The offsets are relative to you, because the input never includes your absolute position.

## Change the view

| Run | What changes |
| --- | --- |
| `python examples/view.py --radius 2 --person P2` | You become the other person, so your neighbour is now to the west. |
| `python examples/view.py --radius 1` | Neither exit is in view, so the hint switches from `exit` to `explore`. |
| `python examples/view.py --radius 2 --no-hints` | The `ROUTE` line disappears. |
| `python examples/view.py --person P3` | The example stops with an error. P3 has already evacuated and has no decision to make. |

The room itself stays the same each time.

## Find the code

| Question | Start here |
| --- | --- |
| Who gets a decision? | [Observation validation](../src/ember_v1/contract.py) and [the example](../examples/view.py) |
| Which cells can I see or remember? | [`HumanObserver` and `ViewConfig`](../src/ember_v1/human_view.py) |
| What text reaches the model? | [`encode_view`](../src/ember_v1/human_encoding.py) |
| Who provides the demonstrations? | [The rule-based teacher](../src/ember_v1/human_teacher.py) |
| What happens when moves conflict? | [Movement rules](../src/ember_v1/sim/movement.py) and [the simulator](../src/ember_v1/sim/simulator.py) |
| How did the model learn? | [Imitation](../src/ember_v1/human_dagger.py) and [per-person reinforcement learning](../src/ember_v1/human_ppo.py) |

To carry memory from one step to the next, keep the same observer and pass it the previous step record with the new observation. The [memory test](../tests/test_human_view.py) shows this. It walks toward an exit, walks back out of sight, then checks the result with memory on and off.

## Check a published result

Run this in a Python shell from the repository root. It recalculates the evacuation rates from the counts in [results.json](../examples/results.json). It doesn’t run a new evaluation.

```python
import json
from pathlib import Path

report = json.loads(Path("examples/results.json").read_text())
for name, arm in report["arms"].items():
    assert arm["people"] == arm["evacuated"] + arm["casualties"] + arm["unresolved"]
    print(name, f'{arm["evacuated"] / arm["people"]:.2%}')
```

Three lines should show 86.08%: the teacher and the learned model with and without a filter. Random legal moves should show 28.12%. The [model card](MODEL.md) explains what this comparison can and can’t establish.

## Terms used in the reports

**People and outcomes**

- An **active** person is still inside and needs a decision.
- An **unresolved** person is still inside when the step limit is reached.

**Choosing moves**

- A **policy** chooses an action from an observation.
- A **mask** removes disallowed moves before the policy chooses. Decisions made without a mask are **raw**.
- A **route hint** estimates how many steps each choice would leave between you and a goal.

**Training**

- A **teacher** is a policy that provides examples for another policy, the **student**, to learn from.
- **DAgger** stands for dataset aggregation. The student acts, and the teacher labels what it should have done in the situations it reached.
- **PPO** stands for proximal policy optimization. It is a reinforcement learning method that adjusts action probabilities using rewards from simulated episodes.
- A **counterfactual** comparison replays one moment with a different action to see what would have changed.

**Testing**

- A **family** is a group of related building layouts. Keeping a family together stops near-copies of a training building from appearing in a test.
- A **selection panel** is a set of scenarios used to choose a checkpoint.
- A **report panel** is a separate set used once, to measure the chosen checkpoint.
- The **sealed** evaluation is a final held-out set that remains unopened.
