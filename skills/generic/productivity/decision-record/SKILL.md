---
name: decision-record
description: "Compare options fairly, recommend one, and record the decision so that nobody has to argue it again: context, options, criteria, choice, consequences. Use when choosing between tools, libraries, vendors, designs or approaches, or when the user asks for an ADR, a decision log, a trade-off analysis, pros and cons or a comparison table."
license: MIT
compatibility: Works with any agent. Nothing to install.
metadata:
  title: "Decision records"
  category: productivity-tools
---

# Decision records

## When to use

- A choice that is expensive to reverse, affects others, or keeps being discussed again.
- Writing down why something was decided earlier.

## When NOT to use

- Easy to undo: just choose, and say so. The shape of an interface in code: `design-it-twice`. The facts are missing: `research-brief` first.

## Procedure

1. **Write the question in one sentence**, with who decides and by when.
2. **List what must be true** (budget, licence, skills, laws, existing systems). An option that fails one of these is out. Say which one.
3. **Choose three to five criteria before you look at the options**, most important first. Otherwise the criteria end up describing the favourite.
4. **List two to four real options.** Include "change nothing". Leave out options nobody would choose.
5. **Find evidence for each criterion.** Documentation, a price list, a measurement, a small trial. Mark each statement as *checked* or *assumed*.
6. **Compare in a table** with facts, not points. "Backup: daily, 7 days kept" helps; "Backup: 4/5" hides the reason.
7. **Recommend one.** Give the main reason, what you give up, and what would change your mind.
8. **Try to prove it wrong:** a year from now it failed. Why?
9. When the person who decides has decided, save the record next to the work, for example `docs/decisions/0007-use-postgresql.md`. Follow the format the project already has.

## Format

```markdown
# 7. Use PostgreSQL for orders
Date: 2026-03-02. Status: proposed | accepted | replaced by 12. Decided by: ...

## Context
What makes a decision necessary now, and what must be true.

## Options
| | A | B | Change nothing |
|---|---|---|---|

## Decision
We will ... because ...

## Consequences
Better: ... Worse: ... To do: ... Look at this again when: ...
```

One page. An accepted record is not rewritten: a new decision gets a new record that replaces it.

## Safety rules for the agent

- You recommend; a person decides. Leave the status at "proposed" until they do.
- Prices, limits, versions and licences change: look them up, with the date, instead of remembering them.
- Say so if the user already has a favourite and the evidence points elsewhere.
- For legal, medical or large financial choices, name the expert who must check it.
