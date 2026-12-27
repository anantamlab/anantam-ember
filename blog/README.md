# Two people. One doorway. Who moves first?

Sathvik A R and Sankalp H S · 27 December 2026 · 21 min read

We set out to teach an AI to guide a crowd through a simulated fire. It learned to avoid walls. Learning when to give way proved much harder.

[Download the interactive edition](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/EMBER-journal.html) · [Results data](ember2-results.csv) · [Calculation](read_results.py) · [Model downloads](../docs/CHECKPOINTS.md)

> This is the Markdown version of our [interactive article](index.html). It covers three separate pieces of research: the full-map EMBER models, the human-view experiment and the later EMBER2 work. Their results can’t be compared directly. The article and its illustrations use the [Apache 2.0 license](LICENSE).

![Paper model of a building with a fire, a queue in a corridor and a green exit.](doorway.png)

*A paper model of our research question. One program has to pick the next move for everyone on the floor.*

You’re looking down on a corridor. A man in blue and a woman in red are one step away from the same empty square. Beyond it lies the only door. Both have a clear path. You have to choose their next moves *at the same time*.

Give them both the shortest route and they’ll aim for the same spot. Tell one to wait and you’ve got a new problem. How will the person who waited know when to start walking again?

That second question took us much longer to appreciate. When we started EMBER, we wanted to know whether a model could learn to plan ahead without repeating a costly search at every turn. A program could try many possible routes and fire patterns before choosing a move. We wanted the student to watch that program during training, then choose the whole crowd’s moves in one pass.

We built a simulator, wrote five different planners, and taught a language model to pick moves. At one point we managed to eliminate every recorded collision with a wall or map boundary in a large comparison. We still got eight fewer people out than an older model with a simple filter.

Here’s how both things could be true.

**01 / Building the simulator**

## Start with one square of floor

We wrote an independent simulator in Python. A building is a grid of floor tiles, walls and exits. Some tiles are burning. Fire can spread to a neighbouring tile above, below, left or right. In some scenarios the spread follows fixed rules. In others, chance determines which tiles catch.

Every turn starts with a snapshot. The model sees the map, the people, the rules and the current fire. It cannot see the random numbers that determine the next fire. It returns one choice for each active person. Walk north, south, east or west, or stay still.

![Blue and Red approach a single yellow square in front of a doorway from opposite sides.](floor.png)

*Blue is P1. Red is P2. The highlighted square is empty. Assume the fire stays away for this turn.*

### Both choose the yellow square. What happens?

<details>
<summary>Both stop, Blue moves or Red moves? Open to see the rule.</summary>

Blue gets the square. When two people claim the same empty square, the simulator gives priority to the first ID in text order. P1 comes before P2. Red waits.

</details>

<details>
<summary>Next turn. Blue moves up the passage. Should Red wait or follow?</summary>

Red can follow Blue. Both advance in one turn because Blue’s move succeeds. Waiting again costs Red a turn even though the square is free by the end.

</details>

Blue gets the empty square because the simulator gives the earlier ID priority. On the next turn, Red can follow as long as Blue’s move succeeds. A queue can advance together. But two people trying to swap places block each other. So does a closed loop of people each trying to take the next person’s spot.

These are choices we made about the simulated world. The priority rule is particularly consequential. Even renaming people can change who gets through a doorway first. The grid has no smoke, heat or human judgement. It lets us replay one decision under controlled conditions without claiming to model a real building fire.

### How we kept score

At the end of an episode, everyone belongs to exactly one group. They got out, died in the simulation, or were still active when time ran out. We called the third group **unresolved**. Our later comparisons stopped after at most 48 turns.

To compare models, we started each one with the same people, floor plan and fire conditions. We kept related floor plans together in **families**. Otherwise a familiar building with a different starting fire could look like a new challenge.

1. **Practise.** Use training families to teach the model. It can see these examples repeatedly.
2. **Choose.** Compare saved versions on separate scenarios using a rule written in advance.
3. **Report.** Measure the chosen version on another set. Keep the choice even if a rival does better.

The final sealed evaluation is separate. All the results here come from earlier experiments. Whenever we changed the buildings, we started a new comparison. Reading percentages from different studies as a single progress curve would be misleading.

**02 / Creating the examples**

## Which expert should an AI copy?

Before training anything, we needed a good answer to “What should everyone do next?” We wrote five rule-based programs. We called them teachers because their decisions could become lessons for the model.

**Five ways to plan the same turn**

| Teacher | Question it asks |
| --- | --- |
| T0 · Shortest path | Which route takes the fewest steps to an exit? |
| T1 · Congestion | How can people make progress without getting in each other’s way? |
| T2 · Simulation | How do candidate moves hold up across several possible futures for the fire? |
| T3 · Ant colony | Which routes become promising as repeated searches reinforce good paths? |
| T4 · Risk priority | Whose situation is most urgent when several people need to move? |

Our early bet was on T2. Imagine trying out several endings to the doorway scene before deciding who should go first. If that extra computation paid off, we could spend it during training and teach a cheaper student to imitate the result.

The first surprise came before we had a student. In a separate comparison covering 72 scenarios, none of the alternatives earned the right to replace T1. Then, during training data collection, T2 consumed **43,568 CPU seconds** against T1’s **347**. Across those same 189 matched groups, T2 left 2,923 people dead or unresolved. T1 left 2,919.

That was roughly 126 times the computing time for a difference of four people, in the wrong direction. Those are collection totals, not a speed test of the finished model. They changed the premise of the project. We already had a relatively cheap planner that was hard to beat.

### Why we kept several teachers

All five agreed on everyone’s first move in just 12.2% of groups. A teacher that struggled in one building could still give the best demonstration in another. What if the student could learn from the strongest examples across teachers?

We collected 945 episodes, five per group. For each group we looked for a demonstration that tied for the fewest people left dead or unresolved *and* the fewest deaths. Sometimes no teacher met both conditions. We excluded moves into burning tiles and kept T0 as a diagnostic comparison. T1 through T4 supplied the positive examples for this first training set.

One more detail mattered. If Blue goes first in one good demonstration and Red goes first in another, taking a vote for each person separately could tell both to go. We kept one teacher’s complete set of moves for each selected situation.

**From demonstrations to training examples**

| Split | Families | Examples | Model rows |
| --- | --- | --- | --- |
| Training | 58 | 23,913 | 26,000 |
| Validation | 6 | 2,130 | 2,285 |

Each example contains decisions for a whole group. In larger crowds we split the questions across two rows so the input would fit. Each person’s answer counted once.

**03 / Supervised post-training**

## How a language model learned to move

We started with Qwen3.5-2B, a pretrained language model. We needed a list of decisions, one for each person. A beautifully written explanation of the route would be useless to the simulator.

We encoded the scene as a compact description and asked a multiple-choice question for every active person. A component called the **Clef decision head** turned the model’s internal representation into five scores per person. Choosing the highest score gave us a move.

### A simplified training example

**Scene:** Blue and Red are approaching the same square. The door is above it.

**Teacher’s answer:** Blue moves east. Red waits.

**Student’s answer:** Blue moves east. Red moves west.

**Training signal:** Increase the score for waiting in Red’s situation. Blue already favours the teacher’s choice.

This is **supervised fine-tuning**, the first stage of post-training. The model already knew how to process text. Now we were adjusting it for one specific task. We kept the main model weights fixed and trained small additions called LoRA adapters along with the decision head. Each update made a small adjustment based on how much probability the student had assigned to the teachers’ choices.

After about 128.7 million tokens and 3,580 training steps, we had the original EMBER V1. We took it to an RTX 5090 workstation and ran a comparison that separated what the model had learned from what extra rules could do for it.

**Run 19 · Same 148 simulated cases**

| Who chose the moves? | Evacuated |
| --- | --- |
| Base model before task training | 2.54% |
| Trained V1 alone | 15.16% |
| V1 with a physical filter | 23.46% |
| V1 with an external coordinator | 27.37% |

Training helped. But we could also gain 8.30 percentage points without changing a single weight. We simply crossed out choices that would hit a wall, leave the map or enter current fire. That filter is called a **mask**. We call decisions made without it **raw**.

We deliberately left occupied squares available. In an earlier analysis, 359 of 2,624 attempts to enter one succeeded. Remember Red following Blue through the door. A rule that forbids every occupied destination would break a moving queue.

<details>
<summary>Could we reproduce the same decisions on another GPU?</summary>

On the workstation, 10 of 1,538 decisions differed from the original run. Nine were close calls within our tolerance. One exceeded it, so the reproduction check failed its original rule even with 99.35% agreement. Small changes in numerical precision can flip the top two scores. In a crowd, one flipped action can send a whole episode down another path.

</details>

**04 / Reinforcement learning**

## Can the final score teach the right move?

Suppose Red takes a different route from the teacher and still gets out. An imitation lesson marks the move wrong. A lesson based on outcomes could reward it. That was the appeal of reinforcement learning.

We let the model play through the simulation using its own choices. Our scoring rule gave one point for an exit, subtracted two for a death and subtracted three quarters of a point for anyone still inside. We divided by the starting population to compare crowds of different sizes. During training we also gave a smaller signal for progress towards reachable exits.

We used an algorithm called **Proximal Policy Optimization**, or PPO. A second network, the critic, tried to predict the score from the current scene. When events went better than expected, the training procedure tended to make that set of moves more likely. When they went worse, it pushed the other way. PPO limits how far a single update can push.

**Three rounds of post-training · Compare within each row**

| Experiment | What changed? | What happened? |
| --- | --- | --- |
| R20 · Pilot | 64 episodes and 141 optimizer steps. | V1 and PPO each got 72 of 129 out. The death rate rose from 37.98% to 40.31%. |
| R21 · Longer run | 1,024 episodes and 2,489 optimizer steps. | Another tie. Each got 174 of 358 out. PPO recorded three fewer deaths and three more unresolved. |
| R22 · Alternative moves | Compare PPO alone with PPO plus examples of what could have gone differently. | 193 vs 197 exits and 114 vs 104 deaths among 473 people. Original V1 also got 197 out. |

The weights changed. We could save them, reload them and verify that learning had taken place. Still, training sixteen times as many episodes in R21 as in the pilot hadn’t produced an exit advantage over the original student on its own comparison.

### Rewind one turn

For R22, we saved a moment in a training episode and tried a different set of moves. Then we let the same teacher continue both versions under matched fire conditions. This is a **counterfactual**. What would have happened if Red had waited instead?

Of 108 moments we examined, only 26 gave us a usable preference. The teacher could often recover from either opening. And even when one choice worked out better, the learner might do something quite different on the very next turn.

R22 gave us a real signal worth keeping. The alternative-move version recorded ten fewer deaths than PPO alone on the reporting scenarios. Four more people exited and six more remained inside. The range of plausible changes in exits still included zero.

Which version went forward? **PPO alone, update 16.** It had earned the higher score on the separate selection scenarios. Letting the later report reverse that decision would have turned the report into another round of model selection. This saved version would become the foundation of the final recovery study.

**05 / The move to EMBER2**

## What if we changed what the model could see?

Two related experiments are easy to confuse. One asked what a person could do from a limited point of view. The other gave a model the whole floor. They used different information, different scenarios and different training paths.

### At eye level

In the human-view experiment, the model could see up to four squares along lines of sight. It had memory, route hints and only learned where exits were by seeing them. We collected 43,019 initial training rows. On a later check, its decisions agreed with the teacher on 20,358 of 20,386 student decisions. That was enough to stop gathering more rounds of corrections.

The first reinforcement learning attempt stopped because we couldn’t reproduce its action probabilities closely enough. Changing which examples were processed together had changed the arithmetic. Preserving the original groups fixed the replay problem. The repaired run completed 64 updates, and the selection rule picked update 20.

On 32 separate reporting families, the chosen model and the rule-based teacher each evacuated **303 of 352 people**. That was encouraging for that particular task. It doesn’t tell us that seeing less helps. The hints, teacher and buildings all differed from the full-map study.

### Looking down on the whole floor

For the first full-view EMBER2 experiment, we made a separate input for each person. It showed the whole public map, marked the person being asked to move and included the four neighbouring squares, the last action and what happened. A person who walked into an obstruction could now see that the previous attempt had failed.

![Paper floor plans show an example route, a wrong turn and two people finding a way forward.](views.png)

*Three kinds of information a learner can encounter. A route from an expert, a mistake it made itself, and a correction from that new position.*

We also changed how we collected lessons. Early on, the teacher drove the simulation. Over successive rounds we gave more control to the student and asked the teacher what to do in the situations the student reached. We added those answers to the existing examples and trained again. This technique is called **dataset aggregation**, or DAgger.

By the last round the training set contained 161,300 rows. You might expect the final model to win. These were the results on the same 360 people used to choose a version.

**Four saved models · Selection scenarios**

| Training round | Exited | Died | Still inside |
| --- | --- | --- | --- |
| S0 · Demonstrations | 124 | 96 | 140 |
| S1 · First mix | 225 | 57 | 78 |
| S2 · Selected | 230 | 44 | 86 |
| S3 · Student drives | 185 | 55 | 120 |

S3 got 45 fewer people out than S2. An early check had also flagged its loss, a measure of prediction error. The check compared two different batches of examples. When we scored both models on the same 4,096 training rows, S3 had slightly lower error. It had become a little better at answering those training questions while doing worse at getting people out of the selection buildings.

S2 won. Its score still fell far short of T1, beyond the gap we had agreed to accept before starting reinforcement learning. **The planned PPO run from S2 never happened.**

### The eight people we promised to explain

We took S2 to 128 reporting families. Look first at what happened to collisions. Then compare the middle two rows.

**Same 1,430 people · Up to 48 turns**

| Model | Wall or edge blocks | Exited | Died | Still inside |
| --- | --- | --- | --- | --- |
| V1 raw | 9,447 | 703 | 486 | 241 |
| V1 masked | 0 | 871 | 376 | 183 |
| S2 raw | 0 | 863 | 340 | 227 |
| T1 planner | 0 | 1,294 | 51 | 85 |

S2 got 160 more people out than raw V1. But simply giving V1 the physical filter had added 168 exits. Compared with that stronger control, S2 got eight fewer people out, recorded 36 fewer deaths and left 44 more active. The uncertainty in the overall score was too wide to declare a winner between them.

Where did S2 still get stuck? We counted 5,114 blocks involving occupied squares, 1,638 contests over destinations and 1,490 blocks in cycles. The walls stayed in place. Predicting where other people would be one turn later was a different problem.

> “Can I walk there?” and “Will that square be free when I get there?” are different questions.

**06 / What broke**

## Who deserves credit when a crowd moves?

Imagine that Blue moves through the doorway, Red waits behind him, and someone in another room walks straight into a wall. The team score rises. Which decisions should become more likely?

We went back through 2,544 recorded episodes and 101,391 transitions. In R21, successful moves and blocked attempts occurred together in 48.3% of training steps. A common reward could reinforce both. That made it a plausible explanation for the disappointing results. We needed a way to test it.

In a separate analysis of 198,735 decisions, changing a single intended move could change another person’s position in 22.76% of cases. It changed the immediate exit count in just 3.68%. There was a lot going on between people that a count at the door couldn’t yet see.

**Ideas we tried before changing direction**

| Hypothesis | What the experiment taught us |
| --- | --- |
| Reward movement more directly. | The R23 treatment finished 0.25 percentage points below its PPO control on exits. The interval included both harm and benefit. Changing how R24 limited updates also failed to produce a qualifying model. |
| Show the model four times as many different demonstrations. | It got better at predicting some teacher choices. Evacuation differed by −0.11 points from the supervised control, with wide uncertainty. |
| Predict whether a move will succeed. | One predictor learned to answer “moved” for everything. It couldn’t distinguish a clear corridor from a stalled one. |
| Give people more individual feedback. | One approach cut a measure of training noise by 29.8%. Evacuation changed by −0.47 points, with an interval from −2.65 to +1.73. Steadier updates didn’t establish better behaviour. |
| Teach physical limits through an extra training penalty. | Nine short fits later, the combined approach gained 0.99 points with the mask. The interval included zero. Without the mask, both exit and death rates moved in the wrong direction. |

Some experiments stopped early. Three update variants exceeded the limit we had set for time spent next to fire. A separate plan to train on pairs of better and worse outcomes found too few matching examples to start. That idea remained untested.

By Phase 5 we had a practical decision to make. We stopped adjusting the reinforcement learning recipe. We kept the mask and tried to isolate a smaller question. Could a model improve its own next move if it knew what nearby people were likely to do?

**07 / A smaller model**

## Teach the moment after the mistake

We returned to the saved R22 model. The earlier S2 comparison remained useful, but its original weights were unavailable on this machine. The next experiments form a different branch of the story.

We froze the entire R22 model. On top of its five scores we trained a small network with just **7,105 adjustable numbers**. Everyone shared it. It could raise or lower each action’s score using the local situation. The large model underneath stayed unchanged.

In Phase 6 we gave one version extra information about nearby people’s predicted intentions. Over 32 development families, it evacuated 60.75% without filtering, against 59.86% for the simpler version. That small advantage was uncertain. Both trailed the original R22 model with its filter, at 65.09%.

We kept the simpler version as our starting point. Then we changed what it practised.

1. **Watch.** Learn from the congestion-aware teacher on a balanced set of buildings.
2. **Try.** Let the learner control a crowd on fresh training maps. Save the queues and stalls it creates.
3. **Correct.** Ask the teacher for a move from those positions. Mix the answers with the original examples.

Think back to Red. An expert might time her arrival perfectly and never get stuck. The student arrives a step too early, loses the contest and faces a different scene. The useful lesson now is what to do from *there*. We called this recovery training.

It borrows the idea behind DAgger, with a tighter comparison. Both versions started from the same parent. One continued with ordinary demonstrations. The other replaced exactly half its practice with corrections from learner visits. In the larger study each version saw 4,096 complete maps during this stage, counting repeats. We also matched the number of person-level decisions within each pair.

<details>
<summary>How the small network was trained</summary>

The fixed Qwen model, R22 adapter and Clef head score the whole map. For each move, the new network takes 44 features, passes them through two layers of 64 units and adds one number to the original score. This addition starts at zero. After masking, the highest remaining score wins.

We used 1,229 T1 demonstration maps from 128 training families to fit the parent over 770 update steps. The learner then supplied situations from 64 additional training families. For each follow-up model, we reset the optimizer and ran 256 updates. Where two teachers offered compatible alternatives, the shortest-path answer could receive 15% of the target weight. No teacher supplied moves at evaluation time.

</details>

### When the first result looks almost too good

On 48 families in Phase 7, recovery raised evacuation from 66.67% to 75.16%. Deaths and unresolved counts fell too. All three training runs pointed the same way. But one ordinary comparison model exceeded our limit on invalid moves before filtering. We couldn’t carry the result forward as a clean confirmation.

We tried again with five new starting points for training, called seeds, and 80 fresh families. Before looking at the outcome, we committed to a demanding rule. Recovery had to improve all three outcomes. That last requirement would decide the study.

**08 / Confirmation · Phase 8**

## 208 more exits. 227 fewer deaths.

Across the five paired runs, recovery produced **208 more exits and 227 fewer deaths**. The two numbers differ by 19. To understand why, we need to account for everyone at the end of a simulation.

| Phase | Method | Exited | Died | Still inside |
| --- | --- | ---: | ---: | ---: |
| 8 | Ordinary imitation | 67.30% | 20.81% | 11.89% |
| 8 | Recovery | 71.87% | 15.82% | 12.31% |
| 9 | Ordinary imitation | 65.55% | 22.97% | 11.48% |
| 9 | Recovery | 69.13% | 18.31% | 12.56% |

Picture two people still inside at step 48. One might be a single move from the door. The other might have no path left. Both count the same. We don’t know what would have happened given more time.

In Phase 8 the two methods started with the same 910 people in each run. The outcomes have to add up. Subtracting one method’s totals from the other gives **208 − 227 + 19 = 0**. This tells us how the totals changed. It cannot tell us which individuals would have died, escaped or remained inside under the other method.

There’s a trap in treating the unresolved count as a score on its own. If someone dies just before the cutoff, that count falls. Nobody would call that an improvement. That’s why we tracked all three outcomes together.

### What the larger test settled

Recovery increased exits and reduced deaths in all five runs compared with ordinary imitation. The unresolved count went up in two runs. Our rule, written before we saw the results, required it to fall in every run against both ordinary imitation and the earlier parent model. We also required the statistical interval to support a reduction.

**Phase 8 failed that test.** The estimated change relative to ordinary imitation was a rise of 0.42 percentage points. The uncertainty interval stretched from a fall of 1.45 points to a rise of 2.50. The data were compatible with either direction.

<details>
<summary>See the numbers and how we measured uncertainty</summary>

Phase 8 · Recovery minus ordinary imitation, in percentage points

| Outcome | Change | 97.5% interval |
| --- | --- | --- |
| Exited | +4.57 | +2.26 to +6.93 |
| Died | −4.99 | −7.47 to −2.76 |
| Still inside | +0.42 | −1.45 to +2.50 |

We compared five pairs of models on the same scenarios with matched fire patterns. Each panel covered eight layout types and two population ranges, with five independent families in each combination. People in the same building share the same bottlenecks and fire.

We repeatedly sampled whole families within those groups and paired seeds, keeping the two methods matched. The middle 97.5% of 20,000 such comparisons gives the intervals above. Counting all 4,550 outcomes as independent would ignore how much they share. The intervals also leave out the uncertainty of collecting a completely different training bank.

</details>

**09 / A second look · Phase 9**

## More practice, the same dilemma

For Phase 9, we took the same five pairs of models to 80 fresh development families, with 922 people in each run. Recovery again recorded more exits and fewer deaths. Across the five runs, that meant 165 additional exits, 215 fewer deaths and 50 more people still inside.

Could extra practice close the gap? A longer version of recovery training raised the exit rate from 69.13% to 71.30%. But the change in people still inside varied. Across the five runs it was zero, nine fewer, one more, four more and nineteen fewer. One run supplied most of the net improvement.

We also tried giving extra attention to repeated conflicts and stalls. In one run, that model chose a physically unavailable move 27 times in 13,772 decisions before filtering. That’s 0.196%, above the 0.1% limit we had set. We kept the result in the record and ruled out that version.

**Phase 9 · Five-run averages on fresh maps, mask enabled**

| Practice method | Exited | Died | Still inside |
| --- | --- | --- | --- |
| Ordinary imitation | 65.55% | 22.97% | 11.48% |
| Recovery | 69.13% | 18.31% | 12.56% |
| Recovery plus extra practice | 71.30% | 16.64% | 12.06% |
| Targeted corrections | 70.61% | 16.57% | 12.82% |

Why pass over the 71.30% row? Our rule also required reliable reductions in unresolved outcomes and in blocks caused by conflicts and cycles. For both measures, the range of plausible changes included zero. A separate variant that rehearsed previously successful moves also looked promising on exits, but added about half a conflict or cycle block per person.

So we kept the simpler recovery model for research review. The selected checkpoint, **1A**, was the first registered training seed. Its own Phase 9 exit rate was 69.41%. The 69.13% in the table is the average across five seeds.

<details>
<summary>Why keep the mask if the model learned the rules?</summary>

On the Phase 9 panel, recovery made five unsupported choices in 68,484 unfiltered decisions. With the mask, it made zero in 68,492 decisions. The totals differ because an early action can change the rest of the episode. The mask is cheap protection against a specific kind of mistake. Conflicts, repeated stalls and later fire exposure remain possible.

</details>

**10 / What we learned**

## The person still in the doorway

Return to the two people aiming for the same square. Getting one of them through is useful. If the other spends the next ten moves trying to follow and never succeeds, the first person’s exit tells us very little about the second person’s experience.

We saw a version of this tension in the data. On the new panel, recovery averaged about 1.19 more blocks per person from conflicts and circular movement dependencies than ordinary imitation. And on the earlier Phase 8 panel, a separate rule-based teacher evacuated 94.07% compared with recovery’s 71.87%. There was still a large gap.

### Did we answer the original question?

Only in part. The best evidence for recovery came from a comparison against ordinary imitation. The original ambition was to approach a strong planner’s results at a lower cost. We never established that. On one RTX 5090, the recovery model took about 52.5 milliseconds for a typical masked map decision in Phase 9, excluding simulator and service overhead. We lack a matched result showing the combination of speed and planner-level performance we set out to achieve.

<details>
<summary>Phase 10 · Would the same model still make the same moves?</summary>

Small numerical changes can flip a close decision. An attempted runtime upgrade was rejected. With a restricted offline installation, two fresh processes matched the archived outputs on both the original and expanded training examples. The expanded check covered 16 families, 1,072 steps and 4,796 paired raw and masked decisions per process. That checked repeatability on known inputs. It added no new evidence about evacuation performance.

</details>

The clearest result was about what to practise. Giving a learner examples from the situations it creates helped it get more simulated people out. We still lack evidence that it can consistently finish the job for those left behind.

Back at the doorway, Blue gets the square. That was the easy part. The harder test comes a turn later, when Red has to recognise that the reason for waiting has disappeared.

**Scope.** These are simulator results with a complete map and currently visible fire. Real occupants may have limited visibility, different mobility and incomplete information. EMBER2 V1 has no real-world validation and should never guide an emergency. The sealed evaluation remains unopened.

**Reader’s notebook / Try it locally**

## Check the numbers yourself

[Download the HTML file](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/EMBER-journal.html) and open it in a browser to use the interactive charts offline. You can also [download the comparison data](ember2-results.csv).

For a quick check, subtract 67.30 from 71.87. That gives the Phase 8 gain of 4.57 percentage points. Multiply 0.0457 by 4,550 outcomes and round to the nearest whole number. You get 208 additional exits.

<details>
<summary>Run the arithmetic with Python</summary>

Save the data and the [small Python script](read_results.py) in the same folder. Run this command there with Python 3.11. It uses only the standard library.

```sh
python read_results.py
```

The script checks that each method accounts for everyone and prints the differences between methods. It uses recorded aggregates. It performs no training or model inference.

</details>

<details>
<summary>Research notes and further reading</summary>

The article draws on the EMBER2 V1 research record dated 26 December 2026. The identifiers below locate the corresponding reports for readers with project access.

* Original question and simulator · `docs/HLD.md` and `docs/P1_SIMULATOR_PARITY.md`
* Planner selection and dataset · `docs/P1_09_CONFIRMATION_RESULT.md` and `docs/P1_17_RESULTS.md`
* Workstation comparison and reinforcement learning · `handoff/r19/EMBER_R19_FINAL_REPORT.md` and `docs/RL_RESULTS_HANDOFF.md`
* Partial and full views · `docs/HUMAN_POV_REPORT.md` and `docs/FULL_VIEW_REPORT.md`
* History and earlier experiments · `docs/RESEARCH_RECORD.md`
* Training and model design · `docs/RECOVERY_REPRODUCTION.md` and `docs/RECOVERY_MODEL_CARD.md`
* First recovery experiment · `data/rl/evidence/recovery07/PHASE7.md`
* Phase 8 comparison · `data/rl/evidence/confirmation08/PHASE8.md`
* Phase 9 results · `data/rl/evidence/final09/RESULTS.md`

Research revision `ad8dc3cf6917802354d4e76f826f7906016a9b95`. Visuals are original AI-generated illustrations. The scenes are illustrative. The tables use the recorded study results. The article includes only aggregate data.

</details>
