# T2 rollout planner

[Documentation](README.md) / T2 rollout planner

T2 is one of the [five rule-based planners](EXPERIMENTS.md#which-planner-should-teach-the-model) we built to teach EMBER. Before choosing a move, it samples several ways the fire could spread, using its own random stream. The T1 planner then chooses the moves for the rest of each simulated branch.

This page is a reference for T2’s settings. The [planner tests](../tests/test_teacher_t2.py) check the hashes and setting names below against the code.

## Frozen configuration

We froze these values in `T2StochasticRollout.default_config()` before the pilot and before T2 made any decision on the development scenarios (DEV).

The configuration hash covers the name, policy, version and settings:

**`sha256:302139e18ba05fdcdc5561b7390b95f725600ec8791e336d065f77cea0c507e5`**

| Identity | Value |
| --- | --- |
| Teacher seed (recorded in every decision, not part of the hash) | `20261107` |
| Continuation planner | T1 `1.0.0` |
| T1 configuration hash | `sha256:5047e942db3326706b6184c9f29e0b992078920f03c8a53adc8cc24258345361` |
| T1 source hash | `sha256:0365af65c598ce56ef64a6bd4032cb8ef4fefa5f912b004cdc023993e80d4dfa` |

### Settings

| Key | Value |
| --- | --- |
| `horizon` (*H*) | 8 steps, the same as T1’s reservation horizon |
| `samples_stochastic` (*K*) | 8 futures, or 1 exact future when the fire is deterministic |
| `max_scored_people` (*M*) | 4 per decision |
| `max_rollouts` | 144 = *K*·(1 + 4·*M*) + *K*, which is never reached before *M* people are scored |
| `cpu_budget_ms` | 20000 ms of thread CPU time per decision |
| `evac_reward` | 1.0 |
| `time_cost` | 0.01 per step |
| `casualty_penalty` | 5.0 |
| `unresolved_route_penalty` | 0.25 |
| `trapped_terminal_penalty` | 2.5 |
| `unresolved_at_limit_value` | 0.0 |
| `deviation_z` | 1.0 |
| `min_gain` | 0.005 |
| `tie_tolerance` | 1e-9 |

Other keys only describe the algorithm and can’t be changed. They cover the sampler, value, terminal state, selection, deduplication, deviation rule, tie-break, joint construction and fallbacks. See `_DESCRIPTIVE` in [`t2.py`](../src/ember_v1/teacher/t2.py).

### Memory and threads

Rollouts run one after another in a single thread. For each decision, T2 holds at most:

- *K* futures, each with up to *H* + 1 sets of burning cells
- `T1_CACHE_MAX` = 4096 cached continuation maps, cleared when the cache is full
- O(*M*·5·*K*) values

## How we chose the values

We chose every value before the pilot and before using DEV. The only runs we used were synthetic smoke tests: `sim.bench.room` at 32 × 32 with *N* = 10 and 50 people, and `tests/gen_helpers.random_scenario`. We used no DEV, training, calibration, test, blind or EMBERBench data.

**Search limits.** A first draft used *H* = 10, *M* = 6, 208 rollouts and 30 s. It took 11–19 s per stochastic decision with 10 to 50 people. We reduced *H*, *M*, `max_rollouts` and `cpu_budget_ms` to the values above for that reason only.

**Value weights.** We set these by reasoning, not by comparing outcomes.

- A casualty costs five times what an evacuation earns.
- Being trapped at the horizon costs half a casualty, because T1’s shelter mode often keeps those people alive.
- Each step has a small time cost.

## Changing a value

You can override a numeric key, but doing so creates a planner with a new identity and a new hash. Treat any run with other values as exploratory. Confirming its results needs a new, independent test that is registered in advance.
