<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="EMBER" width="420">
  </picture>
</h1>

<p align="center">
  <strong>A fire evacuation decision model.</strong><br>
  Show it a building on fire. It decides the next move for every person inside.
</p>

<p align="center">
  <a href="#what-is-ember"><img src="https://img.shields.io/badge/type-decision_model-D93A12" alt="Type: decision model"></a>
  <a href="https://huggingface.co/unsloth/Qwen3.5-2B"><img src="https://img.shields.io/badge/base-Qwen3.5--2B-12263C" alt="Base model: Qwen3.5-2B"></a>
  <a href="#download-a-model"><img src="https://img.shields.io/badge/downloads-5_trained_models-0B8A78" alt="Downloads: 5 trained models"></a>
  <a href="https://github.com/anantamlab/anantam-ember/releases/latest"><img src="https://img.shields.io/github/v/release/anantamlab/anantam-ember?color=F28A3C&label=release" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white" alt="Python 3.11">
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-555555" alt="Code license: MIT"></a>
  <a href="blog/LICENSE"><img src="https://img.shields.io/badge/models-Apache_2.0-555555" alt="Model license: Apache 2.0"></a>
</p>

<p align="center">
  <a href="#try-a-decision">Try a decision</a> ·
  <a href="#run-it-locally">Run it</a> ·
  <a href="#download-a-model">Download</a> ·
  <a href="#experiments-and-results">Results</a> ·
  <a href="blog/README.md">Read the story</a> ·
  <a href="docs/README.md">Docs</a>
</p>

[![A paper model of a burning building, a queue in the corridor and an exit](blog/doorway.png)](blog/README.md)

## What is EMBER?

EMBER is a **decision model** built on Qwen3.5-2B. It doesn’t chat or write text. It reads a map and makes one decision for each person who is still inside.

| 1. You give it | 2. It scores five moves | 3. You get one decision per person |
| --- | --- | --- |
| A map with walls, exits, fire and people | North, south, east, west or stay | `{"P10": "south", "P2": "south"}` |

A simulator then moves everyone at the same time, lets the fire spread and asks EMBER again. The hard part is the crowd. Two people can choose the same doorway, and only one may get through.

> [!WARNING]
> EMBER works in simulation only. Never use it to guide people in a real emergency.

## Try a decision

This is the [sample room](examples/observation.json), exactly as EMBER reads it.

```text
F..E..
F#....
.#.PP.
......
.....E
```

`F` is fire, `#` is a wall, `E` is an exit, `P` is a person and `.` is empty floor. The person on the left is `P10`, and the one on the right is `P2`.

Where would you send them?

<details>
<summary><strong>See what EMBER decided</strong></summary>

| Person | EMBER V1 | Example answer in this repository |
| --- | --- | --- |
| `P10` | South | North |
| `P2` | South | South |

V1 sent both people south, toward the exit in the bottom corner. The [example answer](examples/teacher_trace.json) splits them between the two exits.

</details>

## Run it locally

**You need Python 3.11.** The first three steps work on any computer. Only step 4 needs a GPU.

**1. Get the code**

```sh
git clone https://github.com/anantamlab/anantam-ember.git
cd anantam-ember
```

**2. Install it**

On Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
```

On macOS or Linux:

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
```

If PowerShell blocks the activation script, skip that line. Use `.\.venv\Scripts\python.exe` instead of `python`, and `.\.venv\Scripts\ember-v1.exe` instead of `ember-v1`.

**3. See what EMBER reads**

```sh
ember-v1 encode examples/observation.json
```

This prints the map above, the rules of the simulation and the list of people who need a decision.

**4. Get decisions from a trained model**

This step needs Linux or WSL2 and an NVIDIA GPU. [Set up the GPU environment](docs/CHECKPOINTS.md#get-decisions-on-a-gpu), save [EMBER V1](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-v1.zip) in the project folder, then run:

```sh
python examples/decide.py ember-v1.zip
```

```json
{"P10": "south", "P2": "south"}
```

## Download a model

Not sure which one to pick? Start with **V1**. You need only one ZIP.

| Model | How it learned | Size |
| --- | --- | ---: |
| [**V1**](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-v1.zip) | Copied good decisions from planners | 115 MB |
| [**R20**](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r20.zip) | V1, then a short round of learning by trial and error | 180 MB |
| [**R21**](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r21-u96.zip) | V1, then a longer round of trial and error | 180 MB |
| [**R22 PPO**](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r22-ppo-u16.zip) | R21, then more trial and error | 180 MB |
| [**R22 PPO + CF**](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r22-cf-u24.zip) | R21, then trial and error plus “what if?” comparisons | 180 MB |

The [checkpoint guide](docs/CHECKPOINTS.md) shows how to check a download and run it.

## Experiments and results

Every experiment, with what we asked and what we got. In these tables:

- **Evacuated** means the person got out.
- **Died** means the person died in the simulation.
- **Still inside** means time ran out first.

Each experiment used its own buildings and people. **Compare numbers inside one table, not between tables.** The [full experiment history](docs/EXPERIMENTS.md) has the details, including what broke.

### Part 1: EMBER

#### Input size · Can one input hold 200 people?

| People | What we sent | Tokens | Limit | Did it fit? |
| ---: | --- | ---: | ---: | --- |
| 200 | Everything | 28,294 | 16,384 | No |
| 200 | Only the questions | 25,845 | 16,384 | No |
| 200 | Shortest possible questions | 18,733 | 16,384 | No |

**What it means:** big crowds must be split into groups.

#### Groups · What happens when groups reserve their spots?

| People | Group size | Collisions between groups | Extra people who died or stayed inside |
| ---: | ---: | --- | ---: |
| 100 | 50 | 702 → 0 | 123 |
| 110 | 50 | 1,105 → 0 | 55 |
| 200 | 80 | 2,131 → 0 | 125 |

**What it means:** the collisions stopped, but the evacuation got worse than planning for everyone at once.

#### Teachers · Which planner should teach EMBER?

| Planner | Died, over 72 scenarios | Good enough to replace T1? |
| --- | ---: | --- |
| T1, avoids congestion | 435 | It was the reference |
| T2, simulates the future | 428 | No |
| T4, helps the most at-risk first | 419 | No |

**What it means:** the fancier planners weren’t clearly better, so T1 stayed the reference.

#### Run 19 · How much did training help?

| Who made the decisions | Evacuated |
| --- | ---: |
| Qwen3.5-2B before training | 2.54% |
| **EMBER V1** | **15.16%** |
| EMBER V1, with illegal moves blocked | 23.46% |
| EMBER V1, with illegal moves blocked and conflicts repaired | 27.37% |

**What it means:** training helped, and simple rules on top helped more.

#### Run 20 · Can EMBER learn by trial and error?

| 129 people | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| V1 | 72 | 49 | 8 |
| R20 | 72 | 52 | 5 |

**What it means:** the training worked, but no more people got out.

#### Run 21 · Does 16 times more practice help?

| 358 people | V1 | R21 |
| --- | ---: | ---: |
| Evacuated | 174 | 174 |
| Died | – | 3 fewer |
| Still inside | – | 3 more |
| Moves that hit a wall | 1,932 | 2,149 |

**What it means:** a tie again.

#### Run 22 · Does asking “what if?” help?

| 473 people | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| V1 | 197 | 114 | 162 |
| R22 PPO | 193 | 114 | 166 |
| R22 PPO + CF | 197 | 104 | 172 |

**What it means:** ten fewer people died than with PPO alone, but there was no clear gain in people getting out.

#### After Run 22 · Could we fix the training?

| Idea | Change in people evacuated | Did it work? |
| --- | ---: | --- |
| Reward movement more directly (R23) | −0.25 points | No |
| Change how much each update can move the model (R24) | – | No model qualified |
| Show four times as many different examples | −0.11 points | No |
| Predict whether a move will succeed | – | No, one version answered “moved” every time |
| Give each person their own feedback | −0.47 points | No |
| Teach physical limits with a penalty | +0.99 points | Not proven |

**What it means:** none of these gave a gain we could trust.

### Part 2: EMBER2

EMBER2 is our follow-up research. Its models aren’t part of the downloads above.

#### Practice rounds · Should the student or the teacher drive?

| 360 people | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| S0, teacher’s examples only | 124 | 96 | 140 |
| S1, first mix | 225 | 57 | 78 |
| **S2, chosen** | **230** | **44** | **86** |
| S3, student drives | 185 | 55 | 120 |

**What it means:** a mix worked best. Letting the student drive went too far.

#### S2 test · Does it beat V1?

| 1,430 people | Hit a wall or edge | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: | ---: |
| V1 | 9,447 | 703 | 486 | 241 |
| V1, with illegal moves blocked | 0 | 871 | 376 | 183 |
| S2 | 0 | 863 | 340 | 227 |
| T1 planner | 0 | 1,294 | 51 | 85 |

**What it means:** S2 learned to avoid walls, but it didn’t clearly beat V1 with a simple filter. The planner is still far ahead.

#### Phase 6 · Does it help to know what neighbours will do?

| Model | Evacuated |
| --- | ---: |
| Small model with neighbour information | 60.75% |
| Small model without it | 59.86% |
| R22, with illegal moves blocked | 65.09% |

**What it means:** only a small, uncertain gain, so we kept the simpler model.

#### Phase 7 · Does practising recovery from mistakes help?

| Training method | Evacuated |
| --- | ---: |
| Ordinary copying | 66.67% |
| Recovery practice | 75.16% |

**What it means:** promising, but one comparison model broke our limit on invalid moves. We tested again.

#### Phase 8 · Does recovery practice hold up?

| 4,550 outcomes each | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| Ordinary copying | 3,062 (67.30%) | 947 (20.81%) | 541 (11.89%) |
| **Recovery practice** | **3,270 (71.87%)** | **720 (15.82%)** | 560 (12.31%) |

**What it means:** 208 more people got out and 227 fewer died. It still failed our own test, because the number still inside had to fall too.

#### Phase 9 · Does it work on new buildings?

| 4,610 outcomes each | Evacuated | Died | Still inside |
| --- | ---: | ---: | ---: |
| Ordinary copying | 65.55% | 22.97% | 11.48% |
| **Recovery practice, chosen** | **69.13%** | **18.31%** | 12.56% |
| Recovery with extra practice | 71.30% | 16.64% | 12.06% |
| Targeted corrections | 70.61% | 16.57% | 12.82% |

**What it means:** the gain held on new buildings, and so did the problem of people left inside.

#### Phase 10 · Does the model repeat its own decisions?

| Check | Result |
| --- | --- |
| Decisions compared, per run | 4,796 pairs over 1,072 steps |
| Two fresh runs match the saved decisions? | Yes |

**What it means:** the chosen model gives the same answers when you run it again on the same setup.

## What still doesn’t work

- **People block each other.** EMBER2 learned not to walk into walls, but its people still compete for the same squares.
- **Some people are left inside.** Recovery practice got more people out without reducing the number left behind.
- **A good planner still wins.** In the S2 test, T1 evacuated 1,294 people and S2 evacuated 863.

## Read the story

**[Two people. One doorway. Who moves first?](blog/README.md)** Sathvik A R and Sankalp H S tell the story of EMBER in ten chapters. You can also [download the interactive version](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/EMBER-journal.html) and play both turns at the doorway.

## Contribute

Read the [contributing guide](CONTRIBUTING.md) to get started. To report a security problem, use the [security policy](SECURITY.md).

## License

Anantam Labs and contributors release the code and guides under the [MIT License](LICENSE). The [article](blog/LICENSE) and the model downloads use Apache 2.0. Other projects that EMBER depends on keep their own licenses.
