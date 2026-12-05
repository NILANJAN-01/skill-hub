---
name: android-failure-triage
description: "Triage a failed Android or Android Automotive build or test run: combine Gradle log, JUnit results and logcat into one ranked report and bug ticket draft, and measure time saved. Use when a CI job, build or device test failed."
license: MIT
compatibility: Needs Python 3.8+ (standard library only) and, next to it, the android-logcat-analyzer, gradle-android and junit-run-reports skills.
metadata:
  title: "Android failure triage"
  category: android-automation
  requires: android-logcat-analyzer, gradle-android, junit-run-reports
---

# Android failure triage

From the artifacts of one failed run to a ranked report and a bug ticket draft, then a record of what it saved.

`scripts/` is the folder inside this skill's folder. Run commands from the project root.

## When to use

- A CI job, nightly run, Gradle build or on-device test failed and the cause is unknown.
- Several artifacts exist (build log, test results, logcat or bugreport) and need one picture.
- The user wants to measure how long triage takes with and without help.

## When NOT to use

- Only one artifact and a narrow question: `android-logcat-analyzer`, `gradle-android` or `junit-run-reports` directly.
- Capturing logs from a device: `adb-debug`.

## Safety rules for the agent

- The report quotes log lines. Obvious tokens, passwords and addresses are masked, but check it before sharing; do not send logs to an outside service.
- Report the ranking as a starting point. Say "cause not confirmed" until the code or a rerun confirms it.
- Create a ticket in a tracker only after the user has read the draft and said yes.
- Never estimate pilot minutes; record only what the user measured.

## Procedure

1. **Collect** from the same run: the Gradle log, `build/test-results` or `surefire-reports`, and logcat or a bugreport.
2. **Triage.**
   ```bash
   python scripts/triage.py run build.log logcat.txt app/build/test-results --package com.example.app --out triage-report
   ```
   Exit 0 nothing found, 1 findings, 2 nothing analysable. It writes `TRIAGE.md` and `triage.json`.
3. **Check the top finding**: open the file and line in "Where", read the code, and look under "Coverage" for inputs that were not analysed.
4. **Confirm** with the cheapest test: rerun the failing task or test, or reproduce on the device.
5. **Finish the ticket draft**: reproduction steps, expected result, build and device, and the cause only if confirmed.

## Pilot: measure before claiming savings

Use real past failures. Time the manual triage first (or take it from the ticket history), then the assisted one, including the time spent checking the answer.

```bash
python scripts/triage.py pilot add --case BUG-12 --manual-minutes 45 --assisted-minutes 12 --correct yes \
    --manual-tokens 0 --assisted-tokens 8000
python scripts/triage.py pilot report --hourly-rate 40
```

Token counts are optional; take them from the agent's usage report, never from memory. Record every case, including wrong ones. Fewer than 10 cases is not evidence. Different people for the two timings gives a fairer comparison, because solving a case twice is faster the second time.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `install the X skill` | Install it into the same skills folder |
| `not recognised` | Pass the Gradle console log, JUnit XML, or logcat in `threadtime`, `time` or `brief` format |
| No findings but the run failed | Check "Coverage"; native or system problems may need the full bugreport zip |
| Too much unrelated device noise | Add `--package` |
