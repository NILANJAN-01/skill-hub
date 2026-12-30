---
name: work-planning
description: "Plan a day or week that fits the time available: collect tasks, rank them by consequence, cut or move the rest, and protect focus time. Use when the user has too much to do, asks what to do first, wants to prioritise a to-do list or backlog, plan a day, week or sprint, or feels overloaded."
license: MIT
compatibility: Works with any agent. Nothing to install.
metadata:
  title: "Work planning"
  category: productivity-tools
---

# Work planning

**The failure this prevents:** a neat list of 40 hours of work for a week with 15 free hours.

## When to use

- Too many tasks, unclear priorities, planning a day, week or sprint.

## When NOT to use

- Breaking one feature into tasks: `spec-to-tasks`. How long one thing takes: `work-estimation`.

## Procedure

1. **Collect everything** in one list: tasks, promises, deadlines, meetings. Write each as a next action: "Ask Lee for the test data", not "Data".
2. **Count the real time.** Working hours minus meetings, minus about a third for messages and surprises. Show this number; the plan must fit in it.
3. **Rank by consequence.** For each: what happens if it is not done this week? Who is waiting?

   | | Matters | Does not matter much |
   |---|---|---|
   | **Has a date** | Do first | Do quickly, or hand over |
   | **No date** | Give it a time slot, or it never happens | Drop it |

   Equal? First what unblocks others, then the smallest.
4. **Choose up to three results** for the week, and one for each day.
5. **Fit it in.** Difficult work goes into blocks of 60 to 120 minutes at the user's best time of day. Group small tasks. Leave some space empty.
6. **Say what will not happen.** List what is moved, handed over or dropped, and who must be told. This is the most useful part of the plan.
7. At the end of the day or week: what was done, what moved, why. A task that moved three times is too big, unclear or unimportant: change it or drop it.

## Format

```markdown
Free time: 16 h. Planned: 13 h.
**Results this week:** 1. ... 2. ... 3. ...
| Day | Main result | Also |
|---|---|---|
**Not this week:** ... (tell Sam)
```

## Safety rules for the agent

- The user decides. Give your order and the reason, and ask only about conflicts you cannot settle.
- Do not invent deadlines or durations. Mark guesses as guesses.
- Do not plan evenings or weekends unless asked. If it does not fit, say so plainly.
- Ask before changing a calendar or ticket, or writing to anybody.
