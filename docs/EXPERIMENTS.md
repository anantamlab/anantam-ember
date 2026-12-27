# Experiments and failures

[Documentation](README.md) / [Model card](MODEL.md) / [Outcome counts](../examples/results.json)

In one early test, sharing reservations between groups eliminated all 702 blocked moves between groups. Yet 123 more people died or remained inside than when one planner handled everyone. Fixing a collision counter didn’t solve the evacuation problem.

This history follows the experiments that led to the current person-by-person model. Each section gives the comparison for that experiment. The buildings, populations and information available to each policy changed between panels, so percentages across runs don’t form a learning curve.

[Input size](#the-map-didnt-fit) · [Teachers](#which-planner-should-teach-the-model) · [Full-map runs](#one-model-for-the-whole-crowd) · [Human view](#what-changed-when-each-person-had-a-view) · [Remaining failures](#where-the-model-still-gets-stuck)

## The map didn't fit

In the P0B test, the model had to answer one question for every active person. At 200 people the compact questions alone took 25,845 tokens. The full record took 28,294 against a limit of 16,384. The encoder skipped the row. At 120 people it silently shortened the map, which the reference check caught. Even stripped-down questions took 18,733 tokens at 200 people.

The team first split the questions across rows while repeating the full map. In 90 synthetic episodes the software could keep track of everyone, but groups that planned independently interfered with one another.

<details>
<summary>Did reserving destinations help? See the 400-run follow-up.</summary>

The follow-up used a rule-based planner as a stand-in for a model. Each group could see the destinations earlier groups had claimed. Each row below sums ten synthetic scenarios. The last column counts extra casualties plus unresolved people compared with planning for the whole crowd at once.

| People | Group size | Blocks between groups before → after | Extra people lost or unresolved after reservations |
| ---: | ---: | ---: | ---: |
| 100 | 50 | 702 → 0 | 123 |
| 110 | 50 | 1,105 → 0 | 55 |
| 200 | 80 | 2,131 → 0 | 125 |

With 200 people and groups of 100, all ten reservation cases exceeded the supported limit. The system rejected them. These tests measured the planner proxy. They give no estimate of the learned model’s accuracy.

</details>

## Which planner should teach the model?

Five automatic teachers proposed actions. T0 followed short paths, T1 accounted for congestion, T2 simulated possible futures, T3 explored routes with an ant-colony algorithm and T4 gave priority according to risk.

<details>
<summary>Why did the first two T4 pilots stop?</summary>

The first risk-priority planner failed a check of how reservations worked. When someone couldn’t vacate a cell, their decision to stay could overwrite an earlier claim. The simulator then blocked the earlier move. Replaying 3,755 pilot decisions reproduced the problem.

The repair rolled back conflicting plans and searched again. In dense rooms that used up the shared search budget. Two variants fell back to a default action on 19.1% and 18.5% of decisions against a 5% limit. The team stopped before the planned comparison. A later version, T4 v1.2, passed its 74-case pilot and qualified for independent testing.

</details>

The independent comparison covered 24 families with three scenarios each. T1 recorded 435 casualties, T2 recorded 428 and T4 recorded 419. Neither challenger met the predeclared replacement criteria. T2 also exceeded its compute allowance at 7,555.2 seconds against 7,200. T1 remained the reference planner.

### Learning from several teachers

The P1-17 collection verified 189 groups, each with five teacher episodes. Replaying the stored actions reproduced every group. Regenerating the actions matched seven of eight sampled groups. T2 sometimes hit its time limit, so the same search could end at a different point.

Of 46,852 records, 26,043 examples qualified for supervised training after selection. Two scenarios had no qualifying demonstration. No teacher simultaneously minimized casualties and the combined count of casualties plus unresolved people in those scenarios.

A separate test changed the opening move and let either T1 or T4 finish the episode. With T1, 21 of 90 comparisons favoured one opening. With T4, only eight did. The team gave these preference records zero training weight. The answer depended on who took over.

## One model for the whole crowd

The original model saw the public map and chose a joint set of moves. These four runs used that task. The current human-view model works with different inputs.

### Run 19 · What did external rules add?

On 148 matched cases, the untrained base evacuated 2.54% of people and the supervised model evacuated 15.16%. Filtering illegal moves raised the supervised result to 23.46%. Adding conflict repair raised it to 27.37%. Those last two measurements include extra rules at decision time.

### Run 20 and the five failed attempts

The sixth attempt completed 64 episodes and 141 optimizer steps. Gradients reached the trainable weights and the checkpoint loaded exactly. The original and updated models both evacuated 55.81% on 16 development families.

<details>
<summary>Why did it take six attempts?</summary>

| Attempt | What went wrong | What changed |
| --- | --- | --- |
| 1 | Windows and Linux interpreted line endings differently. | The verifier checked committed file bytes. |
| 2 | The cached-model check called the wrong helper. | The team corrected the call before loading the model. |
| 3 | GPU memory approached 32 GB and the fourth update slowed sharply. | The run stopped. Smaller batches processed two environments at a time. |
| 4 | The same weights produced different action probabilities when gradient tracking changed. The joint log probability differed by up to 0.002176. | Collection and optimization used the same forward computation. The earlier partial updates were excluded. |
| 5 | After 64 episodes, reloaded scores differed by 0.015649. The saver had rounded the decision head to lower precision. | The team used a save path that retained 32-bit weights and checked reloads before training. |

</details>

### Run 21 · Would a longer run help?

A room lacked capacity on the first attempt. A rotated or reflected layout duplicated another layout on the second. Both stopped before GPU work. The generator then checked capacity and layout overlap first.

Attempt three completed 1,024 episodes. The selected checkpoint at update 96 tied the supervised model at 174 of 358 evacuated. Repeated ineffective moves rose from 3,597 to 3,774. Wall blocks rose from 1,932 to 2,149. The model changed its moves without getting more people out.

### Run 22 · What if the model could compare alternative decisions?

The team tried alternative moves from the same simulator state with matched fire conditions. A fixed planner continued each branch. Just 26 of 108 states produced a useful comparison. Training reused those states for 418 auxiliary steps.

The first attempt failed when two backward passes tried to reuse a computation graph. The fix gave the diagnostic and the training update separate graphs. A later replay check also needed the same four CPU threads used during training.

| Policy on the same 473 people | Evacuated | Casualties | Unresolved |
| --- | ---: | ---: | ---: |
| Original supervised model | 197 | 114 | 162 |
| PPO only | 193 | 114 | 166 |
| PPO with alternative-action comparisons | 197 | 104 | 172 |

Compared with PPO alone, ten fewer casualties corresponded to four more evacuations and six more people still inside. The paired 95% interval for the casualty difference was −3.96 to −0.39 percentage points. The evacuation interval was −1.86 to +3.48 points and included zero. The selection rule had already chosen PPO-only update 16. The report did not change that choice.

## What changed when each person had a view?

Both learned Run 22 policies still had over 81% of attempted moves blocked. About half of attempts hit a wall or boundary. The human-view design puts neighbouring cells, the last move and its outcome directly in the input. A rule-based teacher uses the same limited information.

1. **Imitation.** The first round produced 43,019 training rows. In the next round the student agreed with the teacher on 20,358 of 20,386 student-only decisions. The DAgger procedure stopped at its 99% threshold and kept the original supervised student, s0.
2. **Small CPU model.** After 200 updates across 3,200 episodes, the selected update scored 0.6863 on selection utility. The teacher scored 0.7047 on that panel.
3. **Language model.** Replay error reached 0.001502 against a limit of 0.001. Regrouping padded examples changed low-precision probabilities. Keeping the original sampling groups together brought maximum replay error to zero in the repaired run.
4. **Selection.** After 64 updates, the rule picked update 20. On the selection panel of 353 people, evacuations rose from 311 to 312 and casualties fell from 27 to 24 relative to s0. The team froze the checkpoint before opening the separate report panel.

## Where the model still gets stuck

On the [32-family report panel](MODEL.md), the raw model evacuated 303 of 352 people. It attempted 3,872 moves. Of the 821 blocked moves, 386 targeted occupied cells, 285 involved competing claims and 150 involved cycles. None hit walls, boundaries or fire. The legal-move filter left the aggregate results unchanged.

The strongest unanswered question is how much the route hint contributes. Another is whether the reinforcement learning stage improved on s0. The report lacked an s0 comparison. Answering either question requires fresh scenarios. The team used the report panel once and kept final evaluation sealed.
