# skill-hub

[![Validate skills](https://github.com/NILANJAN-01/skill-hub/actions/workflows/validate.yml/badge.svg)](https://github.com/NILANJAN-01/skill-hub/actions/workflows/validate.yml)

**One command. The right few skills for your project,** in the AI coding agent you use: Claude Code, Google Antigravity, Devin, GitHub Copilot, Cursor, Windsurf, OpenAI Codex, Gemini CLI, OpenCode, and any tool that reads the shared `.agents/skills` folder.

```bash
python install.py --init     # reads your project's stack, suggests a few skills, records them in skill-hub.json
```

- **A few that fit, not a pile.** `--init` picks up to 8 skills for your stack. Commit `skill-hub.json`, and everyone on the team gets the same ones, in whichever agent they use.
- **From idea to release.** The [core set](#spec-driven-development-for-any-domain) covers clarify, specify, split, build, diagnose, review and ship, with checklists for automotive, Android Automotive and AOSP, banking, web, desktop and QA teams.
- **The right skill, or none.** Requests are routed by what you ask and what your project uses. The [test set](evals/routing.json) includes requests where no skill should fire, and CI fails if accuracy drops.
- **Measured, including when it does not help.** [`hub.py eval`](evals/README.md) gives an agent the same task with and without a skill. The [skill list](skills/README.md) shows the result, good or bad, or no mark when a skill was never measured. So far five were measured, on small tasks, and [none showed a gain](evals/README.md#first-results-2026-12-30).

**New here? Follow the [step-by-step guide](GUIDE.md)**: install a skill into your agent in about 5 minutes.

Browse every skill in **[skills/README.md](skills/README.md)**. **[examples/PROMPTS.md](examples/PROMPTS.md)** shows what to say to your agent for each one.

A skill is a folder with a `SKILL.md` file in the open [Agent Skills](https://agentskills.io/specification) format. The YAML frontmatter (`name`, `description`) tells the agent *when* to use the skill. The Markdown body tells it *how*. Agents read only the descriptions up front and load the full skill when a task matches. Because the format is shared, each skill here is written **once** and installed into whichever agent you use.

## Start here

> **📘 [User guide](user-guide.html): everything in one place.** Quick start, how to use skills, the full skill catalog with scripts and example prompts, the installer reference, supported agents, MCP servers, contributing and what's new. It is generated from this repository by `tools/build_catalog.py`, so it always matches it. Open `user-guide.html` in a browser from a clone (or download it); it is a single file.

Not sure what you need? Pick by task, install it, then just ask your agent:

| I want to... | Install | Try saying |
|---|---|---|
| Start with AI-driven or spec-driven development | `core-skills` | "Grill me about this feature, then write a spec" |
| Find the real cause of a bug | `spec-driven-tools` | "Totals are wrong after a refund. Find out why." |
| Work on the Android platform or a car's head unit | `aosp-tools` | "Fix this avc: denied for my vendor service" |
| Understand or document a codebase | `repo-tools` | "Read this repo and write a LEARNINGS.md" |
| Write or debug GitLab CI pipelines | `gitlab-ci-tools` | "My pipeline is stuck. Why?" |
| Analyse Android logs or screens | `android-automation` | "Here's logcat.txt. Why did the app crash?" |
| Inspect images or videos | `image-tools`, `video-tools` | "What colours does this screenshot use?" |
| Unit-test Kotlin or Python code | `testing-tools` | "Write tests for this class and check they're real" |
| Learn or fix Git problems | `git-skills` (8 skills) | "Undo my last commit but keep the changes" |
| Find or create skills | `hub-tools` | "Is there a skill for X?" |
| Write, debug or run Playwright tests in CI | `playwright-tools` | "Our Playwright tests are flaky in CI, here is results.json" |
| Write, modernise or run Robot Framework suites | `robotframework-tools` | "Modernise these .robot files to Robot Framework 7" |
| Build MCP servers, agent tools, evals or RAG | `ai-agent-tools` | "Build an MCP server that exposes our notes search" |

Install one with `python tools/install.py --plugin <name>` (see [Install](#install)).

## Spec-driven development, for any domain

The code an agent writes is only as good as what it was asked for. These skills keep one thread from the idea to the release: every requirement has a number, every task names its requirement, and every requirement has a test.

| Step | Skill | What you have afterwards |
|---|---|---|
| Set up the project once | `ai-project-setup` | An `AGENTS.md` with commands that were really run |
| Clarify | `clarify-requirements` | The decisions that change what gets built |
| Specify | `spec-writing` | Numbered, testable requirements; `spec.py` finds vague ones and ones with no test |
| Plan tests | `test-strategy` | A test plan by risk, with boundaries |
| Split | `spec-to-tasks` | Small ordered tasks, each with its check |
| Build | `spec-implement` | One tested slice at a time |
| Fix | `bug-diagnosis` | A cause that is proven, not guessed |
| Review | `change-review` | Problems in the change, and what the spec asked for but is missing |
| Ship | `ship-change` | PR description, evidence and a way back |

`domain-profiles` adds what a domain expects: automotive (functional safety, cybersecurity), Android Automotive and AOSP, banking and payments, web, desktop, and QA teams moving to AI. For another domain it shows how to write your own. The checklists are a starting point for your experts, not a compliance statement.

Say "take this idea to release" and `skill-orchestrator` runs the steps in order.

## What's in the hub

<!-- counts:start -->**113 skills in 43 plugins.**<!-- counts:end -->

<!-- categories:start -->
<!-- Generated by tools/build_catalog.py -->
| Category (plugin) | Skills | What it covers |
|---|---:|---|
| [`spec-driven-tools`](skills/README.md#spec-driven-development-from-idea-to-release-spec-driven-tools) | 10 | Spec-driven development with AI agents, for any domain: set up a project, clarify, write a traceable spec, split it into tasks, build test-first, diagnose bugs, review against the spec and ship; with checklists for automotive, Android Automotive and AOSP, banking, web, desktop and QA teams |
| [`hub-tools`](skills/README.md#hub-tools-hub-tools) | 7 | Skills for working with the hub itself: find and install skills, contribute new skills, generate skills from technical PDFs (skillforge) and from web pages (url-to-skill); chain several skills with skill-orchestrator; route any request to the right skills with skill-router; run independent parts in parallel with skill-dispatcher |
| [`android-automation`](skills/README.md#android-ui-tests--logcat-android-automation) | 3 | Android test automation and debugging: generate keyword/resource-id locator JSON from the screen of a device or a UIAutomator XML dump (including automotive OEM head units), and analyse logcat for crashes, ANRs and service failures |
| [`adb-tools`](skills/README.md#adb-connect-control--debug-android-devices-adb-tools) | 4 | ADB (Android Debug Bridge) skill set from the official docs: adb-tool is the central skill with all 139 commands, risk levels and one Python script; adb-connect sets up adb and fixes USB and wireless connections; adb-device-control installs apps, moves files, takes screenshots and records the screen; adb-debug reads logcat, dumpsys and bug reports |
| [`aosp-tools`](skills/README.md#aosp--android-automotive-platform-aosp-tools) | 3 | Android platform (AOSP) and Android Automotive OS development: sync, build, modules, AIDL and Vehicle HALs, SELinux, VINTF and platform tests |
| [`gradle-tools`](skills/README.md#gradle-android-setup-diagnosis--tests-gradle-tools) | 1 | Gradle for Android: set up the wrapper, JDK, SDK and version catalog, check JDK/Gradle/AGP/Kotlin compatibility, diagnose build failures from a log, add libraries, and run unit and instrumented tests, with a Python doctor script based on the official Gradle and Android docs |
| [`repo-tools`](skills/README.md#repositories-read--document-repo-tools) | 2 | Repositories in any language (Python, C, C++, Java, Kotlin, Go, JS/TS, Rust, C#): ARCHITECTURE.md with a Mermaid high-level design, code-flow sequence diagrams and a scored health audit (repo-architecture); a full file-by-file read into LEARNINGS.md with the same diagrams, checked so nothing is missed (repo-learnings) |
| [`gitlab-ci-tools`](skills/README.md#gitlab-cicd-pipelines-gitlab-ci-tools) | 3 | GitLab CI/CD: write .gitlab-ci.yml pipelines, debug failing or stuck pipelines, and make pipelines faster and cheaper |
| [`writing-tools`](skills/README.md#writing-blog-cv--docs-writing-tools) | 1 | Writing: prepare blog posts, CVs (tailor to a job post, review), cover letters and technical docs, with templates and a checker script |
| [`image-tools`](skills/README.md#images-pixels--description-image-tools) | 1 | Images: read any PNG/JPG/WebP/GIF/BMP with a Python script and report pixels (exact colours, regions, palette, pixel map, CSV) plus a plain-text description, EXIF and optional OCR; with OpenCV, find icons in screenshots and compare screenshots |
| [`video-tools`](skills/README.md#video-frames-pixels--description-video-tools) | 1 | Video: analyse MP4/MOV/MKV/WebM with a Python script - metadata, frames extracted as images, per-frame colours, brightness and motion, scenes, black and frozen sections, pixel colour over time, pixel CSV, and a text description and timeline |
| [`testing-tools`](skills/README.md#testing-unit-tests--reports-testing-tools) | 2 | Testing: write, run and verify Kotlin unit tests class by class and method by method with Python scripts - Gradle/Maven/kotlinc runs, test-to-method mapping, quality checks (assertion-free, empty, disabled, JUnit 4 not run), coverage, mutation check, and an HTML report; Python: unit-test any .py file, run it, diagnose failures and suggest fixes |
| [`shell-tools`](skills/README.md#shell-powershell-on-windows-shell-tools) | 1 | Shell: run files, text, process, network, Git and build tasks correctly in PowerShell on Windows, with a bash-to-PowerShell map and troubleshooting |
| [`learning-tools`](skills/README.md#learning-python-tutor--interview-notes-learning-tools) | 1 | Learning: explain any Python file from beginner to advanced and generate study-notes HTML for interview preparation (concepts, gotchas, Q&A, fundamentals checklist) |
| [`youtube-tools`](skills/README.md#youtube-lecture-overviews-study--tech-only-youtube-tools) | 1 | YouTube: extract a study or tech video's audio, analyse it (speech, pauses, pace) and turn the speech into text, then make text notes and a easy-to-read HTML overview (summary, outline timeline, section notes, key terms, self-check quiz); captions only as fallback; a title guardrail refuses non-study videos; includes an MCP server |
| [`ai-efficiency-tools`](skills/README.md#ai-efficiency-save-tokens--cost-ai-efficiency-tools) | 4 | AI efficiency: audit a project for token waste, shrink logs, files and JSON before an agent reads them, track token usage per day and per skill on an HTML dashboard, measure how many tokens each skill saves (central ledger and report), and centralize context across any AI IDE, agent or model |
| [`context-management-tools`](skills/README.md#context-management-handoffs-memory--context-windows-context-management-tools) | 3 | Context management for AI agents and LLM apps: context-handoff decides when to compact or restart a long session, drafts a handoff note from git state and checks notes and sub-agent briefs for gaps, lost-history phrases and secrets; context-memory sets up durable one-fact-per-file agent memory with an index and lints it for duplicates, stale facts and secrets; context-window-budget splits a model's window into budgets, shows where a transcript's tokens go and trims it to fit without breaking tool-call pairs; context-engineering keeps one shared project context file for every agent |
| [`ai-agent-tools`](skills/README.md#ai-agents-prompts-mcp-tools-evals--rag-ai-agent-tools) | 7 | AI agents: build and probe MCP servers, design tool/function definitions models use well, write and lint prompts, tune and score classification prompts, secure LLM apps, run LLM evals with regression checks, and build and evaluate RAG pipelines, each with a stdlib Python script |
| [`software-design-tools`](skills/README.md#software-design-deep-modules-errors-comments--guardrails-software-design-tools) | 5 | Software design rules AI agents follow on every code change, from the ideas in A Philosophy of Software Design: software-design-guardrails installs always-on design rules into a project's agent instruction files with a pre-commit hook and CI, and runs a red-flag checker (pass-through methods and variables, shallow functions, swallowed errors, duplicated code, vague names, comments that repeat code) on changed lines; deep-modules designs simple interfaces that hide a lot; error-handling-design defines errors out of existence; obvious-code covers comments, names and consistency; design-it-twice compares designs before coding and checks the design note |
| [`code-quality-tools`](skills/README.md#code-quality-linting-for-any-language-code-quality-tools) | 5 | Code quality for any programming language: lint-checker detects a project's languages and the linters it configures or has installed (ruff, ESLint, Biome, golangci-lint, clippy, RuboCop, ShellCheck and more; for Java and Kotlin the Gradle or Maven build's Checkstyle, PMD, SpotBugs, ktlint, detekt, Spotless and Android Lint tasks), runs them in one report with safe auto-fix, and adds built-in checks for conflict markers, syntax errors, leftover debug code and whitespace that need no tools |
| [`playwright-tools`](skills/README.md#playwright-e2e-tests-debugging-ci--browser-agent-playwright-tools) | 5 | Playwright (up to 1.65): write resilient end-to-end tests that fit your team's conventions (with a suite audit script), debug failing and flaky tests from JSON or JUnit reports and traces, generate CI pipelines with sharding and merged reports for GitHub, GitLab, Azure and Jenkins, let the agent drive a browser through the Playwright MCP server, and plan upgrades across breaking changes |
| [`robotframework-tools`](skills/README.md#robot-framework-suites-libraries-results--ci-robotframework-tools) | 4 | Robot Framework (up to 7.5): write and modernise suites with VAR, typed and secret variables, GROUP, test metadata and Markdown tests (with an audit script), build Python keyword libraries with typed arguments and Markdown Libdoc, analyse output.xml/output.json for failures and flaky tests, and generate CI pipelines with rerun-and-merge, pabot and JUnit results |
| [`uiautomator-tools`](skills/README.md#ui-automator-android-ui-tests-in-kotlin--java-uiautomator-tools) | 3 | Android UI Automator skill set from the official docs (Kotlin and Java, androidx.test.uiautomator 2.4.1): uiautomator-test-authoring sets up the project and writes tests with the 2.4 uiAutomator { } DSL or UiDevice/By/Until/UiObject2, generates tests, page objects, Macrobenchmarks and Baseline Profile generators; uiautomator-migration audits suites and moves UiSelector/UiObject/UiScrollable code to the current APIs; uiautomator-run-debug runs tests with Gradle or am instrument and explains failures; android-uiautomator-locators turns the device screen into locators |
| [`junit-tools`](skills/README.md#junit-6-java--kotlin-tests-migration--reports-junit-tools) | 3 | JUnit 6 skill set from the official JUnit User Guide (Java and Kotlin, JUnit 6.1.3): junit-test-authoring sets up Gradle/Maven and writes Jupiter tests (assertions, lifecycle, nested, parameterized tests and classes, extensions, parallel runs) and generates a test class for a source file; junit-migration audits suites and migrates JUnit 3/4 and JUnit 5 code to JUnit 6, finding tests that never run; junit-run-reports runs tests with Gradle, Maven or the ConsoleLauncher and explains JUnit XML and Open Test Reporting results (causes, flaky, slowest, Markdown summary); kotlin-unit-test adds Kotlin coverage and mutation checks |
| [`api-testing-tools`](skills/README.md#api-testing-rest-apis-of-web-applications-api-testing-tools) | 1 | REST API testing for web applications in any field (banking, healthcare, e-commerce, insurance, telecom, government, SaaS): rest-api-testing plans cases from an OpenAPI spec, writes functional, negative, auth and contract tests, and runs JSON suites with a stdlib Python runner that retries only safe requests, polls instead of sleeping, masks secrets, restricts hosts and writes JUnit and Markdown reports; with REST Assured, pytest, Postman/Newman, Karate, Playwright and SuperTest examples |
| [`security-tools`](skills/README.md#security-secrets-dependencies--llm-apps-security-tools) | 1 | Find leaked secrets and risky dependency pins before they ship, and secure LLM apps against prompt injection, prompt leaking and hallucinated packages. |
| [`cypress-tools`](skills/README.md#cypress-cypress-tools) | 2 | Cypress 16: write reliable end-to-end tests, audit a suite, run it, explain failures and set up CI |
| [`pytest-tools`](skills/README.md#pytest-pytest-tools) | 2 | pytest: design suites with fixtures and parametrize, audit tests, explain failures and set up CI |
| [`delivery-tools`](skills/README.md#build--deliver-github-actions--docker-delivery-tools) | 2 | Build and deliver: write, secure and debug GitHub Actions workflows, and write small, safe, fast-building Docker images, each with an audit script |
| [`database-tools`](skills/README.md#databases-safe-schema-changes-database-tools) | 1 | Databases: change a live schema without downtime or data loss, with a script that finds locking and destructive SQL in PostgreSQL and MySQL migrations |
| [`web-tools`](skills/README.md#web-accessibility-web-tools) | 1 | Web: build and check pages people can use with a keyboard, a screen reader or low vision, against WCAG 2.2 AA |
| [`productivity-tools`](skills/README.md#productivity-plan-decide-report-productivity-tools) | 10 | Everyday work around the code: meeting notes, status updates, planning, estimates, decisions, incidents, research, messages, CSV data and automating repeated work |
| [`android-app-tools`](skills/README.md#android-and-android-automotive-apps-android-app-tools) | 5 | Build and test Android apps and Android Automotive OS (AAOS) car apps: Android CLI, app code, tests, car app rules and driving-state tests. |
| [`git-getting-started`](skills/README.md#git-getting-started-git-getting-started) | 1 | Git fundamentals: install and configure Git, create repositories, record changes, view history, undo mistakes, tags and aliases |
| [`git-branching`](skills/README.md#git-branching--merging-git-branching) | 1 | Git branching & merging: branches, merging, remote-tracking branches, rebasing, advanced merge conflicts and rerere |
| [`git-collaboration`](skills/README.md#git-remotes--collaboration-git-collaboration) | 1 | Collaborating with Git: remotes, protocols, hosting a Git server (SSH, daemon, Smart HTTP, GitWeb), distributed workflows, GitHub and credentials |
| [`git-power-tools`](skills/README.md#git-power-tools-git-power-tools) | 1 | Git power tools: revision selection, interactive staging, stash, signing, searching, rewriting history, reset, bisect/blame, submodules, bundles and replace |
| [`git-customization`](skills/README.md#git-customization--hooks-git-customization) | 1 | Customizing Git: configuration, attributes, client/server hooks, enforced policies and environment variables |
| [`git-internals`](skills/README.md#git-internals-git-internals) | 1 | Git internals: plumbing commands, objects, references, packfiles, refspecs, transfer protocols, maintenance and data recovery |
| [`git-integrations`](skills/README.md#git-other-systems--apis-git-integrations) | 1 | Git with other systems and tools: Git as an SVN/Mercurial/Perforce client, migrating to Git, PowerShell, JGit and libgit2 |
| [`git-reference`](skills/README.md#git-full-reference-git-reference) | 1 | Full Pro Git reference skill: chapter-by-chapter source knowledge for Git questions no focused skill covers |
| `core-skills` (bundle) | 14 | Start here: the default set for any project. The spec-driven workflow from idea to release, bug diagnosis, review, domain checklists, skill routing and session handoffs (bundle) |
| `git-skills` (bundle) | 8 | Every Git skill: 7 topic skills plus the Pro Git reference (bundle of every git-* plugin) |
<!-- categories:end -->

See the full list in [`skills/README.md`](skills/README.md). The machine-readable index is [`catalog.json`](catalog.json).

## Install

One line opens a menu that shows what skill-hub offers and sets up your AI tools. It needs Python 3.8+.

```powershell
# Windows PowerShell (a normal window, not administrator)
irm https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.ps1 | iex
```
```bat
:: Windows Command Prompt (cmd)
powershell -NoProfile -Command "irm https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.ps1 | iex"
```
```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.sh | sh
```

Choose **1** for the one-time setup of your own account, or **2** to set up a project. The menu shows the plan, and nothing is written before you say yes. The line saves no file in the folder you are in and changes no PowerShell policy.

**Any AI tool.** The installer finds the tools in [the table below](#where-each-agent-reads-skills), including OpenCode, and writes to the folder each one documents. It also always fills the shared `.agents/skills` folder, which many other tools read, so a tool you add later finds the skills too.

The commands below use `install.py` directly: `python tools/install.py` in a clone, or download [the file](tools/install.py). To pass options to the one-line version:

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.ps1))) --init
```
```bash
curl -fsSL https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.sh | sh -s -- --init
```

### The standard way: one file per project

`skill-hub.json` in the project's root says which skills the project uses, from which hub version. One command creates it and installs from it.

```bash
# in the project folder
python install.py --init                       # suggest skills for this stack, install and record them
python install.py --init --skill playwright-ci # add one to the project's set
python install.py --init --check               # change nothing; exit 1 if skills are missing, edited or another version
python install.py --init --update              # move the project to this installer's version
```

It reads file names and manifests (nothing leaves your machine), shows the plan and asks before it writes.

**Rules for a team**

1. **The project's skills are in `skill-hub.json`**, not only in someone's personal folder.
2. **Commit `skill-hub.json` and the installed skill folders.** Fresh clones and cloud agents then work without an install step.
3. **Do not edit installed copies.** Change the skill in the hub, then update. `--init --force` puts edited copies back.
4. **Update in a pull request**, so that everyone sees what changed.
5. **Check it in CI**:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.sh | sh -s -- --init --check
   ```

The file records a release (`ref`) and a fingerprint of each skill's content, so everyone gets the same files. If a branch such as `main` has changed since, `--init` stops and says so instead of installing something else. If the file names another hub, the installer asks you to confirm it with `--repo`.

### For yourself, in every project

`tools/install.py` needs only Python 3.8+, with no clone and no Node. **`--setup` does everything in one go:** it detects which AI agents and IDEs are installed, installs the 14 core skills for them (`--all` installs every skill), and registers the **skill-hub MCP server** in each agent's MCP config, so agents can search the whole hub and load any other skill on demand. It also registers the **skill-dispatcher** hook, so what you type is routed to the right skills, with independent parts planned to run in parallel: on every prompt in Claude Code, Codex and Antigravity, and as a once-per-session instruction in GitHub Copilot, whose prompt hook can't add context (`--no-prompt-hook` skips it; Codex asks you to trust the new hook once in `/hooks`). It shows the exact plan and changes nothing until you say yes.

```bash
python install.py --setup        # or choose 1 in the menu

# afterwards
python install.py --doctor       # what is set up per agent, and a self-check of the MCP server
python install.py --uninstall    # remove everything it set up
```

Run it with **no options** for a menu instead: set up everything, install or update the skills you choose, update or remove installed skills, add or remove MCP servers, check (doctor), or remove everything. The [guide](GUIDE.md) walks through it step by step.

How the MCP server is set up: the installer copies the hub to `~/.skill-hub/hub` (or `$SKILLHUB_HOME/hub`) and adds one `skill-hub` entry to each agent's MCP config ([locations below](#where-each-agent-reads-skills)). It merges into existing files, changes only its own entry, keeps a `.skillhub-backup` of each file it first edits, and leaves files it can't parse safely (for example JSON with comments) alone and prints the entry to paste instead. The server is read-only; add `--mcp-allow-install` to let agents install skills after you approve each plan.

**Other MCP servers, into every agent at once.** The same installer adds any stdio MCP server to every detected agent's config (user-level, merged, with backups). It has presets for common servers, and `--mcp-test` starts the server and checks that it answers before anything is written:

```bash
python install.py --list-mcp                                        # servers each agent has, and the presets
python install.py --add-mcp playwright --mcp-test                   # preset: filesystem, memory, fetch, git, time, playwright, github, ...
python install.py --add-mcp filesystem --mcp-arg ~/work             # presets that need arguments
python install.py --add-mcp github --mcp-env GITHUB_PERSONAL_ACCESS_TOKEN   # secret copied from your environment
python install.py --add-mcp mydb --mcp-command "uvx my-db-mcp --readonly"   # any other server
python install.py --remove-mcp playwright
```

On Windows, `npx`-style launchers are written as `cmd /c npx ...` so agents can start them.

On Windows, a clone or a downloaded `install.bat` works too: double-click it for the same menu, or run `install.bat --check` to only check the preconditions.

The one-line commands use the installer attached to the latest [release](https://github.com/NILANJAN-01/skill-hub/releases). It installs that same release and checks the download against the release's `SHA256SUMS`. If the latest release is older than 2.0, they use the current `main` instead, which is not checksum-verified. Set `SKILLHUB_REF` to a tag or branch to choose yourself.

The first line of every run says which version it installs and where from. Runs end with a summary; anything left for you to do by hand (for example a config file it could not parse) is listed there, and the exit code is 0 done, 1 error, 2 bad options, 3 partly done, 4 cancelled. `--verbose` lists every skill; `--version` shows the installer version.

Each release also lists `SHA256SUMS`, one zip per skill (for upload UIs such as Claude.ai) and `catalog.json`. When the installer downloads a release (`--ref v2.0.0` or `SKILLHUB_REF`), it checks the archive against that release's `SHA256SUMS` and stops on a mismatch. Running a fork? Use `--repo owner/name` (or set `SKILLHUB_REPO`) and `--ref <branch-or-tag>`.

The installer:
- **Reads the machine fresh on every run.** It looks for installed apps, commands on your PATH and the agents' config folders.
- **Writes to the fewest folders** that cover every agent you pick. For example, Copilot also reads Claude Code's and Codex's folders, so nothing gets installed twice.
- **Skips skills an agent can already see.** It asks before replacing a skill that differs from the hub, and offers to remove redundant identical copies. A repeat run reports *"Nothing to do"*.

To skip the questions (scripts, CI, dotfiles), pass options instead:

```bash
python install.py --detect                                        # which agents are installed
python install.py --list                                          # agents, plugins, skills
python install.py --init                                          # skills that fit this project
python install.py --setup --yes                                   # core skills + MCP server, no questions
python install.py --setup --all                                   # every skill instead of the core set
python install.py --setup --agent cursor --project .              # core skills, one agent, this project
python install.py --agent detected --mcp --global                 # only the MCP server
python install.py --agent detected --prompt-hook --global         # only the skill-dispatcher hooks
python install.py --agent claude-code --skill token-optimizer --token-hooks --global   # read guard + usage tracking
python install.py --agent claude-code --plugin ai-agent-tools --mcp --global
python install.py --agent detected --all --global --yes           # every skill, no MCP server
python install.py --agent cursor --skill git-branching             # one skill, this project
python install.py --agent copilot,claude-code --plugin hub-tools --global
python install.py --agent codex --plugin git-skills --global --dry-run
python install.py --zip dist --plugin git-branching               # one .zip per skill, for upload UIs
```

`--installed` lists the hub skills already installed and the hub version each came from (the installer records this in a small `.skill-hub.json` in each skills folder). `--update` (same as `--force`) refreshes installed skills that differ from the hub in any file, `--remove` uninstalls the selected skills (it asks first), `--tidy` removes redundant copies, and `--each` copies into every agent's own folder instead of shared ones.

### Other ways to install

These do not read `skill-hub.json`. The `skills` CLI has its own lock file (`skills-lock.json`) and check; use one or the other in a project, not both.

#### The `skills` CLI (Node)

The community [`skills`](https://skills.sh) CLI also installs from this repo into 40+ agents:

```bash
npx skills add NILANJAN-01/skill-hub --skill git-branching      # detects your agents
npx skills add NILANJAN-01/skill-hub --list
```

#### Claude Code plugin marketplace

```
/plugin marketplace add NILANJAN-01/skill-hub
/plugin install git-branching --marketplace NILANJAN-01/skill-hub
```

Plugins: <!-- plugin-names:start -->`core-skills`, `spec-driven-tools`, `git-skills`, `git-getting-started`, `git-branching`, `git-collaboration`, `git-power-tools`, `git-customization`, `git-internals`, `git-integrations`, `git-reference`, `android-automation`, `adb-tools`, `gradle-tools`, `repo-tools`, `image-tools`, `video-tools`, `hub-tools`, `testing-tools`, `gitlab-ci-tools`, `writing-tools`, `shell-tools`, `learning-tools`, `youtube-tools`, `ai-efficiency-tools`, `ai-agent-tools`, `playwright-tools`, `robotframework-tools`, `uiautomator-tools`, `junit-tools`, `api-testing-tools`, `context-management-tools`, `software-design-tools`, `code-quality-tools`, `security-tools`, `cypress-tools`, `pytest-tools`, `aosp-tools`, `delivery-tools`, `database-tools`, `web-tools`, `productivity-tools`, `android-app-tools`<!-- plugin-names:end -->. On older Claude Code versions, add the marketplace first, then use `/plugin install <plugin>@skill-hub`.

#### Copy a folder or upload a zip

Copy a skill's folder (`skills/<area>/<group>/<name>/`; [skills/README.md](skills/README.md) links every one) into a folder from the table below, keeping only the last part, `<name>/`. For web apps with an upload UI, such as Claude.ai (**Settings → Capabilities → Skills**) or the Devin web app, upload the zip that `install.py --zip` produces.

### Where each agent reads skills

<!-- agents:start -->
<!-- Generated by tools/build_catalog.py -->
| Agent | `--agent` | Project folder | User folder | Also reads | MCP config (project / user) |
|---|---|---|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude-code` | `.claude/skills` | `~/.claude/skills` | - | [`.mcp.json` / `~/.claude.json`](https://code.claude.com/docs/en/mcp) |
| [Google Antigravity](https://antigravity.google/docs/skills) | `antigravity` | `.agents/skills` | `~/.gemini/config/skills` | `.agent/skills` | [`.agents/mcp_config.json` / `~/.gemini/config/mcp_config.json`](https://antigravity.google/docs/mcp) |
| [Devin](https://docs.devin.ai/product-guides/skills) | `devin` | `.agents/skills` | `~/.config/devin/skills` | `.devin/skills`, `.github/skills`, `.claude/skills`, `.cursor/skills`, `.windsurf/skills`, `.codex/skills` | [`.devin/mcp_config.json` / `~/.config/devin/mcp_config.json` (Windows: `%APPDATA%/devin/mcp_config.json`](https://docs.devin.ai/cli/extensibility/mcp/configuration) |
| [GitHub Copilot (VS Code)](https://code.visualstudio.com/docs/agent-customization/agent-skills) | `copilot` | `.github/skills` | `~/.copilot/skills` | `.agents/skills`, `.claude/skills` | [`.mcp.json` / `~/.copilot/mcp-config.json`](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) |
| [Cursor](https://cursor.com/docs/skills) | `cursor` | `.cursor/skills` | `~/.cursor/skills` | `.claude/skills`, `.codex/skills` | [`.cursor/mcp.json` / `~/.cursor/mcp.json`](https://cursor.com/docs/context/mcp) |
| [Windsurf (Devin Local)](https://docs.devin.ai/desktop/cascade/skills) | `windsurf` | `.devin/skills` | `~/.config/devin/skills` | `.windsurf/skills` | [`.devin/mcp_config.json` / `~/.config/devin/mcp_config.json` (Windows: `%APPDATA%/devin/mcp_config.json`](https://docs.devin.ai/desktop/cascade/mcp) |
| [OpenAI Codex](https://learn.chatgpt.com/docs/build-skills) | `codex` | `.agents/skills` | `~/.agents/skills` | - | [`.codex/config.toml` / `~/.codex/config.toml`](https://developers.openai.com/codex/mcp) |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `gemini-cli` | `.gemini/skills` | `~/.gemini/skills` | `.agents/skills` | [`.gemini/settings.json` / `~/.gemini/settings.json`](https://geminicli.com/docs/tools/mcp-server/) |
| [OpenCode](https://opencode.ai/docs/skills) | `opencode` | `.opencode/skills` | `~/.config/opencode/skills` | `.claude/skills`, `.agents/skills` | [`opencode.json` / `~/.config/opencode/opencode.json`](https://opencode.ai/docs/mcp-servers) |
| [Kilo Code](https://kilo.ai/docs/customize/skills) | `kilo` | `.kilo/skills` | `~/.kilo/skills` | `.claude/skills`, `.agents/skills` | - |
| [Roo Code](https://docs.roocode.com/features/skills) | `roo` | `.roo/skills` | `~/.roo/skills` | `.agents/skills` | - |
| [Cline](https://docs.cline.bot/customization/skills) | `cline` | `.cline/skills` | `~/.cline/skills` | `.claude/skills` | - |
| [JetBrains Junie](https://junie.jetbrains.com/docs/agent-skills.html) | `junie` | `.junie/skills` | `~/.junie/skills` | `.agents/skills` | - |
| [Kiro](https://kiro.dev/docs/skills/) | `kiro` | `.kiro/skills` | `~/.kiro/skills` | - | - |
| [Zed](https://zed.dev/docs/ai/skills) | `zed` | `.agents/skills` | `~/.agents/skills` | - | - |
| [Any Agent Skills tool (.agents)](https://agentskills.io) | `universal` | `.agents/skills` | `~/.agents/skills` | - | - |
<!-- agents:end -->

Commit project folders to share skills with your team. Install only the categories you need, because every installed skill adds its description to the agent's context. After installing, just describe the task. For example, *"rebase my feature branch onto main"* loads `git-branching`.

## Repository layout

```
skills/<area>/<group>/<name>/     one folder per skill, agent-neutral: SKILL.md (+ optional references/, scripts/, assets/)
                                  areas: testing, development, design, generic, external-tools (AREAS in tools/hublib.py)
.claude-plugin/marketplace.json   groups skills into plugins/categories (used by Claude Code and install.py)
examples/prompts.json             example prompts for every skill (source)
examples/PROMPTS.md               generated, readable list of every example prompt
catalog.json, skills/README.md    generated index of every skill, plugins and agents
index.html, prompts.html          optional local browser for the catalog (python -m http.server)
evals/                            routing test set, skill eval cases and their results (evals/README.md)
template/SKILL.md.tmpl            starting point for a new skill (not named SKILL.md, so it is never installed)
spec/agent-skills-spec.md         Agent Skills spec summary + hub conventions
tools/install.py                  multi-agent installer (source of truth for agent folders); tests in tools/test_install.py
tools/build_catalog.py            regenerates catalog.json, skills/README.md, examples/PROMPTS.md, prompts.html, agent tables
tools/validate_skills.py          spec + hub + portability checks (CI)
mcp-server/                       first MCP server (stdlib only): agents search and read the catalog
skill-hub-mcp/                    newer MCP server (stdlib only): search, route, read, and install skills after you agree
GUIDE.md                          step-by-step guide for people using the skills
AGENTS.md                         instructions for AI agents working on this repo
ARCHITECTURE.md                   how the hub fits together, and the full command list
```

## Add a skill to the hub

1. Pick the area and group the skill belongs to (see [the layout](skills/README.md#folder-layout); a new group is just a new folder), then `cp -r template skills/<area>/<group>/<your-skill>` and fill in `SKILL.md`. Give it a specific `description` that says what the skill does and when to use it. Keep the body **agent-neutral**: no instructions that only one IDE understands.
2. Add `"./skills/<area>/<group>/<your-skill>"` to a plugin in `.claude-plugin/marketplace.json`, and add at least 2 example prompts for it to `examples/prompts.json`.
3. Run the tools:
   ```bash
   python tools/build_catalog.py      # regenerate generated files
   python tools/validate_skills.py    # spec + hub + portability checks
   ```
4. Open one pull request per skill, titled `Add <skill> skill` or `Update <skill> skill: <what changed>`. CI runs the same checks.

[CONTRIBUTING.md](CONTRIBUTING.md) has the full rules. Any agent working in this repo follows [AGENTS.md](AGENTS.md), and the [`contribute-skill`](skills/generic/hub/contribute-skill/SKILL.md) skill walks an agent through the whole process.

### Generate skills from a PDF

[`skillforge`](skills/generic/hub/skillforge/SKILL.md) bundles `skillforge.py`, an offline generator that needs no API key, no LLM and no packages (Python standard library only). It turns a technical PDF into focused playbooks, and it produced the Git skills here:

```bash
python skills/generic/hub/skillforge/scripts/skillforge.py book.pdf --plan-only     # review the plan
python skills/generic/hub/skillforge/scripts/skillforge.py book.pdf --topics "rebase, hooks, bisect"
```

## Browse the catalog locally (optional)

```bash
python -m http.server     # then open http://localhost:8000
```

## Disclaimer

Skills are provided as-is, for productivity and education. Generated skills are extracted from their sources and can contain noisy bullets. Review a skill and test it in your own environment before relying on it for critical work. Skills can include scripts, so read a skill before installing it from any source.

## Credits & licenses

- The hub's own code and skills are released under the [MIT License](LICENSE), unless a skill's `license` field says otherwise.
- **Commercial use:** the `git-*` skills are **non-commercial** (CC BY-NC-SA 3.0, below), and redistributing them means keeping that license and the attribution. They live in their own plugins (`git-skills` and the `git-*` bundles), so you can install every other plugin (any whose name does not start with `git-`) without them. If you redistribute the hub commercially, remove `skills/development/git-*` first.
- The `git-*` skills are derived from [*Pro Git*](https://git-scm.com/book) by Scott Chacon and Ben Straub, licensed under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Each skill declares its license in the `license` field of its frontmatter.
- The hub layout follows [anthropics/skills](https://github.com/anthropics/skills). Skill paths come from each vendor's documentation, linked in the table above.
