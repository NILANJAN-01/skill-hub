---
name: clarify-requirements
description: "Interview the user until a vague idea is clear enough to specify: ask the few questions that change the outcome, each with a recommended answer, and look up facts instead of asking. Use when a feature request is vague, when planning a feature before coding, or when the user says grill me, challenge my plan or help me think this through."
license: MIT
compatibility: Works with any agent, language and domain.
metadata:
  title: "Clarify requirements: ask before building"
  category: spec-driven-tools
---

# Clarify requirements

**The failure this prevents:** the agent and the user each picture something different, and find out after the code is written.

## When to use

- "Add login", "make a dashboard", "improve onboarding": requests where two sensible people would build different things.
- The user wants a plan challenged before committing to it.

## When NOT to use

- The request is already precise, or a wrong guess costs a minute to undo. Do it and state what you assumed.
- A bug report: `bug-diagnosis` finds the facts.

## Procedure

1. **Say it back.** In two sentences: who has the problem, and what will be different for them. If you cannot, that is your first question.
2. **Find the facts yourself.** Read the code, docs, data and tickets. Never ask the user something the repository can answer.
3. **List the decisions**, not the topics. A decision is worth asking about only if a different answer changes what gets built. Cover:
   - **People:** who uses it, who is affected, who says it is done.
   - **Edges of scope:** what it will *not* do. This is the most useful question and the least asked.
   - **Behaviour:** the main path, then what happens when each step fails.
   - **Data:** where it comes from, who may see it, how long it is kept.
   - **Limits:** load, speed, platforms, laws and standards (`domain-profiles`).
   - **Release:** who gets it first, how it is turned off.
4. **Ask in rounds.** Each round holds only questions that can be answered now, at most five. Later questions wait for the answers they depend on. Number them, give your recommendation and what it costs:

   > **1. Can one account be signed in on two devices?** I recommend yes: blocking it needs session tracking and creates support calls. "Yes" accepts this.

5. **Push back once** when an answer conflicts with the code, an earlier answer or the stated goal. Show the conflict. Then accept the user's decision.
6. **Stop** when the remaining unknowns would not change the design. Do not interview for completeness.
7. **Write the summary** and ask the user to confirm it: goal, non-goals, decisions with reasons, facts found with their source, and open questions with an owner.

**Finished when:** the user confirms the summary and every open question has someone who will answer it. Do not start building before that.

Next: `spec-writing` turns the summary into requirements. For a small change, go straight to the work.

## Rules

- "I don't know" is a valid answer. Offer the option that is cheapest to change later, and record it as an assumption.
- If the user says "just build it", pick the recommendations, list them in five lines and go.
- Do not hide a decision inside a paragraph. One question, one decision.
