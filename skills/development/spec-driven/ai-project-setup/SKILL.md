---
name: ai-project-setup
description: "Get a repository ready for AI-driven development: find the real build and test commands, write a short agent instruction file, glossary and guardrails, and agree how work flows from spec to review. Use when a team or project starts using AI coding agents, or when agents keep guessing commands or breaking conventions."
license: MIT
compatibility: Works with any agent, language and domain. Needs permission to run the project's own build and tests.
metadata:
  title: "AI project setup: make a repo ready for agents"
  category: spec-driven-tools
---

# AI project setup

**The failure this prevents:** every session the agent rediscovers the project, guesses the test command, invents words for things that already have names, and "finishes" without proof.

The result is small: one instruction file of about a page, one glossary, and one command that proves a change works.

## When to use

- A new or existing project starts using AI agents, or moves from ad-hoc prompting to spec-driven work.
- Agents keep running wrong commands, editing generated files or ignoring conventions.

## When NOT to use

- Writing the first feature's spec: `spec-writing`.
- Documenting the architecture for people: `repo-architecture`.

## Procedure

1. **Look first.** Read the README, build files, CI config, existing agent instruction files and the last 20 commits. CI is the best evidence of the real commands.
2. **Prove the commands.** Run install, build, one test, all tests and lint. Record the exact command, how long it takes and whether it passes *today*. A command you did not run is marked "not verified".
   - No test command, or it takes too long to run after each change? That is the first problem to solve. Tell the user before going on: agents are only as good as the check they can run.
3. **Ask the user only what the repo cannot answer**, in one message: what must never be touched, what needs human approval, which domain rules apply (`domain-profiles`), where tickets live.
4. **Write the instruction file** from [assets/AGENTS.template.md](assets/AGENTS.template.md). `AGENTS.md` at the root is the common choice; if the project already has an instruction file, extend that one. Agents that read a different file name get a one-line pointer to it, not a copy.
   - Keep it under about 100 lines. It is read in every session.
   - Include only what an agent would get wrong without it. Delete anything a linter, type checker or test already enforces.
5. **Start the glossary** (`GLOSSARY.md`): 5 to 15 words the code and the business use, one line each, with the word to avoid. Only words you found in the code or heard from the user.
6. **Add guardrails that run by themselves.** Prefer a check to a sentence: pre-commit or CI for formatting, tests and secrets. Propose them; add them only when the user agrees.
7. **Try it.** Start a fresh session, or a sub-agent with no context, and ask it to make one tiny change using only the instruction file. Whatever it had to guess goes into the file; whatever it never used comes out.

**Finished when:** a fresh agent can build, test and make a small change without asking a question the file should have answered.

## The way of working to agree on

| Size of change | Path |
|---|---|
| One sentence describes it | Change, test, `change-review` |
| Bug | `bug-diagnosis`, then `change-review` |
| Feature | `clarify-requirements`, `spec-writing`, `spec-to-tasks`, `spec-implement` for each task, `change-review`, `ship-change` |
| Regulated or safety-related | The feature path, plus `domain-profiles`, `test-strategy` and a requirement-to-test trace |

People approve the spec and the merge. Agents do the work between.

## Moving an existing team over

Start with one real, low-risk feature and one volunteer, not a mandate. Compare it with a similar earlier feature: time to merge, review rounds, defects found later. Keep what helped, drop what did not, then widen.

## Safety rules for the agent

- Never put secrets, tokens, customer data or internal host names in instruction files.
- Do not overwrite an existing instruction file. Show the change and let the user accept it.
- Ask before running anything that deploys, migrates data, publishes or costs money, even if CI runs it.
