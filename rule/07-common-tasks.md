# 07. Common tasks

| Task | Steps |
|---|---|
| Add a skill | `python tools/hub.py new-skill <area>/<group>/<name> --plugin <plugin>` (registers it and adds prompts), replace the TODOs and the template text, then `python tools/hub.py check --changed` |
| Fix a request that routes to the wrong skill | Add it to `evals/routing.json`, edit `skill-router/references/routing-hints.json` or the description, then `python tools/eval_routing.py --failures`. Never copy the wording of a `holdout` case |
| Measure a skill | Add a case under `evals/skills/<skill>/` ([evals/README.md](../evals/README.md)), then `python tools/hub.py eval <skill> --trials 5 --yes` (uses your agent account) and commit `evals/results/<skill>.json` |
| Merge or rename a skill | Move the folder, then map the old name to the new one in `.claude-plugin/renamed-skills.json`, so old names keep working |
| Add a category | `hub.py new-skill ... --plugin <new> --plugin-title "Title" --plugin-description "..."` for its first skill, or by hand: a plugin entry in `marketplace.json` and a title in `CATEGORY_TITLES` |
| Support a new agent | Add an entry to `AGENTS` in `tools/install.py` from official docs (`project`, `global`, `also_reads`, `global_also_reads`, and `detect`), rebuild, check with `python tools/install.py --detect` |
| Generate skills from a PDF | Follow `skills/generic/hub/skillforge/SKILL.md` |
| Add a group | Create the folder `skills/<area>/<group>/`; nothing to register |
| Add an area | Add it to `AREAS` in `tools/hublib.py`, create `skills/<area>/` (with a `README.md` if empty), rebuild |
| Move a skill | `git mv` its folder, update its path in `marketplace.json`, rebuild and validate |
| Change user-facing install steps | Edit `GUIDE.md` and the README Install section |
| Browse the catalog locally | `python -m http.server`, open http://localhost:8000 |
