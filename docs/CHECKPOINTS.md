# Run an EMBER decision model

[Documentation](README.md) / Checkpoint guide

Download a trained full-map model, check the file and get decisions for a simulated room. You can check a download on any CPU. Getting decisions needs an NVIDIA GPU.

> [!WARNING]
> These models are for research in simulation. Never use them for emergency guidance.

## Pick a checkpoint

If you’re not sure which to choose, start with V1. Each checkpoint works on its own, so you need only one ZIP.

| Download | How it was trained | Why you might choose it |
| --- | --- | --- |
| [V1 · 115 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-v1.zip) | Supervised learning from planner demonstrations | The starting point for every run below |
| [R20 · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r20.zip) | First PPO pilot, attempt 6 | Its weights changed, but its evacuation rate tied with V1 |
| [R21 · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r21-u96.zip) | Online PPO, update 96 | Both R22 models were trained from this one |
| [R22 PPO · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r22-ppo-u16.zip) | PPO only, update 16 | The R22 model selected before the report |
| [R22 PPO + CF · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r22-cf-u24.zip) | PPO with counterfactual comparisons, update 24 | Fewer casualties than R22 PPO in the report, with no established gain in evacuations |

PPO is a reinforcement learning method. A counterfactual comparison asks what would have happened after a different move. The [glossary](GUIDE.md#terms-used-in-the-reports) defines both.

### What’s in the ZIP

Every checkpoint builds on the same frozen [Qwen3.5-2B base model](https://huggingface.co/unsloth/Qwen3.5-2B/tree/fffbc0d8711cf87df6d1f97938c5e50ef94aadc7). The ZIP holds the parts we trained:

- a **LoRA adapter**, which changes how the base model reads a room
- the **Clef decision head**, which scores five moves for each active person

You need both parts. If you load the adapter alone as a chat model, you leave out the part that chooses actions. The ZIP also contains the tokenizer and model settings. It doesn’t contain an optimizer or a full copy of the base model.

The [human-view model](MODEL.md) uses different inputs, and its weights aren’t part of this release. The [research article](../blog/README.md) also covers EMBER2, a separate full-view project.

## Verify a download on CPU

First, [set up the repository with Python 3.11](../README.md#run-it-locally). Save the ZIP in the repository root and leave it zipped, then run:

```sh
python examples/decide.py ember-v1.zip --verify-only
```

The script compares the ZIP and its nine inference files with the [SHA-256 manifest](../examples/checkpoints.json). If everything matches, you’ll see:

```text
Verified ember-v1.zip and 9 inference files
```

If the script reports an unknown checkpoint or a damaged download, download the ZIP again. A file that doesn’t match is never loaded.

## Get decisions on a GPU

You need:

- Linux or WSL2 with a clean Python 3.11 environment
- an NVIDIA GPU that supports CUDA (our reference machine used an RTX 5090 with 32 GB of VRAM)
- internet access for the first run, unless the base model is already cached

From the repository root, install the [pinned Linux dependencies](../infra/p0b-requirements.lock.txt) and EMBER, then run the model on the [sample room](../examples/observation.json).

```sh
python -m pip install --require-hashes -r infra/p0b-requirements.lock.txt
python -m pip install -e .
python examples/decide.py ember-v1.zip
```

On our reference machine, the last line of V1’s output was:

```json
{"P10": "south", "P2": "south"}
```

P3 has already evacuated, so the model makes no choice for them. These are the model’s raw predictions. The example doesn’t filter illegal moves or resolve collisions, so a valid action name can still lead to a blocked move.

To try another synthetic room, pass `--observation path/to/room.json`. The file needs the [same fields](../src/ember_v1/contract.py) as the sample room.

## How the models learned

The model reads a shared ASCII map with a short question for each active person, in groups of up to 100 people. It scores the options in the order east, north, south, stay, west. If two options tie, the alphabetically first one wins.

1. **Imitation.** V1 learned to copy selected joint moves from a pool of five planners. See the [training code](../src/ember_v1/student_train.py), its [recorded protocol](../data/protocols/p1-14-student-train.json) and the [decision policy](../src/ember_v1/student_run.py) that groups people and decodes their moves.
2. **Reinforcement learning.** [PPO](../src/ember_v1/rl_ppo.py) adjusted the policy using outcomes from the [simulated environment](../src/ember_v1/rl_env.py). [Online training](../src/ember_v1/rl_online.py) saved the policy at intervals so that one version could be selected.
3. **Counterfactual comparisons.** [This stage](../src/ember_v1/rl_cf_training.py) added comparisons between different actions taken from the same state.

The [experiment history](EXPERIMENTS.md#one-model-for-the-whole-crowd) reports what each stage achieved and where it fell short.

## Licenses

The model archives use Apache 2.0 and include license and attribution files. The [base model](https://huggingface.co/unsloth/Qwen3.5-2B) is distributed separately. The original code in this repository uses the [MIT License](../LICENSE).
