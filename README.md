# EMBER

**EMBER is a research model that chooses the next move for each person in a simulated building fire.** It reads the scene and scores five actions for everyone still inside: north, south, east, west or stay. A simulator then resolves all the moves together. If two people choose the same doorway, only one may get through.

This repository contains the simulator, the planners that taught the model, the training code and a record of the experiments, including the ones that failed. You can [download five trained checkpoints](docs/CHECKPOINTS.md) or explore a decision on an ordinary CPU.

> [!WARNING]
> EMBER is for research in simulation. Never use it to guide people in a real emergency.

[Try a decision](#try-a-decision) · [Run a trained model](#run-the-model) · [See the results](#results) · [Read the story](blog/README.md) · [Browse the documentation](docs/README.md)

[![A paper model of a burning building, a queue in the corridor and an exit](blog/doorway.png)](blog/README.md)

**[Two people. One doorway. Who moves first?](blog/README.md)** Sathvik A R and Sankalp H S tell the story of EMBER in ten chapters. The [interactive edition](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/EMBER-journal.html) works offline and lets you play both turns at the doorway.

## Two kinds of model

EMBER has been trained on two versions of the problem. They use different inputs and were tested on different scenarios, so their results can’t be compared directly.

| | Full map | Human view |
| --- | --- | --- |
| What the model sees | The whole public map | What one person can see, plus the terrain and exits they remember |
| What it decides | Moves for up to 100 people at a time | One person’s move at a time |
| Can I download it? | Yes, [five checkpoints](docs/CHECKPOINTS.md) | No, but the code and [aggregate results](examples/results.json) are here |
| Where can I read more? | [Checkpoint guide](docs/CHECKPOINTS.md) | [Model card](docs/MODEL.md) |

## Try a decision

Put yourself in the [sample room](examples/observation.json) as person `P10`. You can see two cells in each direction, and north is up. You are `@`, another person is `P`, exits are `E`, walls are `#` and clear floor is `.`.

```text
..E..
#....
#.@P.
.....
....E
```

Which way would you go? Open a choice to compare it with the route planner’s estimate.

<details>
<summary>North, toward the upper exit</summary>

The next cell is clear. The planner estimates that you’d be one step from the exit after this move, as long as the path stays open.

</details>

<details>
<summary>East, toward the lower exit</summary>

Someone is standing in that cell. Whether you can enter depends on where they go and how the simulator resolves everyone’s moves. The planner estimates three steps left after this move, but a route estimate can’t predict a collision.

</details>

<details>
<summary>South, west or stay</summary>

Moving south or west leaves an estimated three steps. Staying leaves two. These estimates use only what you can see now, so they can’t tell you where the fire will spread.

</details>

<details>
<summary>What if I could see only one cell away?</summary>

```text
...
.@P
...
```

Both exits disappear from view. With nothing to remember, the planner changes its goal from `exit` to `explore`. In a running simulation, you would still remember an exit after walking away from it.

</details>

## Run it locally

This example prints the text a human-view model would receive. It doesn’t load a trained model, so Python 3.11 and a CPU are all you need.

1. Clone the repository.

   ```sh
   git clone https://github.com/anantamlab/anantam-ember.git
   cd anantam-ember
   ```

2. Create and activate a virtual environment.

   Windows PowerShell:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   macOS or Linux:

   ```sh
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```

   If PowerShell blocks the activation script, skip activation and replace `python` in the commands below with `.\.venv\Scripts\python.exe`.

3. Install EMBER and print the view.

   ```sh
   python -m pip install -e ".[test]"
   python examples/view.py --radius 2
   ```

You should see the map from [Try a decision](#try-a-decision), followed by `NEXT north=floor south=floor east=person west=floor`. Now change one thing at a time.

| To… | Run |
| --- | --- |
| Hide both exits | `python examples/view.py --radius 1` |
| See the room as the other person | `python examples/view.py --radius 2 --person P2` |
| Remove the route hint | `python examples/view.py --radius 2 --no-hints` |
| Test sight and memory | `python -m pytest -q tests/test_human_view.py` |

The [walkthrough](docs/GUIDE.md) explains each line of the output and links to the code behind it.

## Run the model

Getting decisions from a trained checkpoint needs Linux or WSL2 and an NVIDIA GPU. [Set up the GPU environment](docs/CHECKPOINTS.md#get-decisions-on-a-gpu), download [EMBER V1 (115 MB)](https://github.com/anantamlab/anantam-ember/releases/download/ember-v1.0/ember-v1.zip) to the repository root and run it on the sample room.

```sh
python examples/decide.py ember-v1.zip
```

On our reference machine, V1 chose `south` for both people still inside.

```json
{"P10": "south", "P2": "south"}
```

V1 learned from planner demonstrations. The other [four checkpoints](docs/CHECKPOINTS.md#pick-a-checkpoint) continued training with reinforcement learning. Each ZIP contains a trained LoRA adapter and a decision head for the same frozen Qwen3.5-2B base model.

## Results

### Human view

The human-view model matched a rule-based planner that had the same limited view. Each evacuated **303 of 352 people** within 48 steps, across 32 families of related simulated scenarios.

| Decision maker | Evacuated | Casualties | Still inside at the limit |
| --- | ---: | ---: | ---: |
| Learned model | 303 | 27 | 22 |
| Learned model with illegal moves filtered out | 303 | 27 | 22 |
| Rule-based planner | 303 | 28 | 21 |
| Random legal moves | 99 | 132 | 121 |

Keep three limits in mind:

- **The model had help.** Its input includes a route hint computed by rules. We haven’t measured how it performs without one.
- **We can’t credit reinforcement learning.** The earlier supervised model wasn’t tested on these scenarios.
- **We trained with one seed.** Another seed could give a different result. The final evaluation remains sealed.

### Full map

The figures above don’t describe the models you can download. In Run 22, on a different set of full-map scenarios, V1 evacuated 197 of 473 people. No full-map run has established that reinforcement learning gets more people out than V1.

[Read the model card](docs/MODEL.md) · [Follow every experiment](docs/EXPERIMENTS.md) · [Check the numbers](examples/results.json)

## What went wrong along the way

- **The crowd didn’t fit.** The questions for 200 people took 25,845 tokens against an input limit of 16,384. Splitting the crowd into groups helped with size, but people in different groups then competed for the same space. [See the coordination tests](docs/EXPERIMENTS.md#the-map-didnt-fit).
- **Saving a model changed it.** One training attempt finished all 64 episodes before we found that the save step had rounded its weights. The reloaded model gave different scores. [Read about the five failed attempts](docs/EXPERIMENTS.md#run-20-and-the-five-failed-attempts).
- **People still block each other.** The human-view model never walked into a wall in its reported test, but 821 of its 3,872 attempted moves were blocked by other people. [See what remains unsolved](docs/EXPERIMENTS.md#where-the-model-still-gets-stuck).

## Contribute

Start with the [contributing guide](CONTRIBUTING.md). To report a vulnerability, follow the [security policy](SECURITY.md) instead of opening a public issue.

## License

The code and guides are released by Anantam Labs and contributors under the [MIT License](LICENSE). The [research article](blog/LICENSE) and the model archives use Apache 2.0. Third-party dependencies and external models keep their own terms.
