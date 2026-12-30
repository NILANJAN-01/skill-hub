# Example prompts

<!-- Generated from examples/prompts.json by tools/build_catalog.py - do not edit by hand. -->

384 things you can say to your AI coding agent, for all 113 skills. Install a skill ([guide](../GUIDE.md)), then just ask: the agent loads the skill when your request matches its description. To force a skill, start with *"Use the &lt;skill-name&gt; skill: …"*.

**Categories:** [Spec-driven development: from idea to release](#spec-driven-development-from-idea-to-release) · [Hub tools](#hub-tools) · [Android: UI tests & logcat](#android-ui-tests--logcat) · [ADB: connect, control & debug Android devices](#adb-connect-control--debug-android-devices) · [AOSP & Android Automotive platform](#aosp--android-automotive-platform) · [Gradle: Android setup, diagnosis & tests](#gradle-android-setup-diagnosis--tests) · [Repositories: read & document](#repositories-read--document) · [GitLab: CI/CD pipelines](#gitlab-cicd-pipelines) · [Writing: blog, CV & docs](#writing-blog-cv--docs) · [Images: pixels & description](#images-pixels--description) · [Video: frames, pixels & description](#video-frames-pixels--description) · [Testing: unit tests & reports](#testing-unit-tests--reports) · [Shell: PowerShell on Windows](#shell-powershell-on-windows) · [Learning: Python tutor & interview notes](#learning-python-tutor--interview-notes) · [YouTube: lecture overviews (study & tech only)](#youtube-lecture-overviews-study--tech-only) · [AI efficiency: save tokens & cost](#ai-efficiency-save-tokens--cost) · [Context management: handoffs, memory & context windows](#context-management-handoffs-memory--context-windows) · [AI agents: prompts, MCP, tools, evals & RAG](#ai-agents-prompts-mcp-tools-evals--rag) · [Software design: deep modules, errors, comments & guardrails](#software-design-deep-modules-errors-comments--guardrails) · [Code quality: linting for any language](#code-quality-linting-for-any-language) · [Playwright: E2E tests, debugging, CI & browser agent](#playwright-e2e-tests-debugging-ci--browser-agent) · [Robot Framework: suites, libraries, results & CI](#robot-framework-suites-libraries-results--ci) · [UI Automator: Android UI tests in Kotlin & Java](#ui-automator-android-ui-tests-in-kotlin--java) · [JUnit 6: Java & Kotlin tests, migration & reports](#junit-6-java--kotlin-tests-migration--reports) · [API testing: REST APIs of web applications](#api-testing-rest-apis-of-web-applications) · [Security: secrets, dependencies & LLM apps](#security-secrets-dependencies--llm-apps) · [Cypress](#cypress) · [Pytest](#pytest) · [Build & deliver: GitHub Actions & Docker](#build--deliver-github-actions--docker) · [Databases: safe schema changes](#databases-safe-schema-changes) · [Web: accessibility](#web-accessibility) · [Productivity: plan, decide, report](#productivity-plan-decide-report) · [Android and Android Automotive apps](#android-and-android-automotive-apps) · [Git: getting started](#git-getting-started) · [Git: branching & merging](#git-branching--merging) · [Git: remotes & collaboration](#git-remotes--collaboration) · [Git: power tools](#git-power-tools) · [Git: customization & hooks](#git-customization--hooks) · [Git: internals](#git-internals) · [Git: other systems & APIs](#git-other-systems--apis) · [Git: full reference](#git-full-reference)

## Spec-driven development: from idea to release

Install the whole category: `--plugin spec-driven-tools`

### AI project setup: make a repo ready for agents

[`ai-project-setup`](../skills/development/spec-driven/ai-project-setup/SKILL.md) · install: `--skill ai-project-setup`

- “Our team wants to start using AI coding agents on this repo. Set it up properly.”
- “The agent keeps guessing the wrong test command. Write an AGENTS.md that fixes that.”
- “How do we move an existing project to AI-driven development?”

### Bug diagnosis: reproduce, explain, then fix

[`bug-diagnosis`](../skills/development/spec-driven/bug-diagnosis/SKILL.md) · install: `--skill bug-diagnosis`

- “Totals are sometimes wrong after a refund. Find out why.”
- “This worked last week and now it hangs. Diagnose it before changing anything.”

### Change review: defects and spec conformance

[`change-review`](../skills/development/spec-driven/change-review/SKILL.md) · install: `--skill change-review`

- “Review my pull request for real bugs.”
- “Does this branch do everything the spec asked for?”

### Clarify requirements: ask before building

[`clarify-requirements`](../skills/development/spec-driven/clarify-requirements/SKILL.md) · install: `--skill clarify-requirements`

- “Grill me about this feature idea before we build anything.”
- “I want to add login to my app but I haven't thought it through.”
- “Challenge my plan and find what I missed.”

### Domain profiles: automotive, AAOS, banking, web, desktop, QA

[`domain-profiles`](../skills/development/spec-driven/domain-profiles/SKILL.md) · install: `--skill domain-profiles`

- “We build infotainment software for cars. What should our specs and tests cover?”
- “What do reviewers expect as evidence for a payments feature?”
- “Our QA team wants to move to AI-driven testing. Where do we start?”

### Implement from a spec: one tested slice at a time

[`spec-implement`](../skills/development/spec-driven/spec-implement/SKILL.md) · install: `--skill spec-implement`

- “Implement task T3 from tasks.md, test first.”
- “Build the password reset endpoint from this ticket using TDD.”

### Ship a change: PR, release and rollback

[`ship-change`](../skills/development/spec-driven/ship-change/SKILL.md) · install: `--skill ship-change`

- “Write the PR description for this branch.”
- “Is this ready to release, and how would we roll it back?”

### Spec to tasks: small slices with proof

[`spec-to-tasks`](../skills/development/spec-driven/spec-to-tasks/SKILL.md) · install: `--skill spec-to-tasks`

- “Break this spec into tasks an agent can build one at a time.”
- “Split this PRD into tickets in a sensible order.”

### Spec writing: requirements an agent can build and test

[`spec-writing`](../skills/development/spec-driven/spec-writing/SKILL.md) · install: `--skill spec-writing`

- “Write a spec for the export feature with testable acceptance criteria.”
- “Turn this ticket into requirements we can trace to tests.”
- “Which requirements in our spec have no test?”

### Test strategy: what to test, where and why

[`test-strategy`](../skills/testing/strategy/test-strategy/SKILL.md) · install: `--skill test-strategy`

- “Write a test plan for the new transfer limit feature.”
- “What should we include in regression for this release?”

## Hub tools

Install the whole category: `--plugin hub-tools`

### Contribute a skill to the hub

[`contribute-skill`](../skills/generic/hub/contribute-skill/SKILL.md) · install: `--skill contribute-skill`

- “Add a new skill called docker-compose-basics to skill-hub.”
- “validate_skills.py says my skill is 'not listed in any plugin'. How do I fix it?”
- “Create a new plugin category in skill-hub for Kubernetes skills.”

### Find & install hub skills

[`find-skills`](../skills/generic/hub/find-skills/SKILL.md) · install: `--skill find-skills`

- “Is there a skill in skill-hub for git submodules? Which plugin has it?”
- “What skills does skill-hub offer for working with Git remotes?”
- “Find me a skill that helps with resolving merge conflicts and install it for this project.”

### Skill dispatcher

[`skill-dispatcher`](../skills/generic/hub/skill-dispatcher/SKILL.md) · install: `--skill skill-dispatcher`

- “Analyse this logcat for crashes, and also write Python unit tests for utils.py. Run them in parallel so it's faster.”
- “Split this request into tasks, assign a skill to each and run the independent ones as parallel sub-agents.”
- “Set up a prompt-submit hook so every prompt I type is routed to the right skills automatically.”
- “Which parts of this job can run at the same time, and which have to wait for an earlier result?”

### Skill orchestrator

[`skill-orchestrator`](../skills/generic/hub/skill-orchestrator/SKILL.md) · install: `--skill skill-orchestrator`

- “Which of my installed skills should I use to analyse this logcat and write a bug report?”
- “Chain the right skills to read this repo and then write a blog post about it.”
- “Check that the skills I need for Android UI testing have everything they need installed.”
- “Plan this job step by step across skills and keep track of the results as we go.”

### Skill router

[`skill-router`](../skills/generic/hub/skill-router/SKILL.md) · install: `--skill skill-router`

- “Which of my skills fits this request: my app keeps crashing after the last update?”
- “Break this down and pick the right skills: analyse the logcat, then write up a bug report for the team.”
- “Before you start, check what you need from me and which installed skills apply to this task.”
- “I'm not sure which skill to use for this. Route it for me.”

### Skillforge: PDF to skills

[`skillforge`](../skills/generic/hub/skillforge/SKILL.md) · install: `--skill skillforge`

- “Turn this Kubernetes handbook PDF into Agent Skills.”
- “Generate skills only for 'backup, restore, replication' from postgres-manual.pdf.”
- “Show me the plan of skills skillforge would create from book.pdf before writing anything.”

### URL to skill: build a skill from a web page

[`url-to-skill`](../skills/generic/hub/url-to-skill/SKILL.md) · install: `--skill url-to-skill`

- “Create a skill from https://docs.python.org/3/library/json.html and save it for later.”
- “Turn the docs under https://docs.example.com/cli/ into one skill called example-cli.”
- “Refresh the skill we generated from that web page last month.”
- “Save this internal wiki page as a skill: http://wiki.corp.local/build-guide”

## Android: UI tests & logcat

Install the whole category: `--plugin android-automation`

### Android failure triage

[`android-failure-triage`](../skills/testing/aaos-testing/android-failure-triage/SKILL.md) · install: `--skill android-failure-triage`

- “Our Android CI run failed. Here are the build log, test results and logcat; find the cause and draft a bug ticket.”
- “Triage last night's head unit test failures and tell me where to start.”
- “Record how long this failure took to triage by hand and with the tool, and report the savings.”

### Android logcat analyzer

[`android-logcat-analyzer`](../skills/testing/aaos-testing/android-logcat-analyzer/SKILL.md) · install: `--skill android-logcat-analyzer`

- “Here's logcat.txt from the failed test run. Why did the app crash?”
- “The app froze and then closed on my phone. It's still plugged in, can you check the device log?”
- “Find all the ANRs and service crashes for com.example.player in this bugreport zip.”
- “Our head unit keeps restarting the media service. What does this logcat say?”

### Android UIAutomator dump to locators

[`android-uiautomator-locators`](../skills/testing/aaos-testing/android-uiautomator-locators/SKILL.md) · install: `--skill android-uiautomator-locators`

- “Here's window_dump.xml from our head unit. Generate a JSON with keyword names and resource ids for our tests.”
- “Convert all the window_dump.xml files in dumps/ into locator JSON files in tests/locators.”
- “Dump the current screen from the connected device and generate the locator JSON.”
- “This Compose screen has no resource-ids. Give me the best locators you can from this uiautomator dump.”

## ADB: connect, control & debug Android devices

Install the whole category: `--plugin adb-tools`

### adb debugging: logcat, dumpsys, bug reports, snapshots

[`adb-debug`](../skills/external-tools/adb/adb-debug/SKILL.md) · install: `--skill adb-debug`

- “Show me the logcat errors from com.example.app and save them to a file.”
- “My app crashed on the device. Capture the crash log and tell me what happened.”
- “Create a bug report and a memory and graphics snapshot of my app.”
- “Run the instrumented test CartTest#totalIsSummed through adb and show the result.”

### adb device control: apps, files, screen, settings

[`adb-device-control`](../skills/external-tools/adb/adb-device-control/SKILL.md) · install: `--skill adb-device-control`

- “Install app-debug.apk on my connected phone and start it.”
- “Take a screenshot and a 20 second screen recording of the device.”
- “Pull the Download folder report.pdf from the phone to my computer.”
- “Grant the camera permission to com.example.app and show its version and permissions.”

### adb setup, USB and wireless connection, troubleshooting

[`adb-connect`](../skills/external-tools/adb/adb-connect/SKILL.md) · install: `--skill adb-connect`

- “adb devices shows my phone as unauthorized. How do I fix it?”
- “Pair my Android 14 phone with adb over Wi-Fi.”
- “adb is not recognized on Windows. Install it and get my device connected.”
- “adb says more than one device/emulator. Help me pick the right one.”

### adb: command reference, safety check and central script

[`adb-tool`](../skills/external-tools/adb/adb-tool/SKILL.md) · install: `--skill adb-tool`

- “Which adb command copies a file from my phone to the computer, and is it safe to run?”
- “List every adb command that can delete data or reboot the device.”
- “Run adb shell pm clear on my test app, but check the risk first.”
- “Check my adb setup and tell me what is wrong.”

## AOSP & Android Automotive platform

Install the whole category: `--plugin aosp-tools`

### Android platform APIs from the AOSP source

[`android-platform-apis`](../skills/development/aosp/android-platform-apis/SKILL.md) · install: `--skill android-platform-apis`

- “Is PowerManager.reboot a public API, and which permission does it need on Android 14?”
- “My app gets NoSuchMethodError on Android 13 for a framework call. Since which version does it exist?”
- “How does PowerManager reach the system service, and where is the permission checked?”

### AOSP and AAOS platform development

[`aosp-platform`](../skills/development/aosp/aosp-platform/SKILL.md) · install: `--skill aosp-platform`

- “Fix this avc: denied for my vendor service without making the domain permissive.”
- “Add a vendor property to the Vehicle HAL and read it from an app.”
- “Which lunch target do I use to build AOSP for Cuttlefish?”

### Car service APIs (android.car)

[`car-service-apis`](../skills/development/aosp/car-service-apis/SKILL.md) · install: `--skill car-service-apis`

- “Which CarService manager do I use to control the volume of one audio zone, and can a normal app call it?”
- “Write a client that listens to user switches in the car and survives a CarService restart.”
- “getCarManager returns null for the cluster service. Why?”

## Gradle: Android setup, diagnosis & tests

Install the whole category: `--plugin gradle-tools`

### Gradle for Android: setup, diagnosis, libraries and testing

[`gradle-android`](../skills/external-tools/gradle/gradle-android/SKILL.md) · install: `--skill gradle-android`

- “My Android build fails with 'Unsupported class file major version 65'. Find out why and fix it.”
- “Check my Gradle setup: JDK, wrapper, AGP and Kotlin versions, and SDK path.”
- “Add Retrofit to the app module using the version catalog.”
- “Run only the CartTest.totalIsSummed unit test and tell me where the report is.”
- “Here is my Gradle build log: why did the sync fail and what is the fix?”

## Repositories: read & document

Install the whole category: `--plugin repo-tools`

### Repo architecture, code flow and health audit

[`repo-architecture`](../skills/development/repo/repo-architecture/SKILL.md) · install: `--skill repo-architecture`

- “Make an architecture diagram of this repo as ARCHITECTURE.md with an HLD and the main code flows.”
- “Audit this repository and give me a health score with the top findings and how to fix them.”
- “Draw a component diagram for https://github.com/owner/project and explain the main request flow.”
- “I'm onboarding onto this repo. Prepare an architecture overview I can share with the team.”
- “Show me the code flow from main() in this C++ project as a sequence diagram.”

### Repository deep read to LEARNINGS.md

[`repo-learnings`](../skills/development/repo/repo-learnings/SKILL.md) · install: `--skill repo-learnings`

- “Read this whole repo, every folder and file, and write a learnings .md so I understand how it works.”
- “I just joined this project. Go through the codebase deeply and create an onboarding document.”
- “Clone https://github.com/owner/project and document what you learn: architecture, how to build it, key files and gotchas.”
- “Study the src and docs folders line by line and give me a LEARNINGS.md.”

## GitLab: CI/CD pipelines

Install the whole category: `--plugin gitlab-ci-tools`

### GitLab CI debugging

[`gitlab-ci-debugging`](../skills/development/gitlab-ci/gitlab-ci-debugging/SKILL.md) · install: `--skill gitlab-ci-debugging`

- “My GitLab job says it's stuck because the project doesn't have any runners online. Why?”
- “Here's the job log. Why did it fail with exit code 137?”
- “My pipeline shows 'Pipeline will not run for the selected trigger'. What's wrong with my rules?”

### GitLab CI optimization

[`gitlab-ci-optimization`](../skills/development/gitlab-ci/gitlab-ci-optimization/SKILL.md) · install: `--skill gitlab-ci-optimization`

- “Our GitLab pipeline takes 40 minutes. How can we speed it up?”
- “The cache doesn't seem to help in our pipeline. Can you tune it?”
- “We're burning CI minutes on duplicate pipelines. How do I cut them?”

### GitLab CI pipeline authoring

[`gitlab-ci-pipeline-authoring`](../skills/development/gitlab-ci/gitlab-ci-pipeline-authoring/SKILL.md) · install: `--skill gitlab-ci-pipeline-authoring`

- “Create a .gitlab-ci.yml that builds, tests and deploys my Node app.”
- “Add a job that only runs on merge requests when files in src/ change.”
- “Split our huge .gitlab-ci.yml into includes and reusable templates.”

## Writing: blog, CV & docs

Install the whole category: `--plugin writing-tools`

### Professional writing: blog, CV, docs

[`professional-writing`](../skills/generic/writing/professional-writing/SKILL.md) · install: `--skill professional-writing`

- “Help me write a blog post comparing test tools for Android: Espresso, UI Automator and Appium.”
- “Here's my CV and a job post. Tailor my CV to this role without making anything up.”
- “Review my CV and tell me the top 3 things to fix.”
- “Draft a README and a how-to guide for my project.”

## Images: pixels & description

Install the whole category: `--plugin image-tools`

### Image inspector: pixels and description

[`image-inspector`](../skills/testing/tools/image-inspector/SKILL.md) · install: `--skill image-inspector`

- “Describe this screenshot.png for me: size, main colours and what's on it.”
- “What is the exact hex colour of the pixel at 120,48 in banner.jpg?”
- “Give me the dominant colour palette of logo.png and tell me if it has a transparent background.”
- “Export every pixel of icon.png to a CSV and read the text in scan.jpg.”
- “Where is play_icon.png on this screenshot? Give me the tap coordinates.”
- “Compare after.png with before.png and show me what changed, ignoring the clock.”

## Video: frames, pixels & description

Install the whole category: `--plugin video-tools`

### Video inspector: frames, pixels and description

[`video-inspector`](../skills/testing/tools/video-inspector/SKILL.md) · install: `--skill video-inspector`

- “Analyse recording.mp4 and describe what happens in it, with a timeline.”
- “Split demo.mp4 into frames, one every 2 seconds, and save them as PNG.”
- “Did the screen go black or freeze anywhere in headunit_test.mp4?”
- “Track the colour of the LED at pixel 50,900 in boot.mp4 over time.”
- “Extract the frame at 0:12.5 from clip.mp4 and give me its pixels as CSV.”

## Testing: unit tests & reports

Install the whole category: `--plugin testing-tools`

### Kotlin unit tests: class/method-wise testing, verification and HTML report

[`kotlin-unit-test`](../skills/testing/libs/kotlin-unit-test/SKILL.md) · install: `--skill kotlin-unit-test`

- “Write unit tests for every method of OrderService.kt and run them.”
- “Run the Kotlin tests for class PriceCalculator and give me an HTML report.”
- “Which methods in this Kotlin project have no tests, and are the existing tests actually asserting anything?”
- “Unit test our Appium LoginPage page object without a device.”
- “Check whether the tests for CartRepository would catch a bug (mutation check).”

### Python unit tests: write, run, diagnose and suggest fixes

[`python-unit-test`](../skills/testing/libs/python-unit-test/SKILL.md) · install: `--skill python-unit-test`

- “Write unit tests for every function in utils.py and run them.”
- “Unit test parser.py and suggest a fix for whatever fails.”
- “Why does test_billing.py fail? Show me the bug and the fix.”
- “Which functions in this .py file have no tests, and are the existing tests asserting anything?”

## Shell: PowerShell on Windows

Install the whole category: `--plugin shell-tools`

### PowerShell Commands for Agents

[`powershell-commands`](../skills/external-tools/powershell/powershell-commands/SKILL.md) · install: `--skill powershell-commands`

- “This `git add . && git commit` fails in PowerShell with a token '&&' error. How do I run it?”
- “Translate this bash one-liner to PowerShell: grep -rn TODO src | wc -l”
- “Write a PowerShell command to find the 10 biggest files under C:\src and show their sizes in MB.”
- “My PowerShell script writes UTF-16 files and the other tool can't read them. Fix the encoding.”

## Learning: Python tutor & interview notes

Install the whole category: `--plugin learning-tools`

### Python tutor: explain a file and make interview notes

[`python-tutor`](../skills/generic/learning/python-tutor/SKILL.md) · install: `--skill python-tutor`

- “Explain this Python file to me like I'm a beginner, then go deeper, and make me an HTML study page.”
- “I have a Python interview next week. Use utils.py to prepare notes and questions for me.”
- “Walk me through app.py line by line and tell me which concepts I should revise.”
- “Make interview-prep notes in HTML for every .py file in this folder.”

## YouTube: lecture overviews (study & tech only)

Install the whole category: `--plugin youtube-tools`

### YouTube lecture overview: link to text, slides, HLD and HTML (study and tech only)

[`yt-lecture-overview`](../skills/generic/youtube/yt-lecture-overview/SKILL.md) · install: `--skill yt-lecture-overview`

- “Give me an overview of this lecture as an HTML page: https://www.youtube.com/watch?v=aircAruvnKk”
- “Make study notes and a transcript from this YouTube tutorial link, with a timeline and review questions.”
- “Extract the audio from this lecture, turn the speech into text and make me an overview with the audio analysis.”
- “Only process 10:00 to 25:00 of this 2-hour course video and summarise what that part covers.”
- “Check whether my machine is ready to turn YouTube lecture audio into text, and tell me what to install.”

## AI efficiency: save tokens & cost

Install the whole category: `--plugin ai-efficiency-tools`

### AI token saver: audit a project and spend fewer tokens

[`ai-token-saver`](../skills/generic/ai-efficiency/ai-token-saver/SKILL.md) · install: `--skill ai-token-saver`

- “I keep hitting my AI usage limit. Audit this repo and tell me what to exclude.”
- “How do I reduce token usage and cost when coding with an AI IDE?”
- “My chat context is full and answers got worse. How do I restart without losing progress?”

### Context engineering: one central context for every agent

[`context-engineering`](../skills/generic/ai-efficiency/context-engineering/SKILL.md) · install: `--skill context-engineering`

- “My repo has CLAUDE.md, GEMINI.md and Copilot instructions that disagree. Centralize them into one source of truth.”
- “Set up a context engineering approach for this project so every AI agent loads the same short brief.”
- “Check how much context my instruction files send on every request and split what is too large.”

### Skill token meter: how many tokens each skill saves

[`skill-token-meter`](../skills/generic/ai-efficiency/skill-token-meter/SKILL.md) · install: `--skill skill-token-meter`

- “How many tokens did the yt-lecture-overview skill save on that last task?”
- “Track how many tokens every skill saves me in this session and show a report at the end.”
- “Which of my installed skills cost the most tokens every session?”
- “Compare these two session logs, one with the skill and one without, and record the savings.”

### Token optimizer: read less, track usage, see it on a dashboard

[`token-optimizer`](../skills/generic/ai-efficiency/token-optimizer/SKILL.md) · install: `--skill token-optimizer`

- “This build log is 3 MB. Shrink it to the errors before you read it.”
- “Show me a dashboard of how many tokens I used each day this month and which skills I used.”
- “Give me an outline of this 2,000-line file and then only the function that handles login.”
- “Import my agent session logs and tell me where my tokens went this week.”

## Context management: handoffs, memory & context windows

Install the whole category: `--plugin context-management-tools`

### Context handoff: checkpoint, compact, resume and delegate

[`context-handoff`](../skills/generic/context-management/context-handoff/SKILL.md) · install: `--skill context-handoff`

- “This session is getting long and you keep retrying the same fix. Write a handoff note so we can restart cleanly.”
- “I'm stopping for today. Save where we are so tomorrow's session can pick up exactly here.”
- “Resume the task from .handoff/2026-11-18-export.md and check the state still matches before continuing.”
- “Write a short brief for a sub-agent to find why GET /reports is slow, read-only, with a 10-line answer.”

### Context memory: durable, small and correct agent memory

[`context-memory`](../skills/generic/context-management/context-memory/SKILL.md) · install: `--skill context-memory`

- “Remember that I never want summaries at the end of your replies.”
- “Set up a memory folder for this project so you stop forgetting our conventions between sessions.”
- “Audit my agent memory folder: find duplicates, stale facts and anything that should not be stored.”

### Context window budget: fit LLM conversations into the window

[`context-window-budget`](../skills/generic/context-management/context-window-budget/SKILL.md) · install: `--skill context-window-budget`

- “Our support chatbot fails with 'context length exceeded' after long conversations. Add a history strategy.”
- “Here is a transcript of our agent loop as JSON. Where are the tokens going and how do we cut them?”
- “Plan the context budget for a 200k window with a 3k system prompt, 6k of tools and 20k of retrieved docs.”
- “Trim this conversation to 100k tokens without breaking tool call and tool result pairs.”

## AI agents: prompts, MCP, tools, evals & RAG

Install the whole category: `--plugin ai-agent-tools`

### Agent tool design: names, schemas and errors models use well

[`agent-tool-design`](../skills/development/ai-agents/agent-tool-design/SKILL.md) · install: `--skill agent-tool-design`

- “Review these function calling definitions; the model keeps choosing the wrong tool.”
- “Design the tools for a support agent that can look up orders and issue refunds.”
- “Lint tools.json and improve the descriptions and parameter schemas.”

### LLM app security: prompt injection and hallucinated packages

[`llm-app-security`](../skills/development/ai-agents/llm-app-security/SKILL.md) · install: `--skill llm-app-security`

- “Check our chatbot code for prompt injection risks before we launch.”
- “The AI wrote this script; are all these imported packages real before I pip install them?”

### LLM classification prompts: build, run, score

[`llm-classification-prompts`](../skills/development/ai-agents/llm-classification-prompts/SKILL.md) · install: `--skill llm-classification-prompts`

- “Use an LLM to label 500 support tickets as billing, bug or other, and measure how accurate it is.”
- “My sentiment prompt gives different answers each run; find the best few-shot setup and score it.”

### LLM evals: test sets, scoring and regression checks

[`llm-evals`](../skills/development/ai-agents/llm-evals/SKILL.md) · install: `--skill llm-evals`

- “Set up an eval set for our summarization prompt and score the current outputs.”
- “Compare the new prompt version against last week's baseline and list regressions.”
- “Add an LLM eval to CI that fails the build if the pass rate drops below 90%.”

### MCP server builder: create, probe and debug MCP servers

[`mcp-server-builder`](../skills/development/ai-agents/mcp-server-builder/SKILL.md) · install: `--skill mcp-server-builder`

- “Build an MCP server in Python that exposes our internal notes search as a tool.”
- “My MCP server starts but the agent shows no tools. Probe it and tell me what is wrong.”
- “Wrap this REST API as an MCP server in TypeScript and test it before I add it to my agent.”

### Prompt engineering: techniques and prompt lint

[`prompt-engineering`](../skills/development/ai-agents/prompt-engineering/SKILL.md) · install: `--skill prompt-engineering`

- “Review my system prompt and tell me why the model keeps ignoring the output format.”
- “Should I use few-shot or chain-of-thought for this extraction prompt? Improve it.”

### RAG pipeline: chunk, retrieve, ground and evaluate

[`rag-pipeline`](../skills/development/ai-agents/rag-pipeline/SKILL.md) · install: `--skill rag-pipeline`

- “Build a RAG pipeline so users can chat with our Markdown docs.”
- “Our RAG bot answers without using the docs. Find out if retrieval is the problem.”
- “Chunk the docs folder and measure recall@5 for these labelled questions.”

## Software design: deep modules, errors, comments & guardrails

Install the whole category: `--plugin software-design-tools`

### Deep modules: interfaces, information hiding, layers

[`deep-modules`](../skills/development/software-design/deep-modules/SKILL.md) · install: `--skill deep-modules`

- “Design the interface for a payment client class; keep it simple for callers.”
- “This service has a dozen tiny wrapper classes that just forward calls. Refactor it.”
- “Should I split this 200-line function into smaller ones?”
- “Our reader, transformer and writer classes all know the file format. How should this be structured?”

### Design it twice: plan, comment first, stay strategic

[`design-it-twice`](../skills/development/software-design/design-it-twice/SKILL.md) · install: `--skill design-it-twice`

- “Before you write the caching layer, compare a couple of designs and pick one.”
- “Plan the API for our notification service first, then implement it.”
- “I'm about to add another flag to work around this bug. Is there a better design?”
- “This endpoint is slow; how should I approach optimising it without making the code worse?”

### Error handling design: define errors out of existence

[`error-handling-design`](../skills/development/software-design/error-handling-design/SKILL.md) · install: `--skill error-handling-design`

- “There are try/except blocks everywhere in this module. Simplify the error handling.”
- “Should delete() throw if the record does not exist?”
- “Review the error handling in this Go package; some errors are being ignored.”

### Obvious code: comments, names and consistency

[`obvious-code`](../skills/development/software-design/obvious-code/SKILL.md) · install: `--skill obvious-code`

- “Write good docstrings for the public functions in this module.”
- “These comments just repeat the code. Rewrite them to be useful.”
- “Suggest better names for the variables and functions in this file.”

### Software design guardrails: rules, checker, hook and CI

[`software-design-guardrails`](../skills/development/software-design/software-design-guardrails/SKILL.md) · install: `--skill software-design-guardrails`

- “Make sure every AI agent working in this repo follows good software design rules when it writes code.”
- “Review my changes for design red flags before I commit: pass-through methods, swallowed errors, duplicated code.”
- “Add a pre-commit hook and a GitHub Actions check that block new design red flags, with a baseline for old code.”
- “Write this feature, and keep the code simple and maintainable.”

## Code quality: linting for any language

Install the whole category: `--plugin code-quality-tools`

### Code documentation: comments, docstrings and repo docs

[`code-documentation`](../skills/development/code-quality/code-documentation/SKILL.md) · install: `--skill code-documentation`

- “Add proper doc comments to every function and class in this file without changing the code.”
- “Which public functions in this repo have no documentation? Fix the most important ones first.”
- “Document this repository so a new developer can understand and extend it.”

### Code readability review: review, fix and explain changed code

[`code-readability-review`](../skills/development/code-quality/code-readability-review/SKILL.md) · install: `--skill code-readability-review`

- “Review my uncommitted changes for readability and fix the missing docs before I open the PR.”
- “The agent wrote this whole feature branch; make it human readable and tell me who calls each changed function.”

### Coding standards: Python, Kotlin, Java, TypeScript

[`coding-standards`](../skills/development/code-quality/coding-standards/SKILL.md) · install: `--skill coding-standards`

- “Review this Kotlin class against professional coding guidelines.”
- “Write this Python module following PEP 8 and proper docstrings.”
- “What naming convention and style guide should our Java and TypeScript code follow?”
- “Set up a formatter and linter with standard coding conventions for this TypeScript project.”

### Dependency upgrades

[`dependency-upgrade`](../skills/development/code-quality/dependency-upgrade/SKILL.md) · install: `--skill dependency-upgrade`

- “Upgrade this project from React 18 to 19 safely.”
- “Work through our open Dependabot pull requests.”

### Lint checker: find and run linters for any language

[`lint-checker`](../skills/development/code-quality/lint-checker/SKILL.md) · install: `--skill lint-checker`

- “Lint this project and tell me what's wrong.”
- “Run the linters on the files I changed before I commit.”
- “CI's lint job is failing; find and fix the lint errors.”
- “Check my Java and Kotlin code for lint issues with Checkstyle, detekt and ktlint.”
- “Set up linting for this Go and TypeScript repo.”

## Playwright: E2E tests, debugging, CI & browser agent

Install the whole category: `--plugin playwright-tools`

### Playwright debugging: failing and flaky tests

[`playwright-debugging`](../skills/testing/playwright/playwright-debugging/SKILL.md) · install: `--skill playwright-debugging`

- “Our Playwright tests pass locally but fail in CI. Here is results.json, find out why.”
- “Which Playwright tests are flaky in this report and what is causing them?”
- “This test times out on the Pay button; read the trace and fix it.”

### Playwright in CI: pipelines, sharding and reports

[`playwright-ci`](../skills/testing/playwright/playwright-ci/SKILL.md) · install: `--skill playwright-ci`

- “Add Playwright to GitHub Actions with 4 shards and one merged HTML report.”
- “Generate a GitLab CI job for our Playwright suite using the right Docker image.”
- “Our Playwright run takes 40 minutes in Jenkins; split it into parallel shards.”

### Playwright MCP: let the agent use a browser, then keep it as a test

[`playwright-mcp-browser`](../skills/testing/playwright/playwright-mcp-browser/SKILL.md) · install: `--skill playwright-mcp-browser`

- “Open our staging site, sign in as the test user and check that checkout works.”
- “Reproduce this bug report in the browser and tell me what errors show in the console.”
- “Click through the new settings page and turn what you did into a Playwright test.”

### Playwright test authoring: resilient E2E tests that fit your team

[`playwright-test-authoring`](../skills/testing/playwright/playwright-test-authoring/SKILL.md) · install: `--skill playwright-test-authoring`

- “Write Playwright tests for our login and checkout flow using our data-qa attributes.”
- “Audit our Playwright suite for flaky patterns and fix the worst ones.”
- “Set up Playwright in this repo with login reuse, staging and production base URLs, and an @smoke tag.”

### Playwright upgrade: breaking changes, affected code, steps

[`playwright-upgrade`](../skills/testing/playwright/playwright-upgrade/SKILL.md) · install: `--skill playwright-upgrade`

- “Upgrade our Playwright from 1.48 to the latest version and tell me what will break.”
- “We bumped Playwright and CI now fails with Node and Docker errors; fix the upgrade.”
- “Which removed Playwright APIs does this repo still use?”

## Robot Framework: suites, libraries, results & CI

Install the whole category: `--plugin robotframework-tools`

### Robot Framework authoring: modern 7.x syntax and an audit

[`robotframework-test-authoring`](../skills/testing/robot-framework/robotframework-test-authoring/SKILL.md) · install: `--skill robotframework-test-authoring`

- “Write Robot Framework tests for our login and checkout using the Browser library.”
- “Modernise these old .robot files to Robot Framework 7 syntax (VAR, IF, RETURN).”
- “Move the passwords in our robot variables to secret variables from the environment.”

### Robot Framework in CI: run, rerun, parallelise, report

[`robotframework-ci`](../skills/testing/robot-framework/robotframework-ci/SKILL.md) · install: `--skill robotframework-ci`

- “Add Robot Framework tests to GitHub Actions with a rerun of failed tests.”
- “Run our Robot suite in parallel with pabot in GitLab CI and publish JUnit results.”
- “Create a Jenkinsfile for our Robot Framework tests with the Browser library.”

### Robot Framework libraries: Python keywords done right

[`robotframework-libraries`](../skills/testing/robot-framework/robotframework-libraries/SKILL.md) · install: `--skill robotframework-libraries`

- “Write a Python keyword library for our Orders API to use in Robot Framework.”
- “Review our custom Robot Framework library: types, docs and logging.”
- “Generate Markdown documentation for this Robot library with Libdoc.”

### Robot Framework results: failures, flaky tests and slow keywords

[`robotframework-results`](../skills/testing/robot-framework/robotframework-results/SKILL.md) · install: `--skill robotframework-results`

- “Our Robot Framework run failed in CI; here is output.xml, tell me why.”
- “Which Robot tests are flaky? Compare output.xml with the rerun output.”
- “Why did our Robot suite get so slow? Find the slowest keywords.”

## UI Automator: Android UI tests in Kotlin & Java

Install the whole category: `--plugin uiautomator-tools`

### UI Automator migration and audit (Kotlin and Java)

[`uiautomator-migration`](../skills/testing/uiautomator/uiautomator-migration/SKILL.md) · install: `--skill uiautomator-migration`

- “Migrate our UI Automator tests from UiSelector and UiScrollable to the current API.”
- “Audit the androidTest folder for flaky UI Automator code and deprecated calls.”
- “We bumped uiautomator to 2.4.1 and onView { } no longer compiles. Fix our Kotlin tests.”
- “Convert this Java test that uses UiObject and Thread.sleep to By, Until and UiObject2.”

### UI Automator test authoring (Kotlin and Java)

[`uiautomator-test-authoring`](../skills/testing/uiautomator/uiautomator-test-authoring/SKILL.md) · install: `--skill uiautomator-test-authoring`

- “Set up UI Automator in our Android app and write a Kotlin test that signs in and checks the home screen.”
- “Write a Java UI Automator test that opens Settings, turns on Do Not Disturb and checks it is on.”
- “Generate a page object for this screen from locators/login.locators.json, in Kotlin with the new uiAutomator DSL.”
- “Our test needs to accept the location permission dialog and then tap a notification. How do I do that with UI Automator?”
- “Create a Macrobenchmark and a Baseline Profile generator for app startup using UI Automator.”

### UI Automator: run tests and debug failures

[`uiautomator-run-debug`](../skills/testing/uiautomator/uiautomator-run-debug/SKILL.md) · install: `--skill uiautomator-run-debug`

- “Run only LoginTest#signIn from our UI Automator suite on the emulator and tell me why it fails.”
- “Here's the am instrument output from CI. Which tests failed and why?”
- “Our UI Automator tests fail with UiAutomationService already registered. What's wrong?”
- “Shard the instrumented tests across 4 devices and summarise the JUnit results.”

## JUnit 6: Java & Kotlin tests, migration & reports

Install the whole category: `--plugin junit-tools`

### JUnit 6 test authoring (Java and Kotlin)

[`junit-test-authoring`](../skills/testing/junit/junit-test-authoring/SKILL.md) · install: `--skill junit-test-authoring`

- “Set up JUnit 6 in our Gradle project and write tests for the OrderService class.”
- “Write JUnit tests for PriceCalculator.java, including a parameterized test for the price rules.”
- “Generate a JUnit test class for Basket.kt with nested groups per function.”
- “How do I test that this method throws IllegalArgumentException with the right message in JUnit 5?”
- “Make this JUnit test run for both postgres and mysql without copying the class.”

### JUnit migration and audit (JUnit 4/5 to 6, Java and Kotlin)

[`junit-migration`](../skills/testing/junit/junit-migration/SKILL.md) · install: `--skill junit-migration`

- “Migrate our JUnit 4 tests to JUnit 5/6: rules, @Test(expected) and Parameterized runners.”
- “We upgraded to JUnit 6 and the build fails with MethodOrderer.Alphanumeric not found. What else breaks?”
- “Audit our test suite for tests that never run or have no assertions.”
- “Half our tests stopped running after adding junit-jupiter. Why?”

### JUnit: run tests and explain the results

[`junit-run-reports`](../skills/testing/junit/junit-run-reports/SKILL.md) · install: `--skill junit-run-reports`

- “Run only OrderServiceTest#placesOrder with Maven and tell me why it fails.”
- “Summarise the JUnit XML results in target/surefire-reports and list the flaky tests.”
- “Run the tests tagged fast with Gradle and show the slowest ones.”
- “Turn our JUnit results into a Markdown summary for the GitHub Actions job.”

## API testing: REST APIs of web applications

Install the whole category: `--plugin api-testing-tools`

### REST API testing for web applications

[`rest-api-testing`](../skills/testing/api/rest-api-testing/SKILL.md) · install: `--skill rest-api-testing`

- “Write API tests for our orders REST endpoints: create, read, update, delete, plus validation and auth errors.”
- “Generate an API test suite from our openapi.json and run it against staging with a JUnit report for CI.”
- “Our REST API tests are flaky in CI. Review them and make them reliable.”
- “Check that user A cannot read user B's invoices through the API.”
- “We are a bank: what should we test in our payments API, and can you automate it with REST Assured?”

## Security: secrets, dependencies & LLM apps

Install the whole category: `--plugin security-tools`

### Secrets and dependency audit

[`secrets-dependency-audit`](../skills/development/security/secrets-dependency-audit/SKILL.md) · install: `--skill secrets-dependency-audit`

- “Scan this repo for leaked API keys or passwords before I make it public.”
- “Check if our dependencies are pinned properly and add a pre-commit hook that blocks secrets.”

## Cypress

Install the whole category: `--plugin cypress-tools`

### Cypress run and debug

[`cypress-run-debug`](../skills/testing/cypress/cypress-run-debug/SKILL.md) · install: `--skill cypress-run-debug`

- “Our Cypress run failed in CI; here are the JUnit reports. What broke?”
- “Set up Cypress in GitHub Actions with JUnit reports and screenshots.”

### Cypress test authoring

[`cypress-test-authoring`](../skills/testing/cypress/cypress-test-authoring/SKILL.md) · install: `--skill cypress-test-authoring`

- “Write a Cypress test for our login page without fixed waits.”
- “Audit our Cypress specs for flaky patterns and APIs removed in Cypress 16.”

## Pytest

Install the whole category: `--plugin pytest-tools`

### Pytest run and debug

[`pytest-run-debug`](../skills/testing/pytest/pytest-run-debug/SKILL.md) · install: `--skill pytest-run-debug`

- “pytest failed in CI; here is the junit XML. Group the failures and tell me where to start.”
- “Set up pytest in GitHub Actions with coverage and parallel runs.”

### Pytest test authoring

[`pytest-test-authoring`](../skills/testing/pytest/pytest-test-authoring/SKILL.md) · install: `--skill pytest-test-authoring`

- “Organise our pytest suite with fixtures and conftest and review it for weak tests.”
- “Audit our pytest tests: any that never run or always pass?”

## Build & deliver: GitHub Actions & Docker

Install the whole category: `--plugin delivery-tools`

### Docker images

[`docker-images`](../skills/development/delivery/docker-images/SKILL.md) · install: `--skill docker-images`

- “Write a Dockerfile for this service that builds fast and does not run as root.”
- “Our Docker image is 2 GB. Make it smaller.”

### GitHub Actions workflows

[`github-actions`](../skills/development/delivery/github-actions/SKILL.md) · install: `--skill github-actions`

- “Set up GitHub Actions to test every pull request in this repo.”
- “Audit our workflows for script injection and unpinned actions.”

## Databases: safe schema changes

Install the whole category: `--plugin database-tools`

### Database migrations

[`database-migrations`](../skills/development/database/database-migrations/SKILL.md) · install: `--skill database-migrations`

- “Rename the customer_name column without downtime.”
- “Check these SQL migrations for locks before we run them in production.”

## Web: accessibility

Install the whole category: `--plugin web-tools`

### Web accessibility

[`web-accessibility`](../skills/development/web/web-accessibility/SKILL.md) · install: `--skill web-accessibility`

- “Check our checkout page for accessibility problems and fix them.”
- “Make this dialog work with a keyboard and a screen reader.”

## Productivity: plan, decide, report

Install the whole category: `--plugin productivity-tools`

### Clear messages

[`clear-messages`](../skills/generic/productivity/clear-messages/SKILL.md) · install: `--skill clear-messages`

- “Write an email telling the client the release is a week late.”
- “Make this message shorter and friendlier.”

### CSV analysis

[`csv-analysis`](../skills/generic/productivity/csv-analysis/SKILL.md) · install: `--skill csv-analysis`

- “What does this sales CSV tell us, and can we trust the data?”
- “Total the amounts per region and tell me what stands out.”

### Decision records

[`decision-record`](../skills/generic/productivity/decision-record/SKILL.md) · install: `--skill decision-record`

- “Compare these two databases and record our decision as an ADR.”
- “Write down why we chose REST over GraphQL.”

### Incidents and postmortems

[`incident-postmortem`](../skills/generic/productivity/incident-postmortem/SKILL.md) · install: `--skill incident-postmortem`

- “Write a blameless postmortem for last night's outage.”
- “Production is down after this morning's release. What do we do first?”

### Meeting notes

[`meeting-notes`](../skills/generic/productivity/meeting-notes/SKILL.md) · install: `--skill meeting-notes`

- “Turn this meeting transcript into decisions and action items.”
- “Prepare an agenda for a 30-minute meeting to choose our payment provider.”

### Research briefs

[`research-brief`](../skills/generic/productivity/research-brief/SKILL.md) · install: `--skill research-brief`

- “Research the options for feature flags and give me a one-page brief with sources.”
- “Is it true that this library is no longer maintained? Check it.”

### Status updates

[`status-update`](../skills/generic/productivity/status-update/SKILL.md) · install: `--skill status-update`

- “Write my weekly status update from my git commits.”
- “Prepare my standup from what I did yesterday in these two repos.”

### Task automation

[`task-automation`](../skills/generic/productivity/task-automation/SKILL.md) · install: `--skill task-automation`

- “I rename and sort these report files by hand every Monday. Automate it.”
- “Write a script that sorts my downloads by month, with a preview first.”

### Work estimation

[`work-estimation`](../skills/generic/productivity/work-estimation/SKILL.md) · install: `--skill work-estimation`

- “How long will this feature take? Give me an honest range.”
- “The client wants this by 1 June. Is that realistic?”

### Work planning

[`work-planning`](../skills/generic/productivity/work-planning/SKILL.md) · install: `--skill work-planning`

- “I have 14 things to do this week. Help me plan it.”
- “What should I do first today? Here is my to-do list.”

## Android and Android Automotive apps

Install the whole category: `--plugin android-app-tools`

### Android app development

[`android-app-development`](../skills/development/android/android-app-development/SKILL.md) · install: `--skill android-app-development`

- “Build this Android screen in Kotlin and Compose with a ViewModel and repository.”
- “My Compose form loses its input on rotation. Find the cause and fix it.”
- “Audit this Android app for exported components, leaks and coroutine mistakes.”

### Android app testing

[`android-app-testing`](../skills/testing/android/android-app-testing/SKILL.md) · install: `--skill android-app-testing`

- “Write tests for this Compose screen and its ViewModel.”
- “Our Espresso tests are flaky and slow. What should move to local tests?”
- “Set up a Gradle managed device so our Android tests run in CI.”

### Android Automotive OS app development

[`aaos-app-development`](../skills/development/android/aaos-app-development/SKILL.md) · install: `--skill aaos-app-development`

- “Make our Android app work on Android Automotive OS cars.”
- “Read the vehicle speed with CarPropertyManager and handle a car that does not have it.”
- “Check our car app's manifest before we send it to Google Play.”

### Android Automotive OS app testing

[`aaos-app-testing`](../skills/testing/aaos-testing/aaos-app-testing/SKILL.md) · install: `--skill aaos-app-testing`

- “Test that our car app is blocked while driving on the AAOS emulator.”
- “Simulate driving on the AAOS emulator while a video plays.”
- “Write AAOS test cases for our infotainment app: users, day and night, sleep, rotary knob.”

### Android CLI: build, run and drive apps from the terminal

[`android-cli`](../skills/external-tools/android-cli/android-cli/SKILL.md) · install: `--skill android-cli`

- “Use the android command line tool to create an emulator, run my app on it and take a screenshot.”
- “Install the Android CLI and create a new Compose project with it.”
- “Open my app with android-cli, tap Sign in, and tell me what the layout shows.”

## Git: getting started

Install the whole category: `--plugin git-getting-started`

### Git: everyday basics

[`git-getting-started`](../skills/development/git/git-getting-started/SKILL.md) · install: `--skill git-getting-started`

- “How do I install Git on Ubuntu?”
- “I just installed Git. What should I configure first?”
- “How do I see the manual page for git commit?”
- “Show me all my Git config settings and where each one comes from.”
- “Turn this existing folder into a Git repository.”
- “How do I stage only some files and commit them?”
- “Show the last 5 commits with the diffs.”
- “I forgot to add a file to my last commit. How do I fix it?”

## Git: branching & merging

Install the whole category: `--plugin git-branching`

### Git: branches, merging and conflicts

[`git-branching`](../skills/development/git/git-branching/SKILL.md) · install: `--skill git-branching`

- “Explain how Git branches and HEAD actually work.”
- “Create a hotfix branch, fix the bug, and merge it back into main.”
- “List the branches already merged into main so I can delete them.”
- “Make my local branch track origin/develop.”
- “Rebase my feature branch onto the latest main without a merge commit.”
- “Abort this merge, it went wrong.”
- “Make Git remember how I resolved conflicts so it reapplies the fix next time.”

## Git: remotes & collaboration

Install the whole category: `--plugin git-collaboration`

### Git: remotes, hosting and pull requests

[`git-collaboration`](../skills/development/git/git-collaboration/SKILL.md) · install: `--skill git-collaboration`

- “List the remotes of this repository with their URLs.”
- “Should I use SSH or HTTPS to host my Git repository?”
- “Create a bare repository to put on my server.”
- “Generate an SSH key to use with Git.”
- “Set up a git user on my server that accepts SSH keys from my team.”
- “Serve my repositories read-only with git daemon.”
- “Set up Smart HTTP for Git with Apache.”
- “Set up GitWeb to browse my repositories in a web browser.”

## Git: power tools

Install the whole category: `--plugin git-power-tools`

### Git: power tools

[`git-power-tools`](../skills/development/git/git-power-tools/SKILL.md) · install: `--skill git-power-tools`

- “What does HEAD~3 versus HEAD^2 mean?”
- “Stage only some of the changes in a file.”
- “I have half-done changes and need to switch branches urgently.”
- “Sign my commits with GPG.”
- “Search the whole repository for 'TODO' with line numbers.”
- “Change the message of a commit three commits back.”
- “Explain the difference between git reset --soft, --mixed and --hard.”
- “Use git bisect to find which commit introduced a bug.”

## Git: customization & hooks

Install the whole category: `--plugin git-customization`

### Git: configuration and hooks

[`git-customization`](../skills/development/git/git-customization/SKILL.md) · install: `--skill git-customization`

- “Make Git colorize output and use a custom pager.”
- “Tell Git to treat *.pdf files as binary.”
- “Block commits whose message doesn't start with a ticket ID like ABC-123.”
- “Enforce a commit message format on the server with an update hook.”
- “Which environment variable sets the committer date in Git?”

## Git: internals

Install the whole category: `--plugin git-internals`

### Git: internals and recovery

[`git-internals`](../skills/development/git/git-internals/SKILL.md) · install: `--skill git-internals`

- “What's the difference between plumbing and porcelain commands in Git?”
- “Explain blobs, trees and commits in Git internals.”
- “How are branches stored inside .git?”
- “Why is my .git folder so big? Explain packfiles.”
- “Explain the refspec +refs/heads/*:refs/remotes/origin/*.”
- “How does git fetch talk to the server over HTTP?”
- “I deleted a branch by accident. How do I get it back?”

## Git: other systems & APIs

Install the whole category: `--plugin git-integrations`

### Git: other systems and libraries

[`git-integrations`](../skills/development/git/git-integrations/SKILL.md) · install: `--skill git-integrations`

- “Use Git with a Subversion repository via git svn.”
- “Migrate our SVN repository to Git, keeping history and authors.”
- “Set up posh-git so PowerShell shows Git status in my prompt.”
- “Use JGit to open a repository and read the latest commit in Java.”
- “Use libgit2 to read a commit in C.”

## Git: full reference

Install the whole category: `--plugin git-reference`

### Pro Git (full reference)

[`git-pro`](../skills/development/git/git-pro/SKILL.md) · install: `--skill git-pro`

- “Explain how Git stores data compared to other version control systems.”
- “Give me an overview of Git's distributed workflows.”
- “What does the Pro Git book say about customizing Git?”
