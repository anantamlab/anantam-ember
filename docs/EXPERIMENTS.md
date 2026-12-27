# Experiments and failures

[Documentation](README.md) / Experiments

This is the history of the experiments that led to EMBER’s current models, including the ones that failed. If a term is new to you, check the [glossary](GUIDE.md#terms-used-in-the-reports). For the same story told at a slower pace, read the [research article](../blog/README.md).

| Stage | Question | Answer |
| --- | --- | --- |
| [Input size](#the-map-didnt-fit) | Can one input hold a crowd of 200? | No. The questions alone exceeded the limit. |
| [Teachers](#which-planner-should-teach-the-model) | Does a more complex planner beat T1? | Not by the criteria we set. T1 remained the reference. |
| [Run 19](#run-19--what-did-external-rules-add) | How much comes from the model and how much from added rules? | The model evacuated 15.16% alone and 27.37% with added rules. |
| [Run 20](#run-20-and-the-five-failed-attempts) | Can we train with reinforcement learning and reload the result exactly? | Yes, on the sixth attempt. The evacuation rate didn’t change. |
| [Run 21](#run-21--would-a-longer-run-help) | Does a longer run help? | No. It tied with the supervised model again. |
| [Run 22](#run-22--what-if-the-model-could-compare-alternative-decisions) | Does comparing alternative moves help? | It recorded fewer casualties than PPO alone, with no established gain in evacuations. |
| [Human view](#what-changed-when-each-person-had-a-view) | What if the model sees only what one person sees? | It evacuated as many people as its teacher. [Blocked moves](#where-the-model-still-gets-stuck) remain. |

**Don’t read the percentages as a progress curve.** The buildings, the populations and the information given to each policy changed between experiments. Compare results only within the same section.

## The map didn't fit

In our input-size test, called P0B, the model had to answer one question for every active person. The input limit was 16,384 tokens.

- **At 200 people,** the full record took 28,294 tokens, so the encoder skipped it. The compact questions alone took 25,845 tokens, and even a stripped-down version took 18,733.
- **At 120 people,** the encoder silently shortened the map. Our reference check caught it.

We then split the questions across several rows and repeated the full map in each. In 90 synthetic episodes the software kept track of everyone, but groups that planned independently got in each other’s way.

### Did reserving destinations help?

It stopped the collisions between groups, but more people died or stayed inside. In a follow-up of 400 runs, each group could see the destinations that earlier groups had claimed. A rule-based planner stood in for the model.

Each row below adds up ten synthetic scenarios. The last column counts the extra casualties and unresolved people compared with planning for the whole crowd at once.

| People | Group size | Blocks between groups, before → after | Extra people lost or unresolved after reservations |
| ---: | ---: | ---: | ---: |
| 100 | 50 | 702 → 0 | 123 |
| 110 | 50 | 1,105 → 0 | 55 |
| 200 | 80 | 2,131 → 0 | 125 |

With 200 people in groups of 100, all ten reservation cases exceeded the supported limit and the system rejected them. These tests measured the stand-in planner, so they don’t estimate the learned model’s accuracy.

## Which planner should teach the model?

Five rule-based planners, which we call teachers, proposed moves.

| Teacher | Approach |
| --- | --- |
| T0 | Follows short paths |
| T1 | Accounts for congestion |
| T2 | Simulates possible futures |
| T3 | Explores routes with an ant-colony algorithm |
| T4 | Gives priority according to risk |

The independent comparison covered 24 families with three scenarios each. T1 recorded 435 casualties, T2 recorded 428 and T4 recorded 419. Neither T2 nor T4 met the replacement criteria we had set in advance. T2 also exceeded its compute allowance, using 7,555.2 seconds against a limit of 7,200. T1 remained the reference planner.

<details>
<summary>Why did the first two T4 pilots stop?</summary>

The first version failed a check of how reservations worked. If someone couldn’t leave a cell, their decision to stay could overwrite an earlier claim on it. The simulator then blocked the earlier move. We reproduced the problem by replaying 3,755 pilot decisions.

The repair rolled back conflicting plans and searched again, which used up the shared search budget in dense rooms. Two variants fell back to a default action on 19.1% and 18.5% of decisions, against a limit of 5%. We stopped before the planned comparison. A later version, T4 v1.2, passed its 74-case pilot and qualified for independent testing.

</details>

### Learning from several teachers

For the next dataset, P1-17, we collected 189 groups with one episode from each of the five teachers. Replaying the stored actions reproduced every group. Generating the actions again matched only seven of eight sampled groups, because T2 sometimes hit its time limit and the same search could stop at a different point.

Of 46,852 records, 26,043 examples qualified for supervised training. Two scenarios had no qualifying demonstration. In those scenarios, no single teacher had both the fewest casualties and the fewest casualties plus unresolved people.

In a separate test, we changed the opening move and let either T1 or T4 finish the episode. One opening came out ahead in 21 of 90 comparisons with T1, but in only eight with T4. The better opening depended on who took over, so we gave these preference records no weight in training.

## One model for the whole crowd

The original model saw the full public map and chose moves for the whole group. Runs 19 to 22 used that task. The later human-view model works from different inputs.

### Run 19 · What did external rules add?

Training helped, and so did rules added at decision time. All four rows cover the same 148 cases.

| Who chose the moves | Evacuated |
| --- | ---: |
| Base model, before training | 2.54% |
| Supervised model (V1) | 15.16% |
| V1 with illegal moves filtered out | 23.46% |
| V1 with the filter and conflict repair | 27.37% |

Only the second row measures what V1 learned on its own.

### Run 20 and the five failed attempts

The sixth attempt completed 64 episodes and 141 optimizer steps. Gradients reached the trainable weights, and the saved checkpoint reloaded exactly. The original and updated models both evacuated 55.81% of people on 16 development families.

| Attempt | What went wrong | What we did |
| --- | --- | --- |
| 1 | Windows and Linux handled line endings differently. | Made the verifier check the committed file bytes. |
| 2 | The cached-model check called the wrong helper. | Corrected the call before loading the model. |
| 3 | GPU memory approached 32 GB, and the fourth update slowed sharply. | Stopped the run, then used smaller batches with two environments at a time. |
| 4 | The same weights gave different action probabilities when gradient tracking changed. The joint log probability differed by up to 0.002176. | Used the same forward computation for collection and optimization, and excluded the earlier partial updates. |
| 5 | After 64 episodes, scores from the reloaded model differed by 0.015649. The save step had rounded the decision head to lower precision. | Saved 32-bit weights and checked a reload before training. |

### Run 21 · Would a longer run help?

It didn’t. The third attempt completed 1,024 episodes, and the selected checkpoint at update 96 tied with the supervised model at 174 of 358 people evacuated.

The model did change its moves, but not for the better. Repeated ineffective moves rose from 3,597 to 3,774, and wall blocks rose from 1,932 to 2,149.

The first two attempts stopped before any GPU work. In the first, a room lacked capacity. In the second, a rotated or reflected layout duplicated another one. After that, the generator checked for both problems first.

### Run 22 · What if the model could compare alternative decisions?

We saved a simulator state, tried alternative moves from it under matched fire conditions and let a fixed planner finish each branch. Only 26 of 108 states produced a useful comparison. Training reused those states for 418 auxiliary steps.

| Policy, tested on the same 473 people | Evacuated | Casualties | Unresolved |
| --- | ---: | ---: | ---: |
| Original supervised model | 197 | 114 | 162 |
| PPO only | 193 | 114 | 166 |
| PPO with alternative-move comparisons | 197 | 104 | 172 |

Compared with PPO alone, adding the comparisons gave ten fewer casualties, four more evacuations and six more people still inside.

| Change relative to PPO alone | Paired 95% interval, percentage points |
| --- | ---: |
| Casualties | −3.96 to −0.39 |
| Evacuations | −1.86 to +3.48 |

The evacuation interval includes zero, so a real gain isn’t established. The selection rule had already chosen PPO-only update 16, and the report didn’t change that choice.

<details>
<summary>What went wrong during Run 22?</summary>

The first attempt failed when two backward passes tried to reuse one computation graph. We gave the diagnostic and the training update separate graphs. Later, a replay check matched only when it used the same four CPU threads as training.

</details>

## What changed when each person had a view?

Both models trained in Run 22 still had more than 81% of their attempted moves blocked, and about half of all attempts hit a wall or boundary. So we redesigned the input. The human-view model reads its neighbouring cells, its last move and the outcome of that move directly. Its rule-based teacher uses the same limited information.

1. **Imitation.** The first round produced 43,019 training rows. In the next round, the student agreed with the teacher on 20,358 of 20,386 decisions it made on its own. That passed the 99% threshold for stopping, so we kept the original supervised student, `s0`.
2. **A small CPU model first.** We tested the method on a small model for 200 updates and 3,200 episodes. The selected update scored 0.6863 for utility on the selection panel. The teacher scored 0.7047.
3. **The language model.** Replay error reached 0.001502 against a limit of 0.001, because regrouping padded examples changed low-precision probabilities. Keeping the original sampling groups together brought the maximum replay error to zero.
4. **Selection.** After 64 updates, the rule picked update 20. On the selection panel of 353 people, evacuations rose from 311 to 312 and casualties fell from 27 to 24 compared with `s0`. We froze that checkpoint before opening the separate report panel.

## Where the model still gets stuck

On the [report panel of 32 families](MODEL.md#results), the raw model evacuated 303 of 352 people. Of its 3,872 attempted moves, 821 were blocked.

| Why the move was blocked | Moves |
| --- | ---: |
| Someone occupied the destination | 386 |
| Several people claimed the same cell | 285 |
| A closed loop of people tried to take each other’s cells | 150 |
| Wall, boundary or fire | 0 |

Filtering out illegal moves left the totals unchanged. What remains is a coordination problem.

Two questions matter most from here:

- **How much does the route hint contribute?** We haven’t tested the model without it.
- **Did reinforcement learning improve on `s0`?** The report didn’t include `s0`, so it can’t say.

Answering either one needs fresh scenarios. We used the report panel once, and the final evaluation remains sealed.
