# T2 rollout planner

[Documentation](README.md) / [Experiments](EXPERIMENTS.md)

This is the configuration used to check the historical T2 planner. The planner samples possible fire spread using its own random stream. T1 chooses moves for the rest of each simulated branch.

## Frozen configuration

Frozen in `T2StochasticRollout.default_config()` before the pilot and before any T2 decision on DEV. Config hash (name + policy + version + configuration):

**`sha256:302139e18ba05fdcdc5561b7390b95f725600ec8791e336d065f77cea0c507e5`**

Teacher seed (not in the hash; recorded in every decision): `20261107`. Continuation: T1 `1.0.0`, config hash `sha256:5047e942db3326706b6184c9f29e0b992078920f03c8a53adc8cc24258345361`, source `sha256:0365af65c598ce56ef64a6bd4032cb8ef4fefa5f912b004cdc023993e80d4dfa`.

| Key | Value |
|---|---|
| `horizon` (*H*) | 8 steps (= T1 reservation horizon) |
| `samples_stochastic` (*K*) | 8 futures (deterministic fire: 1 exact future) |
| `max_scored_people` (*M*) | 4 per decision |
| `max_rollouts` | 144 = *K*·(1 + 4·*M*) + *K* (never binds before *M* people are scored) |
| `cpu_budget_ms` | 20000 ms thread CPU per decision |
| `evac_reward` | 1.0 |
| `time_cost` | 0.01 per step |
| `casualty_penalty` | 5.0 |
| `unresolved_route_penalty` | 0.25 |
| `trapped_terminal_penalty` | 2.5 |
| `unresolved_at_limit_value` | 0.0 |
| `deviation_z` | 1.0 |
| `min_gain` | 0.005 |
| `tie_tolerance` | 1e-9 |
| descriptive keys | sampler, value, terminal, selection, dedup, deviation rule, tie-break, joint construction, fallbacks (see `_DESCRIPTIVE` in `t2.py`); not configurable |

Memory bound per decision: *K* futures of ≤ *H* + 1 burning sets, ≤ `T1_CACHE_MAX` = 4096 cached continuation maps (cleared when full), values O(*M*·5·*K*). Rollouts run one after another in one thread.

**Provenance of the values.** Chosen before any pilot or DEV use, from synthetic smoke runs only (`sim.bench.room` 32×32, N = 10 and 50, and `tests/gen_helpers.random_scenario`). A first draft (*H* = 10, *M* = 6, 208 rollouts, 30 s) cost 11–19 s per stochastic decision at N = 10–50 in a smoke run; *H*, *M*, `max_rollouts` and `cpu_budget_ms` were reduced to the values above for that cost reason only. The value weights were set by reasoning (casualty 5× an evacuation; trapped at the horizon half a casualty, because T1's shelter mode often keeps such people alive; a small time cost), not by outcome comparison. No DEV, train, calibration, test, blind or EMBERBench data was used.

**Changing values.** Numeric keys can be overridden only to make a new identity (new hash). Any run with another value is exploratory and needs a new preregistered, independent confirmation.
