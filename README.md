# EMBER

**Can a simulated person find an exit when they can only see part of a building?**

EMBER is a Python research project from Anantam Labs. At each step, a person can move north, south, east, west or stay. Walls block their view. People can get in each other’s way. A fire can cut off a route they saw earlier.

[Try a decision](#try-a-decision) · [Run it locally](#run-it-locally) · [See the results](#what-happened) · [Explore failed experiments](docs/EXPERIMENTS.md) · [Documentation](docs/README.md)

> This is a simulation for research. Do not use it to direct people in a real emergency.

## Try a decision

You’re `@`. An exit is `E`, another person is `P`, walls are `#` and clear floor is `.`. North is up. This is an actual view from the [sample room](examples/observation.json) with a sight radius of two cells.

```text
..E..
#....
#.@P.
.....
....E
```

Which way would you go? Open a choice to see what the route planner knows.

<details>
<summary>North, toward the upper exit</summary>

The next cell is clear. One more step north would reach the exit if the path stays open. The route hint estimates one step left after this move.

</details>

<details>
<summary>East, toward the lower exit</summary>

There’s someone in that cell. Whether you can enter depends on where they go and how the simulator resolves everyone’s moves together. A route estimate alone cannot settle a collision.

</details>

<details>
<summary>South, west or stay</summary>

After either move, the planner estimates three steps left. Staying leaves two. Those estimates describe the current view. They cannot predict where the fire will spread.

</details>

<details>
<summary>What changes if I can see only one cell away?</summary>

```text
...
.@P
...
```

Both exits disappear. With no previous observations, the planner switches its goal to `explore`. In a running simulation, memory can retain an exit’s location even after you walk away.

</details>

## Run it locally

Use Python 3.11. You only need a CPU. Clone the source, then choose the instructions for your operating system.

```sh
git clone https://github.com/anantamlab/ember-v1-public.git
cd ember-v1-public
```

<details>
<summary>Windows PowerShell</summary>

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is disabled, replace `python` in the commands below with `.\.venv\Scripts\python.exe`.

</details>

<details>
<summary>macOS or Linux</summary>

```sh
python3.11 -m venv .venv
source .venv/bin/activate
```

</details>

```sh
python -m pip install -e ".[test]"
python examples/view.py --radius 2
```

Find `NEXT north=floor south=floor east=person west=floor` below the map. Now change one thing at a time.

| What do you want to change? | Command |
| --- | --- |
| Hide both exits | `python examples/view.py --radius 1` |
| See the other person’s perspective | `python examples/view.py --radius 2 --person P2` |
| Remove the route hint | `python examples/view.py --radius 2 --no-hints` |
| Check sight and memory | `python -m pytest -q tests/test_human_view.py` |

This example prints the input a model would receive. The trained weights and raw training data are private. [Walk through the code](docs/GUIDE.md) to see how the simulator builds the view.

## What happened?

In 32 simulated scenario families, the selected model and a rule-based planner each evacuated **303 of 352 people** within 48 steps. The planner uses the same limited view. Even the raw model receives a route hint computed by rules.

| Decision maker | Evacuated | Casualties | Still inside at the limit |
| --- | ---: | ---: | ---: |
| Learned model | 303 | 27 | 22 |
| Model with illegal moves filtered out | 303 | 27 | 22 |
| Rule-based planner | 303 | 28 | 21 |
| Random legal moves | 99 | 132 | 121 |

The team trained with one seed. The earlier supervised model never ran on this reporting panel, so we can’t tell whether reinforcement learning improved the result. The final evaluation remains sealed.

[Read the model card](docs/MODEL.md) · [Follow the experiments](docs/EXPERIMENTS.md) · [Check the numbers](examples/results.json)

## What failed along the way?

<details>
<summary>Why couldn’t the model handle 200 people at once?</summary>

The questions alone took 25,845 tokens. The input limit was 16,384. Splitting the crowd into groups solved the size problem in some rooms, but people in different groups competed for the same space. [See the coordination tests](docs/EXPERIMENTS.md#the-map-didnt-fit).

</details>

<details>
<summary>Why did training stop five times in Run 20?</summary>

One attempt ran all 64 episodes before the team discovered that saving the model had rounded its weights. The reloaded model gave different scores. [Read the five failure reports](docs/EXPERIMENTS.md#run-20-and-the-five-failed-attempts).

</details>

<details>
<summary>Why do people still get stuck if the model avoids walls?</summary>

On the reporting panel, 386 moves targeted occupied cells, 285 ran into competing claims and 150 were part of cycles. [See what remains unsolved](docs/EXPERIMENTS.md#where-the-model-still-gets-stuck).

</details>

## Work with EMBER

The [documentation index](docs/README.md) lists the guides and technical records. Start with [contributing](CONTRIBUTING.md) for local checks and [security](SECURITY.md) for private reporting.

Anantam Labs and contributors release the project’s own code and documentation under the [MIT License](LICENSE). Third-party dependencies and external models retain their own terms.
