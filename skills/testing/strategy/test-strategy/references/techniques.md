# Test design techniques

| The rule has... | Use | You get |
|---|---|---|
| A range or a limit | Boundary values | Just below, at, and just above each limit |
| Groups treated alike | Equivalence classes | One case for each group, valid and invalid |
| Several conditions together | Decision table | One case for each distinct outcome |
| Steps or modes | State transitions | Every allowed move, and the forbidden ones |
| Many independent options | Pairwise | Every pair of options once, instead of every combination |
| A user goal | Scenario | The journey, plus one failure at each step |
| No clear expected value | Properties | Something always true: "decode(encode(x)) equals x" |
| A rewrite | Comparison | Old and new give the same answer for the same input |

## Boundary example

Rule: a transfer of 0.01 to 1000.00 is allowed.

| Amount | Expected |
|---|---|
| 0.00 | rejected |
| 0.01 | accepted |
| 1000.00 | accepted |
| 1000.01 | rejected |

Then the shapes that are not numbers: empty, text, negative, three decimals, very large.

## Decision table example

Rule: video plays only when parked, or on a passenger display that the driver cannot see.

| Moving | Passenger display | Visible to driver | Plays |
|---|---|---|---|
| no | any | any | yes |
| yes | no | any | no |
| yes | yes | yes | no |
| yes | yes | no | yes |

"Any" means the condition does not change the outcome. If you are not sure that it does not, test both.

## State example

Order: `new -> paid -> shipped -> delivered`, and `new -> cancelled`.
Test each arrow once. Then the arrows that must not exist: ship before paying, cancel after shipping, pay twice. Most defects are in the second group.

## Exploratory session

Write a charter: *explore* the checkout *with* slow and dropped connections *to find* lost or doubled orders. Limit it to 60 to 90 minutes. Note what you tried, what surprised you, and what to automate.
