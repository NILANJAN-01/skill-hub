---
name: domain-profiles
description: "Domain checklists that turn a general spec, test plan or review into one that fits the field: automotive and embedded, Android Automotive and AOSP, banking and payments, web, desktop, and QA teams. Lists the rules, failure cases and evidence each one expects. Use when work is in one of these domains or must meet a standard or regulation."
license: MIT
compatibility: Works with any agent. Reference material only, not legal, safety or compliance advice.
metadata:
  title: "Domain profiles: automotive, AAOS, banking, web, desktop, QA"
  category: spec-driven-tools
---

# Domain profiles

**The failure this prevents:** technically good work that is rejected because it ignores what everyone in that field knows.

Each profile is one page: questions to settle, requirements people forget, failure cases to test, the evidence reviewers ask for, and what an AI agent must not do alone.

| Working on | Read |
|---|---|
| Vehicle software, ECUs, embedded C or C++, functional safety | [references/automotive.md](references/automotive.md) |
| Android Automotive apps, car services, AOSP platform or vendor code | [references/android-aaos-aosp.md](references/android-aaos-aosp.md) |
| Banking, payments, cards, ledgers, insurance | [references/banking.md](references/banking.md) |
| Websites, web apps, online shops, public APIs | [references/web.md](references/web.md) |
| Windows, macOS or Linux desktop applications | [references/desktop.md](references/desktop.md) |
| A test or QA team adopting AI, in any domain | [references/qa.md](references/qa.md) |
| Anything else | [references/new-domain.md](references/new-domain.md) |

## Procedure

1. **Pick the profile** from the user's words or the repository. Two can apply, such as a banking website. Read only those.
2. **Ask which rules really apply.** The profile names common standards. The user's organisation decides which bind them and in which edition. Do not assert that a rule applies because a profile mentions it.
3. **Use it at the right moment:**
   - **Spec:** answer the "Settle first" questions; add the missing requirements with IDs (`spec-writing`).
   - **Tests:** turn "Failure cases" into tests (`test-strategy`).
   - **Review:** check "Evidence" and "Not by an agent alone" (`change-review`).
4. **Say what you did not cover.** List rules you know exist but could not check against their text.

**Finished when:** each item of the profile is a requirement, a test, or marked "does not apply" with a reason.

## Rules for the agent

- **Never claim compliance, certification or safety.** You can prepare evidence; a qualified person makes that judgement.
- Do not quote clause numbers from memory. Quote the document the user gives you, or say the number needs checking. Standards change: confirm the edition.
- Keep real customer, card, vehicle and location data out of prompts, tests and logs. Use made-up data.
