# Using skill-hub: step-by-step guide

> Looking for everything in one place (every skill, script, installer option, agent and MCP tool)? Open the generated **[user guide](user-guide.html)** in a browser.

This guide takes you from nothing to working skills in your AI coding agents in about 5 minutes. The installer detects which agents you have and asks before changing anything. It works for **Claude Code, Google Antigravity, Devin, GitHub Copilot (VS Code), Cursor, Windsurf, OpenAI Codex, Gemini CLI, OpenCode** and any tool that reads the shared `.agents/skills` folder.

> **What's a skill?** A skill is a folder with a `SKILL.md` playbook. Once it's installed, your agent reads the skill's short description. When your request matches it, the agent loads the full playbook and follows it. You don't call skills by name; you just ask for what you want.

---

## Step 1: Check you have Python

The installer needs only **Python 3.8 or newer**. Open a terminal and run:

| System | Command | You should see |
|---|---|---|
| macOS / Linux | `python3 --version` | `Python 3.x.x` |
| Windows (PowerShell) | `python --version` | `Python 3.x.x` |

No Python? Install it from https://www.python.org/downloads/. On Windows, tick **"Add python.exe to PATH"**.

*(Prefer Node? You can use `npx skills` instead. See [Other ways to install](#other-ways-to-install).)*

## Step 2: Run one line. It opens a menu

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

```
Your AI tools
  [x] Claude Code
  [x] OpenCode
  [x] Any other tool that reads the shared .agents/skills folder

What would you like to do?
  1  One-time setup for me       14 core skills in every project, and a search over all 111   [default]
  2  Set up a project            skills that fit its code, shared with the team
  3  See what skill-hub offers   browse the skills; changes nothing
  4  Choose skills myself        install or update
  5  Update or remove skills     the ones already installed
  6  MCP servers                 add or remove, in every tool at once
  7  Check my setup              what is installed, and is it healthy
  8  Remove everything           all that skill-hub set up
```

New here? Look at **3** first, then choose **1**. It shows the plan first; **nothing is written until you say yes.** Then go to [Step 3](#step-3-restart-or-reload-your-agents).

What the choices do, and the same as commands for `install.py` (`python tools/install.py` in a clone):

**For a project (the standard way):** run `python install.py --init` in its folder. It reads the project's stack, suggests up to 8 skills, and records them in `skill-hub.json`. Commit that file, and teammates get the same skills with the same command. The file fixes the hub version and the content of each skill. `--init --check` verifies them, for example in CI, and `--init --update` moves to a newer version. See the [team rules](README.md#the-standard-way-one-file-per-project).

**For yourself, in every project:** `--setup` installs the 14 core skills (add `--all` for every skill) and the skill-hub MCP server into every agent it finds, for your user. It also adds the skill-dispatcher hook, which routes what you ask to the right skills and plans independent parts to run in parallel: on every prompt in Claude Code, Codex and Antigravity, and once per session in GitHub Copilot (`--no-prompt-hook` skips it; Codex asks you to trust the hook once in `/hooks`). It shows the plan first; **nothing is written until you say yes.**

This is the installer from the latest release: it installs that release and checks the download's checksum. The first line it prints says which version it installs and where from, and it ends with a summary. If it lists items that "need your attention" (for example a settings file it could not read safely), do those by hand; it prints exactly what to add.

Later, `python install.py --doctor` shows what is set up for each agent and checks that the MCP server starts, and `python install.py --uninstall` removes everything the installer set up, including the backups of your settings files once they are back to how they were.

**On Windows** you can also double-click `install.bat` from a clone. It checks Python and your folders, then opens the same menu. `install.bat --check` only checks.

What the installer does for you:

- **Detects agents fresh on every run**, from installed apps, commands on your PATH and the agents' own config folders.
- **Avoids duplicates.** Some agents read several folders. Copilot, for example, also reads Claude Code's and Codex's folders. The installer writes to the fewest folders that cover everyone you picked, and skips skills an agent can already see.
- **Never overwrites without asking.** If an installed skill differs from the hub version (an update, or your own edits), it asks first. The default is **no**.
- **Offers to tidy up.** If an identical copy becomes redundant because another folder now covers it, it offers to remove it.
- **Is safe to run again.** A repeat run reports *"Nothing to do"*.

> **Tip:** Install only what you need. Every installed skill adds its description to your agent's context. To browse first, see [`skills/README.md`](skills/README.md) or [`examples/PROMPTS.md`](examples/PROMPTS.md).

## Step 3: Restart or reload your agents

Most agents scan for skills when a session starts:

- **IDEs** (Antigravity, Cursor, Windsurf, VS Code with Copilot): reload the window or open a new chat.
- **CLIs** (Claude Code, Codex, Gemini CLI, Devin CLI): start a new session.
- **Cloud Devin:** install into the project (answer `2` to *Where?*), then commit and push the `.agents/skills/` folder. Devin reads skills from the repo.

## Step 4: Use them by just asking

Describe your task normally. For example, after installing `git-branching`:

> *"My feature branch is behind main. Put my commits on top of the latest main without a merge commit."*

The agent matches your request to the skill and follows its steps. [`examples/PROMPTS.md`](examples/PROMPTS.md) has 3 ready-made prompts for every skill.

**Want to force a specific skill?** Name it:

> *"Use the git-hooks skill: block commits whose message doesn't start with a ticket ID."*

## Step 5: Check that it worked

- **Ask your agent:** *"Which skills do you have available?"* The installed skill names should appear.
- **Check the folders** listed in the plan from Step 2. Each should contain `<skill-name>/SKILL.md`.
- **If the agent answered without using the skill:** that can happen for simple questions the agent already knows well. Name the skill explicitly (Step 4) when you want its exact procedure.

## Step 6: Share it with your team (optional)

If you answered `2` (only this project), the skills are in folders inside your repo, such as `.agents/skills/` or `.claude/skills/`. Commit them:

```bash
git add .agents/skills .claude/skills     # whichever folders the plan listed
git commit -m "Add skill-hub skills"
git push
```

Everyone who clones the repo now gets the skills in their agent automatically.

## Step 7: Update or remove skills

- **Check everything:** `python install.py --doctor` lists, per agent, how many hub skills it has (and which differ from the hub), whether the MCP server and the prompt hook are registered, and runs a self-check of the server.
- **See what is installed:** `python install.py --installed --global` lists every hub skill, the hub version it came from, and whether it still matches the hub. (Drop `--global` for the current project.)
- **Add other MCP servers to every agent:** `python install.py --list-mcp` shows the presets; `python install.py --add-mcp playwright --mcp-test` tests the server, then adds it to every detected agent. Use `--mcp-command "<command> <args>"` for any other server, `--mcp-env NAME` to copy a secret from your environment, and `--remove-mcp <name>` to take it out again.
- **Remove everything:** `python install.py --uninstall` removes the hub skills, the `skill-hub` MCP entries and the hub copy in `~/.skill-hub`. It lists everything and asks first.
- **Merged skills:** in this version 60 `git-*` skills became 7. Old names still work in commands. `python install.py --setup --tidy` lists the old copies it installed and removes them after you agree.
- **Update:** run the installer again, or add `--update`. It compares every file of a skill (not only `SKILL.md`), lists the skills that differ from the hub and asks before replacing them.
- **Remove a skill:** `python install.py --agent <agent> --skill <name> --global --remove`. It lists the copies it found and asks first. Deleting the folder by hand also works.
- **Stay on one version:** use the installer from a [release](https://github.com/NILANJAN-01/skill-hub/releases), or pass `--ref v2.0.0` (or set `SKILLHUB_REF`). Release downloads are checked against the release's `SHA256SUMS`.

## Step 3: Restart or reload your agents

Most agents scan for skills when a session starts:

- **IDEs** (Antigravity, Cursor, Windsurf, VS Code with Copilot): reload the window or open a new chat.
- **CLIs** (Claude Code, Codex, Gemini CLI, Devin CLI): start a new session.
- **Cloud Devin:** install into the project (answer `2` to *Where?*), then commit and push the `.agents/skills/` folder. Devin reads skills from the repo.

## Step 4: Use them by just asking

Describe your task normally. For example, after installing `git-branching`:

> *"My feature branch is behind main. Put my commits on top of the latest main without a merge commit."*

The agent matches your request to the skill and follows its steps. [`examples/PROMPTS.md`](examples/PROMPTS.md) has 3 ready-made prompts for every skill.

**Want to force a specific skill?** Name it:

> *"Use the git-hooks skill: block commits whose message doesn't start with a ticket ID."*

## Step 5: Check that it worked

- **Ask your agent:** *"Which skills do you have available?"* The installed skill names should appear.
- **Check the folders** listed in the plan from Step 2. Each should contain `<skill-name>/SKILL.md`.
- **If the agent answered without using the skill:** that can happen for simple questions the agent already knows well. Name the skill explicitly (Step 4) when you want its exact procedure.

## Step 6: Share it with your team (optional)

If you answered `2` (only this project), the skills are in folders inside your repo, such as `.agents/skills/` or `.claude/skills/`. Commit them:

```bash
git add .agents/skills .claude/skills     # whichever folders the plan listed
git commit -m "Add skill-hub skills"
git push
```

Everyone who clones the repo now gets the skills in their agent automatically.

## Step 7: Update or remove skills

- **Check everything:** `python install.py --doctor` lists, per agent, how many hub skills it has (and which differ from the hub), whether the MCP server and the prompt hook are registered, and runs a self-check of the server.
- **See what is installed:** `python install.py --installed --global` lists every hub skill, the hub version it came from, and whether it still matches the hub. (Drop `--global` for the current project.)
- **Add other MCP servers to every agent:** `python install.py --list-mcp` shows the presets; `python install.py --add-mcp playwright --mcp-test` tests the server, then adds it to every detected agent. Use `--mcp-command "<command> <args>"` for any other server, `--mcp-env NAME` to copy a secret from your environment, and `--remove-mcp <name>` to take it out again.
- **Remove everything:** `python install.py --uninstall` removes the hub skills, the `skill-hub` MCP entries and the hub copy in `~/.skill-hub`. It lists everything and asks first.
- **Merged skills:** in this version 60 `git-*` skills became 7. Old names still work in commands. `python install.py --setup --tidy` lists the old copies it installed and removes them after you agree.
- **Update:** run the installer again, or add `--update`. It compares every file of a skill (not only `SKILL.md`), lists the skills that differ from the hub and asks before replacing them.
- **Remove a skill:** `python install.py --agent <agent> --skill <name> --global --remove`. It lists the copies it found and asks first. Deleting the folder by hand also works.
- **Stay on one version:** use the installer from a [release](https://github.com/NILANJAN-01/skill-hub/releases), or pass `--ref v2.0.0` (or set `SKILLHUB_REF`). Release downloads are checked against the release's `SHA256SUMS`.

---

## Do it in one command (no questions)

Use options when you already know what you want, or for scripts, dotfiles and CI. Replace `...` with `python tools/install.py` in a clone, or with `python install.py` after downloading [the installer](tools/install.py).

```bash
... --setup --yes                                    # core skills + MCP server, every detected agent
... --setup --all --yes                              # the same with every skill
... --init --yes                                     # skills that fit the project in this folder
... --init --check                                   # CI: do the project's skills match skill-hub.json?
... --agent detected --mcp --global                  # only the skill-hub MCP server
... --agent detected --prompt-hook --global          # only the skill-dispatcher hooks
... --agent claude-code --skill token-optimizer --token-hooks --global   # read guard + usage tracking (opt-in)
... --detect                                         # just show which agents are installed
... --list                                           # agents, categories and every skill
... --agent detected --all --global                  # every skill, every detected agent, for you
... --agent cursor --skill git-branching              # one skill, one agent, this project
... --agent copilot,claude-code --plugin git-branching --global
... --agent codex --plugin git-skills --global --dry-run     # preview only
... --agent detected --all --global --yes            # no confirmation prompt (scripts)
... --agent detected --all --global --force --tidy   # also update changed skills and remove redundant copies
... --installed --global                             # what is installed, and from which hub version
```

Agent IDs for `--agent`:

| You use… | Agent ID |
|---|---|
| Claude Code | `claude-code` |
| Google Antigravity | `antigravity` |
| Devin | `devin` |
| GitHub Copilot in VS Code | `copilot` |
| Cursor | `cursor` |
| Windsurf | `windsurf` |
| OpenAI Codex | `codex` |
| Gemini CLI | `gemini-cli` |
| Every agent found on this computer | `detected` |
| Something else that supports Agent Skills | `universal` |

Categories for `--plugin`:

<!-- plugins-simple:start -->
<!-- Generated by tools/build_catalog.py -->
| Category | Skills | What's in it |
|---|---:|---|
| `core-skills` | 14 | Start here: the default set for any project. The spec-driven workflow from idea to release, bug diagnosis, review, domain checklists, skill routing and session... |
| `spec-driven-tools` | 10 | Spec-driven development with AI agents, for any domain: set up a project, clarify, write a traceable spec, split it into tasks, build test-first, diagnose bugs,... |
| `git-skills` | 8 | Every Git skill: 7 topic skills plus the Pro Git reference (bundle of every git-* plugin) |
| `git-getting-started` | 1 | Git fundamentals: install and configure Git, create repositories, record changes, view history, undo mistakes, tags and aliases |
| `git-branching` | 1 | Git branching & merging: branches, merging, remote-tracking branches, rebasing, advanced merge conflicts and rerere |
| `git-collaboration` | 1 | Collaborating with Git: remotes, protocols, hosting a Git server (SSH, daemon, Smart HTTP, GitWeb), distributed workflows, GitHub and credentials |
| `git-power-tools` | 1 | Git power tools: revision selection, interactive staging, stash, signing, searching, rewriting history, reset, bisect/blame, submodules, bundles and replace |
| `git-customization` | 1 | Customizing Git: configuration, attributes, client/server hooks, enforced policies and environment variables |
| `git-internals` | 1 | Git internals: plumbing commands, objects, references, packfiles, refspecs, transfer protocols, maintenance and data recovery |
| `git-integrations` | 1 | Git with other systems and tools: Git as an SVN/Mercurial/Perforce client, migrating to Git, PowerShell, JGit and libgit2 |
| `git-reference` | 1 | Full Pro Git reference skill: chapter-by-chapter source knowledge for Git questions no focused skill covers |
| `android-automation` | 5 | Android test automation and debugging: generate keyword/resource-id locator JSON from the screen of a device or a UIAutomator XML dump (including automotive OEM head... |
| `adb-tools` | 4 | ADB (Android Debug Bridge) skill set from the official docs: adb-tool is the central skill with all 139 commands, risk levels and one Python script; adb-connect sets... |
| `gradle-tools` | 1 | Gradle for Android: set up the wrapper, JDK, SDK and version catalog, check JDK/Gradle/AGP/Kotlin compatibility, diagnose build failures from a log, add libraries,... |
| `repo-tools` | 2 | Repositories in any language (Python, C, C++, Java, Kotlin, Go, JS/TS, Rust, C#): ARCHITECTURE.md with a Mermaid high-level design, code-flow sequence diagrams and a... |
| `image-tools` | 1 | Images: read any PNG/JPG/WebP/GIF/BMP with a Python script and report pixels (exact colours, regions, palette, pixel map, CSV) plus a plain-text description, EXIF and... |
| `video-tools` | 1 | Video: analyse MP4/MOV/MKV/WebM with a Python script - metadata, frames extracted as images, per-frame colours, brightness and motion, scenes, black and frozen... |
| `hub-tools` | 7 | Skills for working with the hub itself: find and install skills, contribute new skills, generate skills from technical PDFs (skillforge) and from web pages... |
| `testing-tools` | 2 | Testing: write, run and verify Kotlin unit tests class by class and method by method with Python scripts - Gradle/Maven/kotlinc runs, test-to-method mapping, quality... |
| `gitlab-ci-tools` | 3 | GitLab CI/CD: write .gitlab-ci.yml pipelines, debug failing or stuck pipelines, and make pipelines faster and cheaper |
| `writing-tools` | 1 | Writing: prepare blog posts, CVs (tailor to a job post, review), cover letters and technical docs, with templates and a checker script |
| `shell-tools` | 1 | Shell: run files, text, process, network, Git and build tasks correctly in PowerShell on Windows, with a bash-to-PowerShell map and troubleshooting |
| `learning-tools` | 1 | Learning: explain any Python file from beginner to advanced and generate study-notes HTML for interview preparation (concepts, gotchas, Q&A, fundamentals checklist) |
| `youtube-tools` | 1 | YouTube: extract a study or tech video's audio, analyse it (speech, pauses, pace) and turn the speech into text, then make text notes and a easy-to-read HTML overview... |
| `ai-efficiency-tools` | 4 | AI efficiency: audit a project for token waste, shrink logs, files and JSON before an agent reads them, track token usage per day and per skill on an HTML dashboard,... |
| `ai-agent-tools` | 7 | AI agents: build and probe MCP servers, design tool/function definitions models use well, write and lint prompts, tune and score classification prompts, secure LLM... |
| `playwright-tools` | 5 | Playwright (up to 1.65): write resilient end-to-end tests that fit your team's conventions (with a suite audit script), debug failing and flaky tests from JSON or... |
| `robotframework-tools` | 4 | Robot Framework (up to 7.5): write and modernise suites with VAR, typed and secret variables, GROUP, test metadata and Markdown tests (with an audit script), build... |
| `uiautomator-tools` | 4 | Android UI Automator skill set from the official docs (Kotlin and Java, androidx.test.uiautomator 2.4.1): uiautomator-test-authoring sets up the project and writes... |
| `junit-tools` | 4 | JUnit 6 skill set from the official JUnit User Guide (Java and Kotlin, JUnit 6.1.3): junit-test-authoring sets up Gradle/Maven and writes Jupiter tests (assertions,... |
| `api-testing-tools` | 1 | REST API testing for web applications in any field (banking, healthcare, e-commerce, insurance, telecom, government, SaaS): rest-api-testing plans cases from an... |
| `context-management-tools` | 4 | Context management for AI agents and LLM apps: context-handoff decides when to compact or restart a long session, drafts a handoff note from git state and checks... |
| `software-design-tools` | 5 | Software design rules AI agents follow on every code change, from the ideas in A Philosophy of Software Design: software-design-guardrails installs always-on design... |
| `code-quality-tools` | 5 | Code quality for any programming language: lint-checker detects a project's languages and the linters it configures or has installed (ruff, ESLint, Biome,... |
| `security-tools` | 2 | Find leaked secrets and risky dependency pins before they ship, and secure LLM apps against prompt injection, prompt leaking and hallucinated packages. |
| `cypress-tools` | 2 | Cypress 16: write reliable end-to-end tests, audit a suite, run it, explain failures and set up CI |
| `pytest-tools` | 2 | pytest: design suites with fixtures and parametrize, audit tests, explain failures and set up CI |
| `aosp-tools` | 1 | Android platform (AOSP) and Android Automotive OS development: sync, build, modules, AIDL and Vehicle HALs, SELinux, VINTF and platform tests |
| `delivery-tools` | 2 | Build and deliver: write, secure and debug GitHub Actions workflows, and write small, safe, fast-building Docker images, each with an audit script |
| `database-tools` | 1 | Databases: change a live schema without downtime or data loss, with a script that finds locking and destructive SQL in PostgreSQL and MySQL migrations |
| `web-tools` | 1 | Web: build and check pages people can use with a keyboard, a screen reader or low vision, against WCAG 2.2 AA |
| `productivity-tools` | 10 | Everyday work around the code: meeting notes, status updates, planning, estimates, decisions, incidents, research, messages, CSV data and automating repeated work |
| `android-app-tools` | 5 | Build and test Android apps and Android Automotive OS (AAOS) car apps: Android CLI, app code, tests, car app rules and driving-state tests. |
<!-- plugins-simple:end -->

`--all` installs every skill. `--skill a,b` installs specific skills by name.

---

## Example: all skills in VS Code (GitHub Copilot)

The full flow for one common setup: every hub skill, available in every folder you open in VS Code.

1. **Install the Git skills and the hub tools** (the `git-skills` and `hub-tools` categories) into Copilot's personal folder:

   ```powershell
   # Windows PowerShell
   & ([scriptblock]::Create((irm https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.ps1))) --agent copilot --plugin git-skills,hub-tools --global
   ```
   ```bash
   # macOS / Linux
   curl -fsSL https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.sh | sh -s -- --agent copilot --plugin git-skills,hub-tools --global
   ```
   This writes to `~/.copilot/skills/` (on Windows, `C:\Users\<you>\.copilot\skills\`). For one repo only, drop `--global` and run it from the repo root. The skills then go to `.github/skills/`, which you can commit for your team.

2. **Reload VS Code:** `Ctrl+Shift+P` → **Developer: Reload Window** (or just open a new chat). No setting needs to be turned on.
3. **Check they loaded:** `Ctrl+Shift+P` → **Chat: Open Customizations** → **Skills**. You can also type `/` (or `/skills`) in the Copilot Chat box.
4. **Use them** in Copilot Chat (`Ctrl+Alt+I`), in chat or agent mode:
   - Just ask: *"My feature branch is behind main. Put my commits on top of main without a merge commit."*
   - Or pick a skill as a slash command: *"`/git-customization` block commits whose message doesn't start with a ticket ID"*
5. **Update later** by running the installer again (it asks before replacing anything), or add `--force` to the command. Remove a skill by deleting its folder.

   Prefer to be asked? Run `python install.py` with no options, pick **GitHub Copilot (VS Code)** and **Everything**, then answer `1` to *Where?*.

> Copilot also reads `.agents/skills` and `.claude/skills` (and `~/.agents/skills`, `~/.claude/skills`). Don't install the same skill in more than one of them, or it shows up twice. If you also use Claude Code, Codex or another agent, name them all in one command (e.g. `--agent copilot,claude-code`) and the installer avoids duplicates.

---

## Other ways to install

### `skills` CLI (needs Node.js)

```bash
npx skills add NILANJAN-01/skill-hub --skill git-branching             # asks which agents
npx skills add NILANJAN-01/skill-hub --skill git-branching -a cursor   # a specific agent
```

### Claude Code plugin marketplace

Inside Claude Code:

```
/plugin marketplace add NILANJAN-01/skill-hub
/plugin install git-branching --marketplace NILANJAN-01/skill-hub
```

Get updates with `/plugin marketplace update skill-hub`.

### Web apps with an upload button (Claude.ai, Devin web app, …)

Create a zip per skill, then upload it in the app's skills settings (for Claude.ai: **Settings → Capabilities → Skills**):

```bash
python install.py --zip skill-zips --skill git-branching      # creates skill-zips/git-branching.zip
```

### Manually

Download or clone the repo and copy a skill's folder into your agent's folder. In the repo a skill is at `skills/<area>/<group>/<name>/` ([skills/README.md](skills/README.md) links every one); copy only the last part, `<name>/`:

<!-- agents-simple:start -->
<!-- Generated by tools/build_catalog.py -->
| Agent | This project | Just me |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Google Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` |
| Devin | `.agents/skills/` | `~/.config/devin/skills/` |
| GitHub Copilot (VS Code) | `.github/skills/` | `~/.copilot/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |
| Windsurf (Devin Local) | `.devin/skills/` | `~/.config/devin/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| Gemini CLI | `.gemini/skills/` | `~/.gemini/skills/` |
| OpenCode | `.opencode/skills/` | `~/.config/opencode/skills/` |
| Kilo Code | `.kilo/skills/` | `~/.kilo/skills/` |
| Roo Code | `.roo/skills/` | `~/.roo/skills/` |
| Cline | `.cline/skills/` | `~/.cline/skills/` |
| JetBrains Junie | `.junie/skills/` | `~/.junie/skills/` |
| Kiro | `.kiro/skills/` | `~/.kiro/skills/` |
| Zed | `.agents/skills/` | `~/.agents/skills/` |
<!-- agents-simple:end -->

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `python3: command not found` (macOS/Linux) | Install Python 3, or try `python` instead of `python3` |
| `python` opens the Microsoft Store (Windows) | Install Python from python.org with "Add to PATH" ticked, or use `py install.py ...` |
| `Access to the path ... is denied` in PowerShell | The window is in a folder you may not write to, such as `C:\Windows\System32`. Use the one line from [Step 2](#step-2-run-one-line-it-opens-a-menu): it saves nothing there. Open a normal window, not an administrator one |
| `running scripts is disabled on this system` | You ran `install.ps1` as a file. Use the one line from Step 2, which needs no policy change |
| `No permission to change ...` | Close the AI tools and run it again. If Windows Security has *Controlled folder access* on, allow `python.exe` |
| `unrecognized arguments: --setup` or `--init` | You have an old `install.py`. Use the one line from Step 2 |
| `differ from the hub` in the plan | The installed copy is older or was edited locally. Answer `y` to replace it, or add `--force` |
| `No terminal available for questions` | You ran it somewhere it can't ask questions (CI, scripts). Use options instead, e.g. `--agent detected --all --global --yes` |
| My agent isn't detected | Pick it by number anyway (it's listed as *not detected*), or pass `--agent <id>`. Detection looks for the app, its command, or its config folder |
| `will find N skill(s) in more than one folder` | Some agents read each other's folders (e.g. Copilot reads Claude Code's and Codex's). With that mix of agents a second copy can't be avoided. It's harmless, but the skill may be listed twice |
| `Unknown skill` / `Unknown plugin` | Check the spelling with `--list` |
| `unknown agent` | Use one of the IDs from [the table above](#do-it-in-one-command-no-questions) |
| Download fails or times out | Check your internet or proxy, or clone the repo and run `python tools/install.py ...` from it |
| Agent doesn't see the skill | Restart or reload it (Step 3). For project installs, check that you ran the installer from the project root |
| The same skill appears twice | It's in two folders your agent reads. Run the installer again and accept *Remove the redundant identical copies?*, or delete one copy |
| Skill loads but the advice doesn't fit | Skills can be imperfect. [Open an issue](https://github.com/NILANJAN-01/skill-hub/issues) with the prompt you used |

## Licenses

The `git-*` skills come from the *Pro Git* book and are **CC BY-NC-SA 3.0**: free to use and share for non-commercial purposes, and changes must use the same license. Every skill states its license in its `SKILL.md`.

## Want to add your own skill?

See [CONTRIBUTING.md](CONTRIBUTING.md). If you use an AI agent to help, it follows [AGENTS.md](AGENTS.md).
