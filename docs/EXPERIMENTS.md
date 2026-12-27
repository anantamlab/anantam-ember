# Experiments and results

[Documentation](README.md) / Experiments

This is the full record of the experiments behind the EMBER decision model, including the ones that failed. Each experiment ends with a table of its results. If a word is new to you, check the [glossary](GUIDE.md#terms-used-in-the-reports).

**Compare numbers inside one table, not between tables.** The buildings, the people and the rules changed between experiments.

| Part 1: EMBER | Part 2: EMBER2 |
| --- | --- |
| [Input size](#the-map-didnt-fit) | [Practice rounds S0 to S3](#practice-rounds--should-the-student-or-the-teacher-drive) |
| [Groups and reservations](#did-reserving-destinations-help) | [S2 test](#s2-test--does-it-beat-v1) |
| [Choosing a teacher](#which-planner-should-teach-the-model) | [Why rewards didn’t help](#why-didnt-rewards-help) |
| [Collecting examples](#learning-from-several-teachers) | [Phase 6](#phase-6--does-it-help-to-know-what-neighbours-will-do) |
| [Training V1](#training-v1) | [Phase 7](#phase-7--does-practising-recovery-help) |
| [Run 19](#run-19--what-did-external-rules-add) | [Phase 8](#phase-8--does-recovery-hold-up) |
| [Run 20](#run-20-and-the-five-failed-attempts) | [Phase 9](#phase-9--does-it-work-on-new-buildings) |
| [Run 21](#run-21--would-a-longer-run-help) | [Phase 10](#phase-10--does-the-model-repeat-its-own-decisions) |
| [Run 22](#run-22--what-if-the-model-could-compare-alternative-decisions) | [Speed](#speed) |
| [After Run 22](#after-run-22--could-we-fix-the-training) | [What still gets stuck](#where-the-model-still-gets-stuck) |

# Part 1: EMBER

## The map didn't fit

**Question:** Can one input hold a crowd of 200 people?

The model has to answer one question for every active person, and its input limit is 16,384 tokens. This test was called P0B.

| People | What we sent | Tokens | What happened |
| ---: | --- | ---: | --- |
| 200 | Full record | 28,294 | Too long. The encoder skipped it. |
| 200 | Compact questions only | 25,845 | Too long |
| 200 | Stripped-down questions | 18,733 | Too long |
| 120 | Full record | Not recorded | The encoder shortened the map without a warning. Our check caught it. |

**Answer:** No. Large crowds have to be split into groups.

### Did splitting the crowd work?

We split the questions across several inputs and repeated the full map in each one.

| Check, over 90 synthetic episodes | Result |
| --- | --- |
| Did the software keep track of everyone? | Yes |
| Did groups that planned independently stay out of each other’s way? | No |

**Answer:** Only in part. The groups fitted, but they got in each other’s way.

### Did reserving destinations help?

In 400 follow-up runs, each group could see the destinations that earlier groups had claimed. A rule-based planner stood in for the model. Each row adds up ten synthetic scenarios. The last column compares the result with planning for the whole crowd at once.

| People | Group size | Blocks between groups, before → after | Extra people lost or unresolved after reservations |
| ---: | ---: | ---: | ---: |
| 100 | 50 | 702 → 0 | 123 |
| 110 | 50 | 1,105 → 0 | 55 |
| 200 | 80 | 2,131 → 0 | 125 |
| 200 | 100 | Rejected | All ten cases exceeded the supported limit |

**Answer:** It stopped the collisions between groups, but more people died or stayed inside. These runs tested the stand-in planner, so they don’t measure the learned model.

## Which planner should teach the model?

**Question:** Does any planner beat T1?

We built five rule-based planners to act as teachers.

| Teacher | How it plans |
| --- | --- |
| T0 | Follows short paths |
| T1 | Accounts for congestion |
| T2 | Simulates possible futures |
| T3 | Explores routes with an ant-colony algorithm |
| T4 | Gives priority according to risk |

The independent comparison covered 24 families with three scenarios each.

| Teacher | Casualties | Met our rule for replacing T1? | Computing time |
| --- | ---: | --- | --- |
| T1 | 435 | It was the reference | Not reported |
| T2 | 428 | No | 7,555.2 s, over the limit of 7,200 s |
| T4 | 419 | No | Not reported |

**Answer:** No. T1 remained the reference planner.

### Did the T4 pilots work?

T4 needed three versions before it could join that comparison.

| Version | Test | Result |
| --- | --- | --- |
| First pilot | Do reservations work correctly? | Failed. Replaying 3,755 decisions reproduced the problem. |
| Second pilot | Does it stay under 5% default actions? | Failed. Two variants reached 19.1% and 18.5%. |
| T4 v1.2 | 74-case pilot | Passed |

In the first version, a person who couldn’t leave a cell could overwrite an earlier claim on it. The repair searched again after each conflict, which used up the search budget in dense rooms.

### Learning from several teachers

For the dataset called P1-17, all five teachers played the same 189 groups of scenarios. That made 945 episodes.

| Teacher, over the same 189 groups | Computing time | People dead or unresolved |
| --- | ---: | ---: |
| T1 | 347 s | 2,919 |
| T2 | 43,568 s | 2,923 |

| What we collected | Result |
| --- | ---: |
| Records | 46,852 |
| Examples that qualified for training | 26,043 |
| Scenarios with no qualifying example | 2 |
| Groups where all five teachers agreed on the first move | 12.2% |
| Groups reproduced by replaying the saved moves | 189 of 189 |
| Sampled groups reproduced by planning again | 7 of 8 |

**Answer:** T2 used about 126 times more computing time than T1 for a slightly worse total. Planning again didn’t always match, because T2 sometimes hit its time limit and stopped at a different point.

### Does the best first move depend on who plays next?

We changed the opening move and let either T1 or T4 finish the episode.

| Who finished the episode | Comparisons where one opening was better, out of 90 |
| --- | ---: |
| T1 | 21 |
| T4 | 8 |

**Answer:** Yes. We gave these preference records no weight in training.

## One model for the whole crowd

The next experiments train one decision model that reads the full map and chooses moves for the whole crowd.

### Training V1

V1 learned to copy the best examples from the planners.

| Split | Families | Examples | Model rows |
| --- | ---: | ---: | ---: |
| Training | 58 | 23,913 | 26,000 |
| Validation | 6 | 2,130 | 2,285 |

| Training run | Result |
| --- | ---: |
| Tokens | About 128.7 million |
| Steps | 3,580 |

### Run 19 · What did external rules add?

**Question:** How much comes from V1, and how much from rules added when it decides?

| Who chose the moves, over 148 matched cases | Evacuated |
| --- | ---: |
| Base model, before training | 2.54% |
| V1 | 15.16% |
| V1 with illegal moves filtered out | 23.46% |
| V1 with the filter and conflict repair | 27.37% |

**Answer:** Training helped, and the added rules helped too. Only the second row shows what V1 learned on its own.

We also checked whether another GPU would make the same decisions.

| Reproduction check | Result |
| --- | ---: |
| Decisions compared | 1,538 |
| Decisions that differed | 10 |
| Differences within our tolerance | 9 |
| Agreement | 99.35% |
| Passed our original rule? | No, one difference was too large |

### Run 20 and the five failed attempts

**Question:** Can the model learn by trial and error, and can we save and reload the result exactly?

The sixth attempt completed 64 episodes and 141 optimizer steps on 16 development families.

| 129 people | Evacuated | Casualties | Unresolved |
| --- | ---: | ---: | ---: |
| V1 | 72 (55.81%) | 49 (37.98%) | 8 (6.20%) |
| R20 | 72 (55.81%) | 52 (40.31%) | 5 (3.88%) |

**Answer:** Yes, the training and saving worked. But no more people got out.

| Attempt | What went wrong | What we did |
| --- | --- | --- |
| 1 | Windows and Linux handled line endings differently. | Made the verifier check the committed file bytes. |
| 2 | The cached-model check called the wrong helper. | Corrected the call before loading the model. |
| 3 | GPU memory approached 32 GB, and the fourth update slowed sharply. | Stopped the run, then used smaller batches with two environments at a time. |
| 4 | The same weights gave different action probabilities when gradient tracking changed. The joint log probability differed by up to 0.002176. | Used the same forward computation for collection and optimization, and excluded the earlier partial updates. |
| 5 | After 64 episodes, scores from the reloaded model differed by 0.015649. The save step had rounded the decision head to lower precision. | Saved 32-bit weights and checked a reload before training. |
| 6 | Nothing | Completed the run. |

### Run 21 · Would a longer run help?

**Question:** Does 16 times more practice help?

The third attempt completed 1,024 episodes and 2,489 optimizer steps. We selected the checkpoint at update 96.

| 358 people | V1 | R21 |
| --- | ---: | ---: |
| Evacuated | 174 | 174 |
| Casualties | Reference | 3 fewer |
| Unresolved | Reference | 3 more |
| Repeated ineffective moves | 3,597 | 3,774 |
| Moves blocked by a wall | 1,932 | 2,149 |

**Answer:** No. The model changed its moves without getting more people out.

| Attempt | What happened |
| --- | --- |
| 1 | Stopped before GPU work. A room lacked capacity. |
| 2 | Stopped before GPU work. A rotated or reflected layout duplicated another one. |
| 3 | Completed, after the generator learned to check for both problems first. |

### Run 22 · What if the model could compare alternative decisions?

**Question:** Does asking “what if?” help?

We saved a moment in the simulation, tried a different move under matched fire conditions and let a fixed planner finish each version. Training reused the useful moments for 418 extra steps.

| Moments examined | Moments with a useful comparison |
| ---: | ---: |
| 108 | 26 |

| 473 people | Evacuated | Casualties | Unresolved |
| --- | ---: | ---: | ---: |
| V1 | 197 | 114 | 162 |
| R22 PPO | 193 | 114 | 166 |
| R22 PPO + CF | 197 | 104 | 172 |

| Change from adding the comparisons to PPO | Paired 95% interval, percentage points |
| --- | ---: |
| Casualties | −3.96 to −0.39 |
| Evacuations | −1.86 to +3.48 |

**Answer:** Ten fewer people died than with PPO alone. A gain in evacuations isn’t established, because that interval includes zero. Our selection rule had already chosen PPO-only update 16, and this report didn’t change that choice.

| What went wrong | What we did |
| --- | --- |
| Two backward passes tried to reuse one computation graph, so the first attempt failed. | Gave the diagnostic and the training update separate graphs. |
| A later replay check didn’t match. | Used the same four CPU threads as in training. |

### After Run 22 · Could we fix the training?

**Question:** Can a better training recipe get more people out?

| Idea | Change in evacuations, percentage points | Result |
| --- | ---: | --- |
| Reward movement more directly (R23) | −0.25 | No gain. The interval included both harm and benefit. |
| Change how updates are limited (R24) | Not reported | No model qualified. |
| Show four times as many different demonstrations | −0.11 | No gain, with wide uncertainty. |
| Predict whether a move will succeed | Not reported | Failed. One predictor answered “moved” for everything. |
| Give people more individual feedback | −0.47 (−2.65 to +1.73) | No gain, although training noise fell by 29.8%. |
| Teach physical limits with an extra penalty | +0.99, with the mask | Not proven. The interval included zero. |

Three other update variants stopped early because people spent too long next to fire. One plan never started, because too few matching examples existed.

**Answer:** No. After these tests we stopped adjusting the reinforcement learning recipe.

# Part 2: EMBER2

EMBER2 is our follow-up research. It gives the model a separate input for each person, with the whole map, their neighbouring squares, their last move and what happened. The EMBER2 models aren’t available for download.

## Practice rounds · Should the student or the teacher drive?

We trained four versions. In each round the student controlled more of the simulation, and the teacher labelled the situations it reached. By the last round there were 161,300 training rows.

| 360 people, selection scenarios | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| S0, demonstrations only | 124 | 96 | 140 |
| S1, first mix | 225 | 57 | 78 |
| **S2, selected** | **230** | **44** | **86** |
| S3, student drives | 185 | 55 | 120 |

**Answer:** A mix worked best. S3 answered its training questions slightly better than S2 but got 45 fewer people out. S2 still fell too far short of T1 to start the reinforcement learning run we had planned.

## S2 test · Does it beat V1?

| 1,430 people in 128 families | Wall or edge blocks | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: | ---: |
| V1 | 9,447 | 703 | 486 | 241 |
| V1 with the mask | 0 | 871 | 376 | 183 |
| S2 | 0 | 863 | 340 | 227 |
| T1 planner | 0 | 1,294 | 51 | 85 |

**Answer:** S2 clearly learned to avoid walls. But V1 with a simple mask got eight more people out, and the uncertainty was too wide to name a winner.

## Why didn’t rewards help?

We went back through the recorded episodes to see whether a shared reward could tell good moves from bad ones.

| What we measured | Result |
| --- | ---: |
| Episodes and transitions reviewed | 2,544 and 101,391 |
| R21 training steps that mixed successful and blocked moves | 48.3% |
| Single-move changes that affected someone else’s position, out of 198,735 decisions | 22.76% |
| Single-move changes that affected the exit count straight away | 3.68% |

**Answer:** A shared reward could strengthen good and bad moves together. This is a plausible explanation, not a proven one.

## Phase 6 · Does it help to know what neighbours will do?

We froze the R22 model and trained a small network of 7,105 numbers on top of its five scores. One version also received predictions about nearby people.

| Model, over 32 families | Evacuated |
| --- | ---: |
| Small network with neighbour predictions, no mask | 60.75% |
| Small network without them, no mask | 59.86% |
| Original R22 with the mask | 65.09% |

**Answer:** The advantage was small and uncertain, so we kept the simpler version.

## Phase 7 · Does practising recovery help?

Both versions started from the same model. One kept copying ordinary examples. The other spent half its practice on corrections from situations it had caused itself. We call that recovery.

| Training method, over 48 families | Evacuated |
| --- | ---: |
| Ordinary imitation | 66.67% |
| Recovery | 75.16% |

**Answer:** It looked promising. But one ordinary comparison model exceeded our limit on invalid moves, so we couldn’t count this as a clean confirmation.

## Phase 8 · Does recovery hold up?

We repeated the comparison with five training seeds and 80 new families, 910 people in each run.

| 4,550 outcomes per method | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| Ordinary imitation | 3,062 (67.30%) | 947 (20.81%) | 541 (11.89%) |
| Recovery | 3,270 (71.87%) | 720 (15.82%) | 560 (12.31%) |

| Recovery compared with ordinary imitation | Change, percentage points | 97.5% interval |
| --- | ---: | ---: |
| Evacuated | +4.57 | +2.26 to +6.93 |
| Died | −4.99 | −7.47 to −2.76 |
| Still inside | +0.42 | −1.45 to +2.50 |

**Answer:** Recovery got 208 more people out, and 227 fewer died. Phase 8 still failed the rule we had set in advance, because the number still inside had to fall too. On the same panel, a rule-based teacher evacuated 94.07%.

## Phase 9 · Does it work on new buildings?

We tested the same five pairs of models on 80 more families, with 922 people in each run. We also tried two other ways to practise.

| 4,610 outcomes per method | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| Ordinary imitation | 3,022 (65.55%) | 1,059 (22.97%) | 529 (11.48%) |
| **Recovery, chosen** | **3,187 (69.13%)** | **844 (18.31%)** | 579 (12.56%) |
| Recovery with extra practice | 71.30% | 16.64% | 12.06% |
| Targeted corrections | 70.61% | 16.57% | 12.82% |

| Invalid moves before filtering | Count | Rate |
| --- | ---: | ---: |
| Recovery, all runs | 5 of 68,484 | Under 0.01% |
| Targeted corrections, worst run | 27 of 13,772 | 0.196%, over our 0.1% limit |

**Answer:** The gain in evacuations held, and so did the problem of people left inside. Extra practice didn’t reliably reduce the number left inside or the blocks between people, so we kept the simpler recovery model. The chosen checkpoint, 1A, evacuated 69.41% in its own run.

## Phase 10 · Does the model repeat its own decisions?

| Check | Result |
| --- | --- |
| Families and steps | 16 families, 1,072 steps |
| Decisions compared in each process | 4,796 pairs, with and without the mask |
| Did two fresh processes match the saved outputs? | Yes |
| Was the attempted runtime upgrade accepted? | No |

**Answer:** Yes, on known inputs with the restricted offline installation. This adds no new evidence about how many people get out.

## Speed

| Measurement in Phase 9 | Result |
| --- | ---: |
| Typical time for one masked map decision on an RTX 5090 | About 52.5 ms |

This leaves out the simulator and service overhead. We haven’t shown that the model combines this speed with planner-level results.

## Where the model still gets stuck

In the S2 test, no move hit a wall. People still blocked each other.

| Why S2’s move was blocked | Blocks |
| --- | ---: |
| Someone occupied the square | 5,114 |
| Several people wanted the same square | 1,638 |
| A closed loop of people tried to take each other’s squares | 1,490 |

“Can I walk there?” and “Will that square be free when I get there?” are different questions. EMBER2 learned to answer the first one. The second is still open.

The final evaluation remains sealed. Every result on this page comes from earlier development experiments.
