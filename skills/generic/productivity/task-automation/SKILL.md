---
name: task-automation
description: "Automate a repeated manual task safely: decide if it is worth it, record the steps, write a small script with a preview, undo and log, then schedule it. Use when the user does something by hand again and again, such as renaming, sorting or copying files, filling reports or moving data, or asks for a script, a scheduled task or a cron job."
license: MIT
compatibility: Works on any system. Needs permission to run scripts.
metadata:
  title: "Task automation"
  category: productivity-tools
---

# Task automation

**The failure this prevents:** a script that saves ten minutes a week, until the day it overwrites 400 files.

## When to use

- The same steps every day, week or release.

## When NOT to use

- Checks on every code change: `github-actions` or the `gitlab-ci-*` skills. A pattern for an AI agent to reuse: `contribute-skill`.

## Procedure

1. **Is it worth it?** Minutes each time × times a year, against the time to build it and keep it working. Rare or always different: write a checklist instead. First ask whether the task is needed at all.
2. **Watch one real run.** List each step, input, output, decision and exception. Ask: "When does this go differently?" Parts that need judgement stay with a person.
3. **Look for something ready-made** in the tools they already have: a filter, an export schedule, a built-in rule.
4. **Automate the dullest reliable part first.** Half of it this week is better than all of it never.
5. **Write it with these properties:**

   | Property | How |
   |---|---|
   | Shows first | Lists what it would do. Changes things only with `--apply` |
   | Can run twice | A second run does no harm: skip what is done |
   | Does not lose anything | Never overwrites. Moves to a dated folder instead of deleting |
   | Stops when surprised | Missing file, zero rows, 10 times more than usual: stop and say so |
   | Leaves a trace | A log with time, counts and errors, and an exit code other than 0 when it fails |
   | No fixed values in the code | Folders and names are options. Passwords come from the system's password store |

   Use the language the user's computer already has, and as few packages as possible.
6. **Test on copies**, with the odd cases: an empty folder, spaces and accents in names, a file that is open, the same name twice.
7. **Run it next to the manual way** once or twice, and compare the results.
8. **Then schedule it** (Task Scheduler, `cron`, `launchd`). Think of: the computer is off, another user account with other rights and folders, the time zone, two runs at once. Someone must be told when it fails; a job that silently stopped is worse than none.
9. **Hand over ten lines:** what it does, how to start, stop and undo it, where the log is, who to ask.

## Report

> **Automated:** ... **Still by hand:** ... **Start / undo:** ... **Tested with:** ... **Saves about:** ...

## Safety rules for the agent

- Ask before the first run with `--apply`, before scheduling, and before deleting, sending or paying anything.
- Work inside the folder the user named. Check the final path before you move or delete.
- Follow the rules of websites and employers. Do not get around logins, limits or captchas.
