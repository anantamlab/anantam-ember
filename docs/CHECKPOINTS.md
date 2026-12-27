# Run an EMBER decision model

[Back to EMBER](../README.md) · [Research journal](../blog/README.md) · [Training and failures](EXPERIMENTS.md)

Each ZIP contains the learned changes to a frozen [Qwen3.5-2B backbone](https://huggingface.co/unsloth/Qwen3.5-2B/tree/fffbc0d8711cf87df6d1f97938c5e50ef94aadc7). The LoRA adapter changes how the model reads a room. The Clef decision head scores five moves for each active person. Load both parts together. Loading the adapter alone as a chat model leaves out the part that chooses actions.

## Pick a checkpoint

| Download | Training stage | What it lets you examine |
| --- | --- | --- |
| [V1 · 115 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-v1.zip) | Supervised learning from planner demonstrations | The starting point for every run below |
| [R20 · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r20.zip) | First PPO pilot, attempt 6 | Weights changed, evacuation rate tied V1 |
| [R21 · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r21-u96.zip) | Online PPO, update 96 | The shared parent of the two R22 arms |
| [R22 PPO · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r22-ppo-u16.zip) | PPO only, update 16 | The checkpoint selected before reporting |
| [R22 PPO + CF · 180 MB](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-r22-cf-u24.zip) | PPO with counterfactual comparisons, update 24 | Fewer casualties on that panel, with no established evacuation gain |

All five policies read a full public map. Each works independently with the same base. You only need one ZIP. The [human-view model](MODEL.md) uses different inputs. Its weights and original training rows are unavailable in this release. The blog also describes a separate full-view research project.

## Verify a download on CPU

Use [Python 3.11 and the repository setup](../README.md#run-it-locally). Save the ZIP in the repository root or pass an absolute path. Leave it zipped.

```sh
python examples/decide.py ember-v1.zip --verify-only
```

The script checks the archive and nine inference files against [the SHA-256 manifest](../examples/checkpoints.json). A wrong archive or changed tensor file stops the command before model loading. Each release contains the tokenizer, model settings and two Safetensors files. None contains an optimizer or a full copy of the base model.

## Get decisions on a GPU

Use a clean Python 3.11 environment on Linux or WSL2 with a CUDA-capable NVIDIA GPU. The reference machine used an RTX 5090 with 32 GB of VRAM. Install the [pinned Linux dependencies](../infra/p0b-requirements.lock.txt) and the project. The initial load needs internet access for the public base weights unless they are already cached.

```sh
python -m pip install --require-hashes -r infra/p0b-requirements.lock.txt
python -m pip install -e .
python examples/decide.py ember-v1.zip
```

On the bundled [observation](../examples/observation.json), V1 returned this final line on the reference machine.

```json
{"P10": "south", "P2": "south"}
```

P3 has evacuated, so the model makes no choice for P3. The two moves are raw predictions. The example applies no mask or collision repair. To try another synthetic room, pass `--observation path/to/room.json` with the same [observation fields](../src/ember_v1/contract.py).

## How the model learned

V1 learned to imitate selected joint moves from a pool of five planners. The model reads a shared ASCII map and compact questions in groups of up to 100 people. It scores the options in the order east, north, south, stay, west. The inference wrapper resolves ties alphabetically. A valid action name can still lead to a blocked move.

- [Supervised training](../src/ember_v1/student_train.py) uses the [recorded protocol](../data/protocols/p1-14-student-train.json). The [decision policy](../src/ember_v1/student_run.py) groups active people and decodes their moves.
- [PPO](../src/ember_v1/rl_ppo.py) adjusts the policy using outcomes from the [environment](../src/ember_v1/rl_env.py). [Online training](../src/ember_v1/rl_online.py) periodically saves the actor for selection.
- [Counterfactual training](../src/ember_v1/rl_cf_training.py) adds comparisons between actions taken from the same state. The [experiment history](EXPERIMENTS.md) explains where it failed.

The model archives use Apache 2.0 and include license and attribution files. The [base model](https://huggingface.co/unsloth/Qwen3.5-2B) has its own distribution. The repository’s original code uses [MIT](../LICENSE). These models are for research in simulated environments. Never use them for emergency guidance.
