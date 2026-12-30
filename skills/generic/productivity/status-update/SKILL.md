---
name: status-update
description: "Write a short, honest status update from real evidence (git commits, tickets, notes): a daily standup, weekly report, project status or update for a manager or client. Use when the user asks what they did this week, or for a standup, weekly status, progress report, sprint summary or a list of achievements for a review."
license: MIT
compatibility: The commit script needs git and Python 3.8+ (standard library only).
metadata:
  title: "Status updates"
  category: productivity-tools
---

# Status updates

A status update answers three questions: are we on track, what changed, and what do you need from me? A list of activities answers none of them.

## When to use

- Standup, weekly or project update; a summary for a performance review.

## When NOT to use

- Release notes: `ship-change`. An outage: `incident-postmortem`.

## Procedure

1. Settle the reader, the period and the goal the work belongs to. A manager wants results and risks; the team wants blockers.
2. Collect evidence:
   ```bash
   python scripts/git_activity.py . ../other-repo --since "7 days ago"
   ```
   `scripts/` is inside this skill's folder. Add tickets, reviews and notes the user has. Commits miss meetings, reviews, support and thinking, so ask: "What took time that is not in here?"
3. Group by result, not by commit. "Refunds work in the test environment (PAY-12)", not five commit messages.
4. Use exact words for state: **done** (in use, or merged: say which), **in progress**, **blocked**, **not started**. "90% done" says nothing; name what is left.
5. Put bad news first: what is late, why, the effect, and the plan.
6. Shorten. A standup has at most 5 lines, a weekly update fits on one screen.

## Format

```markdown
**Status:** on track | at risk | late: <one sentence>
**Done:** result, and why it matters
**Next:** what the reader can expect, and by when
**Risks and blockers:** what, effect, who can help
**Need from you:** one clear request with a date, or "nothing"
```

For a review: result, your own part in it, and evidence (number, link, feedback). Say "we" for team results.

## Safety rules for the agent

- Never claim more than the evidence shows. Merged is not released; written is not tested.
- Report only on the person asking. Do not compare colleagues by commit counts; they do not measure work.
- Leave out customer names, security problems and secrets when the reader is outside the team.
- Show the text before posting it.
