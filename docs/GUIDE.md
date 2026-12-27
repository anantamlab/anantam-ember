# Follow one decision

[Documentation](README.md) / Walkthrough

See what the decision model reads, how a decision is asked and where to find the code. Everything on this page runs on a CPU without a trained model.

[Set up the repository](../README.md#run-it-locally) first.

## 1. See what the model reads

```sh
ember-v1 encode examples/observation.json
```

```text
STEP=8 SIZE=5x6
RULES={"conflict_resolution":"lowest_id_wins","enter_fire":"blocked", …}
EXITS=E1@0,3;E2@4,5
GRID #=wall F=fire P=active E=exit .=empty
F..E..
F#....
.#.PP.
......
.....E
ACTIVE_PEOPLE=2
PERSON P10 @ 2,3
PERSON P2 @ 2,4
```

| Line | What it tells the model |
| --- | --- |
| `STEP`, `SIZE` | It’s step 8, in a building of 5 rows and 6 columns. |
| `RULES` | How fire spreads and how conflicts are settled. The full line is longer than shown here. |
| `EXITS` | Exit `E1` is at row 0, column 3. Exit `E2` is at row 4, column 5. |
| `GRID` | The map. North is at the top, and counting starts at 0. |
| `PERSON` | Each person who needs a decision, with their row and column. |

The room also has a person `P3`, who has already evacuated. The model doesn’t need to decide for them, so they aren’t in the text.

## 2. Change how the room is written

| Run | What changes |
| --- | --- |
| `ember-v1 encode examples/observation.json --mode coords` | Walls and fire become lists of positions instead of a drawing. |
| `ember-v1 encode examples/observation.json --local-neighbors` | Each person’s line also names what is north, south, east and west of them. |

The five models you can download use the drawn map.

## 3. See how a decision is asked

```sh
ember-v1 prepare examples/teacher_trace.json --question-style compact
```

This prints one training example. It contains the room (`state`), one multiple-choice question per person (`questions`) and the example answer (`gold`):

```json
{"P10": "north", "P2": "south"}
```

During training, the model learns to score the example answer higher. When it runs, it picks the move with the highest score for each person.

## 4. Find the code

| Question | Start here |
| --- | --- |
| Who gets a decision? | [Observation validation](../src/ember_v1/contract.py) |
| What text reaches the model? | [`encode_observation`](../src/ember_v1/encoding.py) |
| How does a trained model decide? | [`decide.py`](../examples/decide.py) and [`StudentPolicy`](../src/ember_v1/student_run.py) |
| What happens when moves conflict? | [Movement rules](../src/ember_v1/sim/movement.py) and [the simulator](../src/ember_v1/sim/simulator.py) |
| How did the model learn from planners? | [Supervised training](../src/ember_v1/student_train.py) |
| How did it learn by trial and error? | [PPO](../src/ember_v1/rl_ppo.py) and [online training](../src/ember_v1/rl_online.py) |

## 5. Check a published result

```sh
python blog/read_results.py
```

This recalculates the EMBER2 [Phase 8 and Phase 9 results](EXPERIMENTS.md#phase-8--does-recovery-hold-up) from the recorded totals. It doesn’t run a new evaluation. For Phase 8 you should see 208 more people evacuated and 227 fewer deaths.

## Terms used in the reports

**People and outcomes**

- An **active** person is still inside and needs a decision.
- An **unresolved** person is still inside when time runs out.

**Making decisions**

- A **decision model** scores a fixed set of choices and returns one of them. It doesn’t write free text.
- A **policy** is anything that chooses moves, such as a planner or a trained model.
- A **mask** removes illegal moves before the policy chooses. Decisions made without a mask are **raw**.

**Training**

- A **teacher** is a planner that provides examples for a **student** model to learn from.
- **Supervised learning**, or imitation, means copying the teacher’s examples.
- **DAgger** stands for dataset aggregation. The student acts, and the teacher labels what it should have done in the situations it reached.
- **PPO** stands for proximal policy optimization. It is a reinforcement learning method: the model tries moves in the simulator and learns from the outcome.
- A **counterfactual** (CF) comparison replays one moment with a different move to see what would have changed.

**Testing**

- A **family** is a group of related building layouts. Keeping a family together stops near-copies of a training building from appearing in a test.
- A **selection panel** is a set of scenarios used to choose a model.
- A **report panel** is a separate set used to measure the chosen model.
- The **sealed** evaluation is a final held-out set that remains unopened.
