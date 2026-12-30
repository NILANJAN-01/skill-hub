---
name: incident-postmortem
description: "Help during an outage and learn from it afterwards: limit the damage, keep a timeline, tell people, then write a blameless postmortem with causes and actions that get done. Use when production is down or degraded, during an incident, or when the user asks for a postmortem, incident report, root cause analysis (RCA) or a status page message."
license: MIT
compatibility: Works with any agent. Nothing to install.
metadata:
  title: "Incidents and postmortems"
  category: productivity-tools
---

# Incidents and postmortems

## When to use

- Something is broken for users right now.
- An incident is over and needs a report.

## When NOT to use

- A bug with no urgent effect: `bug-diagnosis`.
- A security breach: follow the organisation's security process first. Keep the evidence; there may be legal deadlines for reporting.

## While it is happening

1. **Effect first:** who cannot do what, since when, is it growing? One sentence.
2. **Limit the damage before you look for the cause.** Undo the last change, switch the feature off, move traffic, add capacity. Ask first: "What changed just before it started?"
3. **One change at a time, and write it down** with the time and the result. That is your timeline.
4. **One person leads**, others investigate, one informs. Alone? Set a timer for the messages.
5. **Tell people early and regularly**, even without news:
   > **Checkout is failing for some customers** since 14:05 UTC. Orders already placed are safe. We are undoing a change from this morning. Next update at 14:45 UTC.
6. **It is over** when users can work again and you have watched it for a while, not when the graph first looks better.
7. Save logs, graphs and chat before they expire.

## Afterwards: the postmortem

1. Build the timeline from logs and messages, in one time zone: started, noticed, understood, limited, solved. The gaps between them show what to improve.
2. Ask "how could this happen?", not "who did it?". If a person could make the mistake, the system allowed it. Write roles, not names.
3. Follow the causes past the first one: why it broke, why nothing caught it, why it was noticed late, why it took so long. There is rarely one root cause.
4. Separate **shown** from **assumed**, and say how to check the assumed ones.
5. Choose few actions. Each has one owner, a date and a ticket, and changes the system: a test, a limit, an alarm, an automatic undo. "Be more careful" and "more training" are not actions.

```markdown
# <What failed for users>, <date>
**Effect:** who, how many, how long. **Status:** solved
## Timeline (UTC)
## Causes
## What went well, what was luck
## Actions
| Action | Prevents, detects or limits | Owner | By |
|---|---|---|---|
```

## Safety rules for the agent

- Never restart, undo, delete or change anything in production yourself. Give the command, its effect and how to undo it, and let the user run it.
- Do not state a cause before it is shown, least of all in a public message.
- Invent no times or numbers: write "unknown".
- Remove customer data, secrets and internal addresses from anything that leaves the team.
