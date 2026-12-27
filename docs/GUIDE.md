# Follow one decision

[Documentation](README.md) / [Quick start](../README.md#run-it-locally)

After installing the package, run `python examples/view.py --radius 2`. Each call uses the same [synthetic observation](../examples/observation.json) at step 8 with a fresh memory. The example never calls a trained model.

## Read the map

```text
..E..
#....
#.@P.
.....
....E
```

The top row is north. You are `@` and the other active person is `P`. The dot is open floor. A wall or the map edge appears as `#`. Fire appears as `F`. A question mark means the person has no information about that cell.

The first exit is two rows up. The second is two rows down and two columns right. Look for `EXITS -2,+0;+2,+2`. These offsets are relative to you. The input omits your absolute position.

## Change the observer

Run `python examples/view.py --radius 2 --person P2`. The neighbour now stands to your west. Try `--person P3` to see why the example rejects it. P3 already evacuated, so the simulator needs no decision for that person.

Run `python examples/view.py --radius 1`. Neither exit fits in the window. The hint switches to exploration. Adding `--no-hints` removes the entire ROUTE line. The original observation stays the same.

## Follow the Python calls

| Question | Start here |
| --- | --- |
| Who gets a decision? | [Observation validation](../src/ember_v1/contract.py) and [the example](../examples/view.py) |
| Which cells can I see or remember? | [HumanObserver and ViewConfig](../src/ember_v1/human_view.py) |
| What text reaches the model? | [encode_view](../src/ember_v1/human_encoding.py) |
| Who supplies the demonstration? | [The rule-based teacher](../src/ember_v1/human_teacher.py) |
| How do conflicting moves resolve? | [Movement rules](../src/ember_v1/sim/movement.py) and [the simulator](../src/ember_v1/sim/simulator.py) |
| How did the model learn? | [Imitation](../src/ember_v1/human_dagger.py) and [per-person reinforcement learning](../src/ember_v1/human_ppo.py) |

For memory across time, keep the same observer and pass the previous step record to its next observation. The [memory test](../tests/test_human_view.py) walks toward an exit and then back out of sight. It checks the result with memory switched on and off.

## Check a published result

Run this from the repository root in a Python shell. It reads the aggregate counts in [results.json](../examples/results.json). No new evaluation runs.

```python
import json
from pathlib import Path

report = json.loads(Path("examples/results.json").read_text())
for name, arm in report["arms"].items():
    assert arm["people"] == arm["evacuated"] + arm["casualties"] + arm["unresolved"]
    print(name, f'{arm["evacuated"] / arm["people"]:.2%}')
```

Three lines should show 86.08%. Random legal moves should show 28.12%. See the [model card](MODEL.md) for what the comparison can establish.

## Terms used in the reports

- A **policy** chooses an action from an observation. A **teacher** is a policy that supplies examples for another policy to learn from.
- **DAgger** stands for dataset aggregation. The student visits states and the teacher labels what to do there.
- **PPO** stands for proximal policy optimization. It changes action probabilities using rewards from simulated episodes.
- A **mask** removes disallowed moves before the policy chooses. A **route hint** estimates how far each choice would leave you from a goal.
- A **selection panel** helps choose a checkpoint. A separate **report panel** measures the chosen checkpoint once. The final held-out set stays sealed.
