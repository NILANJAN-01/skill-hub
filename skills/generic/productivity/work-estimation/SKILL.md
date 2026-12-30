---
name: work-estimation
description: "Estimate how long work takes as an honest range instead of one hopeful number: split it, guess low, likely and high, add risks, simulate the total and explain it. Use when the user asks how long something will take, needs an estimate, quote, deadline or story points, or must say whether a date is realistic."
license: MIT
compatibility: The script needs Python 3.8+ (standard library only).
metadata:
  title: "Work estimation"
  category: productivity-tools
---

# Work estimation

**The failure this prevents:** adding up best cases, and promising the total.

`scripts/` is inside this skill's folder.

## When to use

- How long, how much, or "can we do it by June?"

## When NOT to use

- The scope is unclear: `clarify-requirements` first. An estimate for a vague request is a guess about a guess.

## Procedure

1. **Write down what is included**, what is not, and what "done" means (tested? released? documented?).
2. **Look for something similar** that is already finished, and how long it *really* took. This beats any calculation. Ask the user, or look at dates in the history.
3. **Split the work** into tasks of at most two days. Add what people forget: review, tests, fixing what the tests find, migration, release, documentation, waiting for others.
4. **Give each task three numbers in hours:** low (all goes well), likely, high (it goes badly, but not a disaster). The people who do the work should give them.
5. **Add risks as rows** with a chance in percent.
   ```csv
   task,low,likely,high,chance
   Login form,3,5,12,
   Import old users,4,8,30,
   Old data is broken,6,10,30,30
   ```
6. **Work out the range:**
   ```bash
   python scripts/estimate.py tasks.csv --hours-per-day 5
   ```
   Five focused hours a day is typical; use the team's own number if they have one.
7. **Compare with step 2.** If they are far apart, find out why before you answer.
8. **Answer with a range and what it depends on**, and what would make it smaller. Usually that is a short trial of the most uncertain task.

## Say it like this

> Most likely 9 to 13 working days for one person. I would promise 13. The import of old users is the largest unknown; one day of trying it out would narrow the range. Not included: the mobile app.

- A fixed date: turn it around. "By 1 June, A and B fit. C does not."
- Two people do not halve the time. Work out what can really run in parallel.
- Story points are for comparing tasks within one team. Do not convert them to hours for others.

## Safety rules for the agent

- Say that your own numbers are guesses, and what they are based on. How fast you write code says nothing about how long people need.
- Never lower an estimate because the answer is unwelcome. Offer less scope instead.
- Ask the user before an estimate goes to a client as a price or a promise.
