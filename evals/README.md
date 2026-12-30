# Evals: does it actually help?

Most published skills show no measurable effect when tested. This folder is how skill-hub finds out which of its own do.

## Routing: is the right skill picked?

`routing.json` holds requests as people type them, with the skills that would be right, or none. It includes requests where no skill should be suggested.

```bash
python tools/eval_routing.py --failures
```

Cases marked `holdout` are never used to tune the router. When you fix the router because of a held-out case, move that case to the tuning group and add a new held-out one. `hub.py check` fails when accuracy drops below the limits in `tools/eval_routing.py`.

## Skills: is the result better with the skill?

`skills/<skill>/<case>/` holds a task. An agent does it several times with the skill and several times without, each time in a fresh temporary folder. A script, not a model, decides whether the result is right.

```bash
python tools/hub.py eval bug-diagnosis               # shows the number of runs and the maximum cost
python tools/hub.py eval bug-diagnosis --trials 5 --yes
```

| Status | Meaning |
|---|---|
| helps | More tasks passed with the skill, and luck is an unlikely explanation (Fisher's exact test, 5%) |
| too easy | The agent passes every time without the skill, so this task cannot show a gain. Add a harder case |
| no gain | At least 5 runs per arm and no clear difference |
| hurts | Fewer tasks passed with the skill |
| inconclusive | Too few runs to say |
| outdated | The skill changed after it was measured |

Results are saved in `results/` with the model, date and cost, and the catalog shows them, good or bad. A result holds for that model and those tasks only: a stronger model may not need the skill, and a weaker one may gain more.

## First results (2026-12-30)

Five core skills, one small task each, 5 runs with and 5 without, on `claude-haiku-5-5`. **None showed a gain.** Four tasks were too easy: the agent passed every time without the skill. `test-strategy` passed 2 of 5 both ways. Runs with a skill cost up to twice as much. This does not show that the skills are useless; it shows that these tasks cannot prove they help. Larger, messier tasks are the next step.

An earlier version of the `spec-writing` case showed 5 of 5 against 0 of 5. That win was false: the check rewarded the skill's own numbering, which the task never asked for. The check was removed. Other checks were corrected when they rejected right answers.

## Adding a case

1. `prompt.txt`: what a user would type. Never name the skill or hint at what the check looks for.
2. `workspace/`: the starting files. `solution/`: the files of a correct answer.
3. `check.py`: checks the outcome a user would care about, not whether the skill's own format was followed.
4. `python tools/hub.py eval <skill> --check-cases` proves the check fails on the untouched workspace and passes on the solution.

Read some failed answers (`--keep <folder>`) before trusting a result: a check can be wrong too, or can reward the skill's own format.

Pick a task where agents really fail. If they already pass without the skill, the case cannot show a gain.
