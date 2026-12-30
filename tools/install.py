#!/usr/bin/env python3
"""Set up skill-hub for the AI coding agents / IDEs on this machine: skills and the skill-hub MCP server.

ONE COMMAND: detects your agents, installs the core skills (--all for every skill), registers the MCP server and the skill-dispatcher
hook (Claude Code, Codex, Antigravity, Copilot), shows the plan, and changes nothing until you confirm.

    python install.py --setup
    irm https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.ps1 | iex           # Windows PowerShell
    curl -fsSL https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.sh | sh      # macOS / Linux
    python install.py --doctor                                          # what is set up, and is it healthy
    python install.py --uninstall                                       # remove everything it set up

ONE PROJECT: reads the project's stack, suggests a few skills that fit, and records them in skill-hub.json. Commit
that file: a teammate who runs the same command gets the same skills, in whichever agent they use.
    python install.py --init                                            # in the project folder
    python install.py --init --skill playwright-ci                      # add one to the project's set

GUIDED MODE: run with no options for a menu (everything / choose / doctor / remove).

SCRIPTED MODE (CI, dotfiles, power users):
    python install.py --setup --yes                                     # the core set, no questions
    python install.py --setup --all                                     # every skill instead of the core set
    python install.py --agent cursor --plugin ai-agent-tools --mcp      # some skills + the MCP server
    python install.py --agent detected --mcp --global                   # only the MCP server
    python install.py --agent detected --prompt-hook --global           # only the skill-dispatcher hooks

OTHER MCP SERVERS, into every detected agent at once (user-level; merged, with backups):
    python install.py --list-mcp                                        # what each agent has + presets
    python install.py --add-mcp playwright --mcp-test                   # a preset; test it first
    python install.py --add-mcp filesystem --mcp-arg C:/work            # presets that need arguments
    python install.py --add-mcp github --mcp-env GITHUB_PERSONAL_ACCESS_TOKEN   # secret copied from env
    python install.py --add-mcp mydb --mcp-command "uvx my-db-mcp --readonly"   # any other server
    python install.py --remove-mcp playwright
    python install.py --list                                            # agents (+ detected), plugins, skills
    python install.py --detect                                          # just show which agents are installed
    python install.py --agent detected --plugin git-skills --global --yes
    python install.py --agent cursor --skill git-branching               # into ./.cursor/skills
    python install.py --agent copilot,claude-code --plugin hub-tools --global
    python install.py --zip dist --plugin git-branching                 # .zip per skill (upload UIs)
    python install.py --installed --global                              # what is installed, and which version

Standard library only (Python 3.8+). Nothing is written without confirmation (or --yes).
Existing skills are never overwritten unless you agree (or pass --force). Agent MCP config files are
merged: only the "skill-hub" entry changes, and the first edit of each file keeps a .skillhub-backup.
"""

from __future__ import annotations

import argparse
import atexit
import difflib
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import textwrap
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

DEFAULT_REPO = "NILANJAN-01/skill-hub"
# Forks can set SKILLHUB_REPO=owner/name (or pass --repo). Release builds replace DEFAULT_REF with
# the release tag, so an install.py downloaded from a release installs that same release.
DEFAULT_REF = "main"
REPO = os.environ.get("SKILLHUB_REPO") or DEFAULT_REPO

# Exit codes (also listed in --help).
EXIT_OK, EXIT_ERROR, EXIT_USAGE, EXIT_PARTIAL, EXIT_CANCELLED = 0, 1, 2, 3, 4
EXIT_CODES = ("Exit codes: 0 done (or nothing to do), 1 error, 2 bad options, 3 done but some items need "
              "your attention (listed at the end), 4 cancelled.")

VERBOSE = False          # --verbose: one line per skill instead of one per folder
SOURCE = ""              # where the hub came from, for the header line
ATTENTION: list = []     # items left for the user to finish by hand; a non-empty list means exit code 3
# Written into every folder the installer copies skills to: which hub skills are there, at which version.
MANIFEST = ".skill-hub.json"
PROJECT_FILE = "skill-hub.json"          # in a project's root: the skills the team agreed on (--init)
CORE_PLUGIN = "core-skills"              # what --setup installs unless told otherwise
# --init suggests these for every project, then the best skill of each detected stack, up to INIT_MAX in all.
INIT_BASE = ("clarify-requirements", "spec-writing", "spec-implement", "bug-diagnosis", "change-review")
INIT_MAX = 8

# --------------------------------------------------------------------------------------------
# Every agent the hub supports. SOURCE OF TRUTH: build_catalog.py copies this table into
# catalog.json and the agent tables in README.md / GUIDE.md. Only change it from vendor docs.
#   project / global         where the agent's own skills folder is (global: None = none on disk)
#   also_reads               other PROJECT folders the agent also scans
#   global_also_reads        other USER folders the agent also scans
#   detect.commands          executables on PATH that show the agent is installed
#   detect.paths             files/folders that show it is installed (~ and %VARS% expanded; a
#                            folder that only holds "skills/" does not count, since we create those)
#   mcp (optional)           where the agent reads MCP servers: project file, user file (a str, or
#                            {"nt": ..., "posix": ...} when it differs by OS), "format" (json or
#                            toml), the JSON "key" holding the servers (dots = nested), an optional entry
#                            "style", and the vendor "docs" page
#   prompt_hook              how to register skill-dispatcher as a hook, from the vendor's hook docs:
#                            "style" (nested / named / file, see the prompt hook section), the JSON
#                            file ("project": a personal, uncommitted file, or None; "global"; optional
#                            "home_env" + "home_rel" when an env var moves the user folder), the hook
#                            "event", the dispatcher "args" (output format the agent expects), "docs"
#   token_hooks              how to register token-optimizer's hooks (--token-hooks), from the vendor's
#                            hook docs: the JSON file ("project", "global"), and "hooks", a list of
#                            {"event", optional "matcher", "args" for token_hook.py}, plus "docs"
# --------------------------------------------------------------------------------------------
AGENTS = {
    "claude-code": {
        "name": "Claude Code", "project": ".claude/skills", "global": "~/.claude/skills",
        "also_reads": [], "global_also_reads": [],
        "native": "/plugin marketplace add NILANJAN-01/skill-hub",
        "docs": "https://code.claude.com/docs/en/skills",
        "detect": {"commands": ["claude"], "paths": ["~/.claude"]},
        "mcp": {"project": ".mcp.json", "global": "~/.claude.json", "format": "json", "key": "mcpServers",
                "docs": "https://code.claude.com/docs/en/mcp"},
        # UserPromptSubmit: the command's stdout is added to the model's context for that prompt.
        "prompt_hook": {"style": "nested", "project": ".claude/settings.local.json",
                        "global": "~/.claude/settings.json", "event": "UserPromptSubmit",
                        "args": ["--hook", "--no-briefs"], "docs": "https://code.claude.com/docs/en/hooks"},
        # PreToolUse can deny a tool call with a reason the model reads; SessionEnd gets transcript_path.
        "token_hooks": {"project": ".claude/settings.local.json", "global": "~/.claude/settings.json",
                        "hooks": [{"event": "PreToolUse", "matcher": "Read", "args": ["read-guard"]},
                                  {"event": "SessionEnd", "args": ["session-end", "--agent", "claude-code"]}],
                        "docs": "https://code.claude.com/docs/en/hooks"},
    },
    "antigravity": {
        "name": "Google Antigravity", "project": ".agents/skills", "global": "~/.gemini/config/skills",
        "also_reads": [".agent/skills"], "global_also_reads": [],
        "docs": "https://antigravity.google/docs/skills",
        "mcp": {"project": ".agents/mcp_config.json", "global": "~/.gemini/config/mcp_config.json",
                "format": "json", "key": "mcpServers", "docs": "https://antigravity.google/docs/mcp"},
        # No per-prompt event: PreInvocation runs before each model call (stdin lastUserInput), and
        # {"injectSteps": [{"ephemeralMessage": ...}]} adds a transient message. The dispatcher sends
        # the plan once per prompt. Same file for the App, CLI and IDE.
        "prompt_hook": {"style": "named", "project": None, "global": "~/.gemini/config/hooks.json",
                        "event": "PreInvocation", "args": ["--hook", "--hook-format", "injectsteps", "--no-briefs"],
                        "docs": "https://antigravity.google/docs/hooks"},
        "detect": {"commands": ["antigravity", "agy"],
                   "paths": ["~/.gemini/antigravity", "~/.gemini/antigravity-cli",
                             "%LOCALAPPDATA%/Programs/Antigravity", "/Applications/Antigravity.app"]},
    },
    "devin": {
        "name": "Devin", "project": ".agents/skills", "global": "~/.config/devin/skills",
        "also_reads": [".devin/skills", ".github/skills", ".claude/skills", ".cursor/skills",
                       ".windsurf/skills", ".codex/skills"],
        "global_also_reads": ["~/.agents/skills"],
        "note": "Cloud Devin reads skills committed to the repo; the global folder is for Devin Local / CLI.",
        "docs": "https://docs.devin.ai/product-guides/skills",
        "detect": {"commands": ["devin"], "paths": ["~/.config/devin", "/Applications/Devin.app"]},
        "mcp": {"project": ".devin/mcp_config.json",
                "global": {"nt": "%APPDATA%/devin/mcp_config.json", "posix": "~/.config/devin/mcp_config.json"},
                "format": "json", "key": "mcpServers",
                "docs": "https://docs.devin.ai/cli/extensibility/mcp/configuration"},
    },
    "copilot": {
        "name": "GitHub Copilot (VS Code)", "project": ".github/skills", "global": "~/.copilot/skills",
        "also_reads": [".agents/skills", ".claude/skills"],
        "global_also_reads": ["~/.agents/skills", "~/.claude/skills"],
        "docs": "https://code.visualstudio.com/docs/agent-customization/agent-skills",
        "detect": {"commands": ["code", "code-insiders", "copilot"],
                   "paths": ["~/.copilot", "~/.vscode", "~/.vscode-insiders",
                             "%LOCALAPPDATA%/Programs/Microsoft VS Code", "%ProgramFiles%/Microsoft VS Code",
                             "/Applications/Visual Studio Code.app", "/usr/share/code", "/snap/bin/code"]},
        # The portable Copilot format; the older .vscode/mcp.json ("servers" key) is deprecated.
        "mcp": {"project": ".mcp.json", "global": "~/.copilot/mcp-config.json", "format": "json",
                "key": "mcpServers", "docs": "https://code.visualstudio.com/docs/agents/reference/mcp-configuration"},
        # Output of a userPromptSubmitted command hook is ignored, so a sessionStart hook (top-level
        # {"additionalContext": ...}) adds a standing instruction to run the dispatcher. Every *.json in
        # the user hooks folder is loaded; VS Code, the Copilot app and the CLI share it.
        "prompt_hook": {"style": "file", "project": None, "global": "~/.copilot/hooks/skill-hub.json",
                        "home_env": "COPILOT_HOME", "home_rel": "hooks/skill-hub.json", "event": "sessionStart",
                        "args": ["--hook", "--hook-format", "session"],
                        "note": "once per session: tells the agent when to run the dispatcher",
                        "docs": "https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-hooks-reference"},
    },
    "cursor": {
        "name": "Cursor", "project": ".cursor/skills", "global": "~/.cursor/skills",
        "also_reads": [".claude/skills", ".codex/skills"],
        "global_also_reads": ["~/.claude/skills", "~/.codex/skills"],
        "docs": "https://cursor.com/docs/skills",
        "detect": {"commands": ["cursor", "cursor-agent"],
                   "paths": ["~/.cursor", "%LOCALAPPDATA%/Programs/cursor", "/Applications/Cursor.app"]},
        "mcp": {"project": ".cursor/mcp.json", "global": "~/.cursor/mcp.json", "format": "json",
                "key": "mcpServers", "docs": "https://cursor.com/docs/context/mcp"},
    },
    "windsurf": {
        "name": "Windsurf (Devin Local)", "project": ".devin/skills", "global": "~/.config/devin/skills",
        "also_reads": [".windsurf/skills"], "global_also_reads": ["~/.agents/skills"],
        "note": "Windsurf Cascade is now Devin Local; .windsurf/skills is still read as a legacy path.",
        "docs": "https://docs.devin.ai/desktop/cascade/skills",
        "detect": {"commands": ["windsurf"],
                   "paths": ["~/.codeium/windsurf", "~/.windsurf", "%LOCALAPPDATA%/Programs/Windsurf",
                             "/Applications/Windsurf.app"]},
        "mcp": {"project": ".devin/mcp_config.json",
                "global": {"nt": "%APPDATA%/devin/mcp_config.json", "posix": "~/.config/devin/mcp_config.json"},
                "format": "json", "key": "mcpServers", "docs": "https://docs.devin.ai/desktop/cascade/mcp"},
    },
    "codex": {
        "name": "OpenAI Codex", "project": ".agents/skills", "global": "~/.agents/skills",
        "also_reads": [], "global_also_reads": [],
        "docs": "https://learn.chatgpt.com/docs/build-skills",
        "detect": {"commands": ["codex"], "paths": ["~/.codex"]},
        # Project-level .codex/config.toml is read only in projects the user marked as trusted.
        "mcp": {"project": ".codex/config.toml", "global": "~/.codex/config.toml", "format": "toml",
                "key": "mcp_servers", "docs": "https://developers.openai.com/codex/mcp"},
        # UserPromptSubmit with hookSpecificOutput.additionalContext. New hooks run only after the user
        # trusts them once in /hooks. Project .codex/hooks.json is shared (committed), so user-level only.
        "prompt_hook": {"style": "nested", "project": None, "global": "~/.codex/hooks.json",
                        "home_env": "CODEX_HOME", "home_rel": "hooks.json", "event": "UserPromptSubmit",
                        "args": ["--hook", "--hook-format", "json", "--no-briefs"],
                        "note": "trust it once in Codex's /hooks", "docs": "https://developers.openai.com/codex/hooks"},
    },
    "gemini-cli": {
        "name": "Gemini CLI", "project": ".gemini/skills", "global": "~/.gemini/skills",
        "also_reads": [".agents/skills"], "global_also_reads": ["~/.agents/skills"],
        "docs": "https://geminicli.com/docs/cli/skills/",
        "detect": {"commands": ["gemini"], "paths": []},
        "mcp": {"project": ".gemini/settings.json", "global": "~/.gemini/settings.json", "format": "json",
                "key": "mcpServers", "docs": "https://geminicli.com/docs/tools/mcp-server/"},
    },
    "opencode": {
        "name": "OpenCode", "project": ".opencode/skills", "global": "~/.config/opencode/skills",
        "also_reads": [".claude/skills", ".agents/skills"],
        "global_also_reads": ["~/.claude/skills", "~/.agents/skills"],
        "docs": "https://opencode.ai/docs/skills",
        "detect": {"commands": ["opencode"], "paths": ["~/.config/opencode", "~/.opencode"]},
        # Servers sit under mcp.servers, as {"type": "local", "command": [program, args...], "environment": {}}.
        # An existing opencode.jsonc is used instead of the .json file.
        "mcp": {"project": "opencode.json", "global": "~/.config/opencode/opencode.json", "format": "json",
                "key": "mcp.servers", "style": "opencode", "docs": "https://opencode.ai/docs/mcp-servers"},
    },
    "kilo": {
        "name": "Kilo Code", "project": ".kilo/skills", "global": "~/.kilo/skills",
        "also_reads": [".claude/skills", ".agents/skills"], "global_also_reads": ["~/.claude/skills", "~/.agents/skills"],
        "docs": "https://kilo.ai/docs/customize/skills",
        "detect": {"commands": ["kilo"], "paths": ["~/.kilo"]},
    },
    "roo": {
        "name": "Roo Code", "project": ".roo/skills", "global": "~/.roo/skills",
        "also_reads": [".agents/skills"], "global_also_reads": ["~/.agents/skills"],
        "docs": "https://docs.roocode.com/features/skills",
        "detect": {"commands": [], "paths": ["~/.roo"]},
    },
    "cline": {
        "name": "Cline", "project": ".cline/skills", "global": "~/.cline/skills",
        "also_reads": [".claude/skills"], "global_also_reads": [],
        "docs": "https://docs.cline.bot/customization/skills",
        "detect": {"commands": ["cline"], "paths": ["~/.cline"]},
    },
    "junie": {
        "name": "JetBrains Junie", "project": ".junie/skills", "global": "~/.junie/skills",
        "also_reads": [".agents/skills"], "global_also_reads": ["~/.agents/skills"],
        "docs": "https://junie.jetbrains.com/docs/agent-skills.html",
        "detect": {"commands": ["junie"], "paths": ["~/.junie"]},
    },
    "kiro": {
        "name": "Kiro", "project": ".kiro/skills", "global": "~/.kiro/skills",
        "also_reads": [], "global_also_reads": [],
        "note": "Kiro CLI 3.7.1 and later also reads .agents/skills.",
        "docs": "https://kiro.dev/docs/skills/",
        "detect": {"commands": ["kiro", "kiro-cli"], "paths": ["~/.kiro"]},
    },
    "zed": {
        "name": "Zed", "project": ".agents/skills", "global": "~/.agents/skills",
        "also_reads": [], "global_also_reads": [],
        "docs": "https://zed.dev/docs/ai/skills",
        "detect": {"commands": ["zed"], "paths": ["%LOCALAPPDATA%/Programs/Zed", "~/.config/zed", "/Applications/Zed.app"]},
    },
    "universal": {
        "name": "Any Agent Skills tool (.agents)", "project": ".agents/skills", "global": "~/.agents/skills",
        "also_reads": [], "global_also_reads": [],
        "note": "The shared folder many AI tools read. Always set up, so a tool you add later finds the skills.",
        "docs": "https://agentskills.io",
        "detect": {"commands": [], "paths": []},
    },
}


# ============================================================================ terminal colours
STYLES = {"bold": "1", "dim": "2", "red": "91", "green": "92", "yellow": "93", "blue": "94", "cyan": "96"}
_COLOR = None


def color_on() -> bool:
    """Colours only in a real terminal; NO_COLOR turns them off. Old Windows consoles need them switched on."""
    global _COLOR
    if _COLOR is None:
        _COLOR = not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb" and sys.stdout.isatty()
        if _COLOR and os.name == "nt":
            try:
                import ctypes
                kernel, mode = ctypes.windll.kernel32, ctypes.c_ulong()
                handle = kernel.GetStdHandle(-11)
                _COLOR = bool(kernel.GetConsoleMode(handle, ctypes.byref(mode))
                              and kernel.SetConsoleMode(handle, mode.value | 4))
            except (ImportError, AttributeError, OSError):
                _COLOR = False
    return _COLOR


def paint(text: str, *styles: str) -> str:
    if not color_on():
        return text
    return "\x1b[" + ";".join(STYLES[s] for s in styles) + "m" + text + "\x1b[0m"


def say(line: str) -> None:
    """Print a plan or result line, coloured by its mark: + add, ~ change, - remove, ! attention, = no change."""
    m = re.match(r"(\s*)([+~!=-])( .*)", line, re.S)
    style = {"+": "green", "~": "yellow", "-": "red", "!": "red", "=": "dim"}
    print(m.group(1) + paint(m.group(2), "bold", style[m.group(2)]) + m.group(3) if m else line)


# ============================================================================ folders we may write to
def remove_tree(path: Path) -> None:
    """Delete a folder. Windows refuses to delete read-only files, so clear that flag and try once more."""
    try:
        shutil.rmtree(path)
    except PermissionError:
        for p in [path, *path.rglob("*")]:
            if not p.is_symlink():
                os.chmod(p, 0o700 if p.is_dir() else 0o600)
        shutil.rmtree(path)


def not_a_project(folder: Path, dry: bool = False) -> str:
    """Why `folder` cannot be set up as a project; '' when it can."""
    if not folder.is_dir():
        return f"{folder} is not a folder"
    system = os.environ.get("SystemRoot") if os.name == "nt" else None
    if system and (folder == Path(system).resolve() or Path(system).resolve() in folder.parents):
        return f"{folder} is a Windows system folder, not a project (an administrator window starts there)"
    if folder == Path(folder.anchor):
        return f"{folder} is the top of a drive, not a project"
    if folder == Path.home().resolve():
        return f"{folder} is your home folder, not a project"
    if not dry:
        probe = folder / ".skillhub-write-test"
        try:
            probe.write_text("", encoding="utf-8")
            probe.unlink()
        except OSError as exc:
            return f"{folder} cannot be written to ({exc.strerror or exc})"
    return ""


def permission_help(exc: OSError) -> str:
    where = exc.filename or "a file"
    return (f"No permission to change {where}.\n"
            "  - Close the AI tools that may be using it, then run the installer again.\n"
            "  - Windows: if 'Controlled folder access' is on, allow python.exe in Windows Security.\n"
            "  - Do not use an administrator window or sudo: skills belong to your own user account.")


# ============================================================================ hub source
def find_local_root() -> Path | None:
    """The hub checkout this script lives in, if any."""
    try:
        here = Path(__file__).resolve().parent.parent
    except NameError:                     # running from stdin (curl | python)
        return None
    return here if (here / "skills").is_dir() and (here / ".claude-plugin").is_dir() else None


def _fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "skill-hub-installer"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def checksum_ok(data: bytes, sums: str, name: str) -> bool | None:
    """True/False if SHA256SUMS lists `name`; None if it does not."""
    for line in sums.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == name:
            return hashlib.sha256(data).hexdigest() == parts[0].lower()
    return None


def release_zip(ref: str) -> bytes | None:
    """The release's own archive, checked against its SHA256SUMS. None if the release has no such assets."""
    base = f"https://github.com/{REPO}/releases/download/{ref}/"
    name = f"skill-hub-{ref[1:]}.zip"
    try:
        sums = _fetch(base + "SHA256SUMS").decode("utf-8", "replace")
        data = _fetch(base + name)
    except (urllib.error.URLError, OSError):
        return None
    ok = checksum_ok(data, sums, name)
    if ok is None:
        return None
    if not ok:
        fail(f"Checksum mismatch for {name}: the download does not match the release's SHA256SUMS. "
             "Nothing was installed.")
    return data


def fail(msg: str, code: int = EXIT_ERROR) -> None:
    """Stop with a short message on stderr instead of a traceback. For code 1 the message is the exit value
    (SystemExit.code), so code that imports this module (the skill-hub MCP server) can show it."""
    if code == EXIT_ERROR:
        sys.exit(f"install.py: {msg}")
    print(f"install.py: {msg}", file=sys.stderr)
    exc = SystemExit(code)
    exc.message = msg                      # for importers, which see only the number in .code
    raise exc


def download_error(exc: Exception, ref: str) -> str:
    """A short, actionable explanation of a failed download."""
    if isinstance(exc, urllib.error.HTTPError):
        if exc.code == 404:
            return (f"{REPO}@{ref} was not found on GitHub (HTTP 404). Check the branch or tag (--ref, "
                    "$SKILLHUB_REF) and the repository (--repo, $SKILLHUB_REPO).")
        return f"GitHub answered HTTP {exc.code} for {REPO}@{ref}. Try again in a minute."
    reason = getattr(exc, "reason", exc)
    if "CERTIFICATE" in str(reason).upper():
        return (f"Could not verify GitHub's TLS certificate ({reason}). A corporate proxy may be intercepting "
                "HTTPS: install its root certificate for Python, or clone the repository and run "
                "tools/install.py from the clone.")
    return (f"Could not download {REPO}@{ref} ({reason}). Check your internet connection, proxy "
            "(HTTPS_PROXY) or VPN, or clone the repository and run tools/install.py from the clone.")


def download_hub(ref: str) -> Path:
    """Download and unpack the hub into a temp folder that is deleted when the installer exits."""
    global SOURCE
    print(f"Downloading {REPO}@{ref} ...")
    try:
        data = release_zip(ref) if re.fullmatch(r"v\d+(\.\d+)*", ref) else None
        verified = data is not None
        if data is None:
            data = _fetch(f"https://codeload.github.com/{REPO}/zip/{ref}")      # works for branches and tags
    except (urllib.error.URLError, OSError) as exc:
        fail(download_error(exc, ref))
    tmp = Path(tempfile.mkdtemp(prefix="skill-hub-"))
    atexit.register(shutil.rmtree, str(tmp), True)
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for m in z.namelist():                 # refuse path traversal
                if m.startswith("/") or ".." in Path(m).parts:
                    fail(f"Refusing suspicious archive member: {m}")
            z.extractall(tmp)
    except zipfile.BadZipFile:
        fail(f"The download of {REPO}@{ref} is not a valid archive. Try again, or clone the repository.")
    roots = [p for p in tmp.iterdir() if p.is_dir()]
    if len(roots) != 1 or not (roots[0] / "skills").is_dir():
        fail("Downloaded archive does not look like skill-hub.")
    if verified:
        SOURCE = f"release {ref} from github.com/{REPO} (checksum verified)"
    elif re.fullmatch(r"v\d+(\.\d+)*", ref):
        SOURCE = f"tag {ref} from github.com/{REPO} (no release checksums to verify)"
    else:
        SOURCE = (f"branch {ref} from github.com/{REPO} (latest development, not checksum-verified; for a "
                  f"verified release use https://github.com/{REPO}/releases/latest/download/install.py)")
    return roots[0]


def load_plugins(root: Path) -> dict:
    market = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return {p["name"]: {"description": p.get("description", ""),
                        "skills": [Path(s).name for s in p.get("skills", [])]}
            for p in market.get("plugins", [])}


_INDEX: dict = {}


def skill_index(root: Path) -> dict:
    """{skill name: its folder in the hub}. A skill is skills/<area>/<group>/<name>/ (older hubs: skills/<name>/)."""
    key = str(root)
    if key not in _INDEX:
        found: dict = {}

        def walk(folder: Path, left: int) -> None:
            try:
                children = sorted(p for p in folder.iterdir() if p.is_dir())
            except OSError:
                return
            for p in children:
                if p.name.startswith(".") or p.name == "__pycache__":
                    continue
                if (p / "SKILL.md").is_file():
                    found.setdefault(p.name, p)
                elif left > 1:
                    walk(p, left - 1)

        walk(root / "skills", 3)
        _INDEX[key] = found
    return _INDEX[key]


def unknown(kind: str, name: str, choices: list) -> None:
    """Stop on a mistyped agent, plugin or skill name, suggesting the closest matches (exit code 2)."""
    close = difflib.get_close_matches(name, choices, n=3, cutoff=0.6)
    hint = f" Did you mean {' or '.join(close)}?" if close else ""
    shown = ", ".join(choices) if len(choices) <= 12 else "run with --list to see them all"
    fail(f"unknown {kind} {name!r}.{hint} ({kind.capitalize()}s: {shown})", EXIT_USAGE)


def skill_src(root: Path, name: str) -> Path:
    try:
        return skill_index(root)[name]
    except KeyError:
        unknown("skill", name, all_skills(root))


def all_skills(root: Path) -> list:
    return sorted(skill_index(root))


def renamed_skills(root: Path) -> dict:
    """{old skill name: the skill that contains it now}."""
    try:
        data = json.loads((root / ".claude-plugin" / "renamed-skills.json").read_text(encoding="utf-8"))
        return dict(data.get("renamed", {}))
    except (OSError, ValueError, AttributeError, TypeError):
        return {}


def core_skills(root: Path) -> list:
    """The default set; every skill for a hub that has no core plugin."""
    plugins = load_plugins(root)
    return plugins[CORE_PLUGIN]["skills"] if CORE_PLUGIN in plugins else all_skills(root)


def resolve(root: Path, plugins_arg: list, skills_arg: list) -> list:
    renamed = renamed_skills(root)
    plugins, known = load_plugins(root), set(all_skills(root))
    chosen = []
    for p in plugins_arg:
        if p not in plugins:
            unknown("plugin", p, list(plugins))
        chosen += plugins[p]["skills"]
    for s in skills_arg:
        if s not in known and renamed.get(s) in known:
            print(f"  {s} is now part of {renamed[s]}")
            s = renamed[s]
        if s not in known:
            unknown("skill", s, sorted(known))
        chosen.append(s)
    return list(dict.fromkeys(chosen))          # de-duplicate, keep order


_REQUIRES = re.compile(r"^[ \t]+requires:[ \t]*[\"']?([^\"'\r\n]*)", re.M)


def skill_requires(root: Path, name: str) -> list:
    """Skills this one needs installed next to it: `metadata.requires` in its SKILL.md (comma-separated)."""
    try:
        text = (skill_src(root, name) / "SKILL.md").read_text(encoding="utf-8")
    except OSError:
        return []
    fm = re.match(r"\A---\r?\n(.*?)\r?\n---", text, re.S)
    m = _REQUIRES.search(fm.group(1)) if fm else None
    return [s.strip() for s in m.group(1).split(",") if s.strip()] if m else []


def with_requirements(root: Path, names: list) -> list:
    """`names` plus every skill they require, directly or through another, each added once and announced."""
    out, known = list(names), set(all_skills(root))
    i = 0
    while i < len(out):
        for need in skill_requires(root, out[i]):
            if need in known and need not in out:
                print(f"  + {need}  (needed by {out[i]})")
                out.append(need)
        i += 1
    return out


# ============================================================================ detection
def _expand(p: str) -> Path:
    return Path(os.path.expandvars(os.path.expanduser(p)))


def _is_evidence(p: Path) -> bool:
    if p.is_file():
        return True
    if p.is_dir():
        try:
            return any(child.name != "skills" for child in p.iterdir())
        except OSError:
            return False
    return False


def detect_agents() -> dict:
    """{agent id: [evidence, ...]} for every agent that looks installed. Read fresh on every run."""
    found = {}
    for k, a in AGENTS.items():
        ev = []
        for c in a["detect"]["commands"]:
            hit = shutil.which(c)
            if hit:
                ev.append(f"command `{c}`")
        for raw in a["detect"]["paths"]:
            if "%" in raw and os.name != "nt":
                continue
            p = _expand(raw)
            if "%" not in str(p) and _is_evidence(p):
                ev.append(str(p))
        if ev:
            found[k] = ev
    return found


# ============================================================================ planning
def reads(agent: str, use_global: bool, project: Path) -> list:
    """Folders the agent reads skills from, its own folder first."""
    a = AGENTS[agent]
    if use_global:
        return [_expand(p) for p in [a["global"], *a["global_also_reads"]] if p]
    return [project / p for p in [a["project"], *a["also_reads"]]]


def own_dir(agent: str, use_global: bool, project: Path) -> Path | None:
    a = AGENTS[agent]
    if use_global:
        return _expand(a["global"]) if a["global"] else None
    return project / a["project"]


def skill_files(base: Path) -> dict:
    """{relative path: file} for everything the installer copies from a skill folder."""
    return {p.relative_to(base).as_posix(): p for p in base.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}


def same_skill(src: Path, dst: Path) -> bool:
    """True if dst holds the same files as the hub copy (SKILL.md, scripts, references, assets).
    Line endings are ignored, so a Windows clone and a downloaded copy compare equal."""
    try:
        a, b = skill_files(src), skill_files(dst)
        return a.keys() == b.keys() and all(
            a[k].read_bytes().replace(b"\r\n", b"\n") == b[k].read_bytes().replace(b"\r\n", b"\n") for k in a)
    except OSError:
        return False


def fingerprint(folder: Path) -> str:
    """The content of a skill folder as a short hash: the same on every system and for every line ending."""
    h = hashlib.sha256()
    for name, path in sorted(skill_files(folder).items()):      # sorted as text: paths sort differently on Windows
        data = path.read_bytes().replace(b"\r\n", b"\n")
        h.update(f"{name}\0{len(data)}\0".encode("utf-8"))
        h.update(data)
    return h.hexdigest()[:20]


def clone_ref(root: Path) -> str:
    """The release tag a local clone is exactly at, or ''."""
    import subprocess
    try:
        out = subprocess.run(["git", "-C", str(root), "describe", "--tags", "--exact-match", "--match", "v*", "--dirty"],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True, timeout=20)
        return out.stdout.strip() if out.returncode == 0 and "dirty" not in out.stdout else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def is_release(ref: str) -> bool:
    return bool(re.fullmatch(r"v\d+(\.\d+)*", ref))


def hub_version(root: Path) -> str:
    try:
        market = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        return str(market.get("metadata", {}).get("version", ""))
    except (OSError, ValueError):
        return ""


def read_manifest(folder: Path) -> dict:
    try:
        data = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
        return data if isinstance(data.get("skills"), dict) else {"skills": {}}
    except (OSError, ValueError, AttributeError):
        return {"skills": {}}


def record(folder: Path, skill: str, version: str | None) -> None:
    """Note in the folder's manifest that `skill` was installed (version=None: it was removed)."""
    data = read_manifest(folder)
    if version is None:
        if skill not in data["skills"]:
            return
        del data["skills"][skill]
    else:
        data["skills"][skill] = {"version": version, "repo": REPO}
    path = folder / MANIFEST
    if data["skills"]:
        data["note"] = "Written by the skill-hub installer. Lists the hub skills in this folder."
        path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    elif path.is_file():
        path.unlink()


def make_plan(root: Path, names: list, agents: list, use_global: bool, project: Path,
              each: bool = False) -> dict:
    """Decide, per skill, which folders to write so every agent can see it, reusing existing copies.

    Returns {"install": {folder: [skill]}, "outdated": {folder: [skill]}, "uptodate": n,
             "redundant": {folder: [skill]}, "dupes": {agent: [skill]}, "served": {folder: [agent]}}"""
    plan = {"install": {}, "outdated": {}, "uptodate": 0, "redundant": {}, "dupes": {}, "served": {}}
    rd = {a: reads(a, use_global, project) for a in agents}
    candidates = list(dict.fromkeys(own_dir(a, use_global, project) for a in agents))
    for f in candidates:
        plan["served"][f] = [a for a in agents if f in rd[a]]
    for s in names:
        src = skill_src(root, s)
        existing = [f for f in dict.fromkeys(x for a in agents for x in rd[a]) if (f / s / "SKILL.md").is_file()]
        if each:
            targets = [own_dir(a, use_global, project) for a in agents]
            new = [f for f in dict.fromkeys(targets) if f not in existing]
        else:
            need = [a for a in agents if not any(f in existing for f in rd[a])]
            new = []
            while need:                       # fewest new folders that cover everyone left
                best = max(candidates, key=lambda f: (sum(f in rd[a] for a in need), -candidates.index(f)))
                new.append(best)
                need = [a for a in need if best not in rd[a]]
        for f in new:
            plan["install"].setdefault(f, []).append(s)
        for f in existing:
            if same_skill(src, f / s):
                plan["uptodate"] += 1
            else:
                plan["outdated"].setdefault(f, []).append(s)
        final = set(existing) | set(new)
        # an existing identical copy is redundant if everyone who reads it can still see another copy
        for f in existing:
            if same_skill(src, f / s) and all(any(g in final - {f} for g in rd[a]) for a in agents if f in rd[a]):
                plan["redundant"].setdefault(f, []).append(s)
                final.discard(f)
        for a in agents:
            if sum(f in final for f in rd[a]) > 1:
                plan["dupes"].setdefault(a, []).append(s)
    return plan


def copy_skill(root: Path, s: str, folder: Path) -> None:
    dst = folder / s
    if dst.exists():
        remove_tree(dst)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copytree(skill_src(root, s), dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    record(folder, s, hub_version(root))


def fmt(p: Path) -> str:
    home = str(Path.home())
    s = str(p)
    return "~" + s[len(home):] if s.startswith(home) else s


def merged_away(root: Path, folders: list, coming: list) -> list:
    """[(folder, old name)] for copies this installer made of skills that are now part of another skill, where that
    other skill is installed in the same folder or about to be."""
    renamed, out = renamed_skills(root), []
    for f in folders:
        ours = read_manifest(f)["skills"]
        for old in sorted(set(ours) & set(renamed)):
            if (f / old / "SKILL.md").is_file() and (renamed[old] in coming or (f / renamed[old] / "SKILL.md").is_file()):
                out.append((f, old))
    return out


def default_set(root: Path, agents: list, use_global: bool, project: Path) -> list:
    """The core skills, plus the new home of every merged skill this installer put in these agents' folders before,
    so an upgrade loses nothing."""
    renamed, names = renamed_skills(root), list(core_skills(root))
    for f in dict.fromkeys(f for a in agents for f in reads(a, use_global, project)):
        names += [renamed[s] for s in read_manifest(f)["skills"] if s in renamed]
    return list(dict.fromkeys(names))


def show_plan(plan: dict, agents: list) -> int:
    names = {a: AGENTS[a]["name"] for a in agents}
    work = 0
    print("\n" + paint("Plan:", "bold"))
    for f, skills in plan["install"].items():
        who = ", ".join(names[a] for a in plan["served"].get(f, [])) or "selected agents"
        say(f"  + install {len(skills):>3} skill(s) into {fmt(f)}   (read by {who})")
        work += len(skills)
    for f, skills in plan["outdated"].items():
        say(f"  ~ {len(skills):>3} installed skill(s) in {fmt(f)} differ from the hub (newer hub version or local edits)")
    for f, skills in plan["redundant"].items():
        say(f"  - {len(skills):>3} identical copy(ies) in {fmt(f)} become redundant (another folder covers them)")
    if plan["uptodate"]:
        say(f"  = {plan['uptodate']} skill copy(ies) already installed and up to date")
    if plan["dupes"]:
        say(f"  = {', '.join(names[a] for a in plan['dupes'])} read more than one of these folders and may list a skill "
            "twice. That is harmless.")
    if not work and not plan["outdated"] and not plan["redundant"]:
        print("  Nothing to do. Everything selected is already installed.")
    return work


def apply_plan(root: Path, plan: dict, update: bool, remove_redundant: bool, dry: bool) -> int:
    """Copy, update or remove skill folders. Prints one line per folder (one per skill with --verbose)."""
    n = 0
    pre = "would " if dry else ""

    def each(label: str, f: Path, skills: list, action, counted: bool = True) -> None:
        nonlocal n
        done = 0
        for s in skills:
            if VERBOSE:
                print(f"  {pre}{label}  {s}  ->  {fmt(f / s)}")
            try:
                if not dry:
                    action(f, s)
                done += 1
            except OSError as exc:
                needs_attention(f"{s} in {fmt(f)} was not changed. " + permission_help(exc)
                                if isinstance(exc, PermissionError) else f"{s} in {fmt(f)} was not changed: {exc}")
                break                                # the rest of this folder would fail the same way
        n += done if counted else 0
        if not VERBOSE:
            say(f"  + {pre}{label}  {done} skill(s)  ->  {fmt(f)}" if done == len(skills) else
                f"  ! {pre}{label}  only {done} of {len(skills)} skill(s)  ->  {fmt(f)}")

    def drop(f: Path, s: str) -> None:
        remove_tree(f / s)
        record(f, s, None)

    for f, skills in plan["install"].items():
        each("install", f, skills, lambda f, s: copy_skill(root, s, f))
    if update:
        for f, skills in plan["outdated"].items():
            each("update ", f, skills, lambda f, s: copy_skill(root, s, f))
    if remove_redundant:
        for f, skills in plan["redundant"].items():
            each("remove redundant", f, skills, drop, counted=False)
    return n


# ============================================================================ MCP server
# The installer also registers the hub's own MCP server (skill-hub-mcp) with each agent. It runs from
# a snapshot of the hub in ~/.skill-hub/hub (or $SKILLHUB_HOME/hub), so it keeps working when the clone
# moves or there never was one, and works offline. Agent configs are merged, never replaced: only the
# "skill-hub" entry is added, updated or removed, and the first change to a file keeps a backup.
MCP_NAME = "skill-hub"
SNAPSHOT_SKIP = (".git", ".github", "__pycache__", "*.pyc", "dist", "build", "node_modules", ".venv", "venv",
                 ".pytest_cache", ".mypy_cache", ".idea", ".vscode")
BACKUP_SUFFIX = ".skillhub-backup"


def hub_home() -> Path:
    return _expand(os.environ.get("SKILLHUB_HOME") or "~/.skill-hub")


def snapshot_dir() -> Path:
    return hub_home() / "hub"


def tree_hash(root: Path) -> str:
    """Hash of every file the snapshot copies (paths + contents, line endings normalised)."""
    h = hashlib.sha256()
    skip_dirs = {p for p in SNAPSHOT_SKIP if "*" not in p}
    for dirpath, dirs, files in os.walk(str(root)):
        dirs[:] = sorted(d for d in dirs if d not in skip_dirs)
        for name in sorted(files):
            if name.endswith(".pyc") or name == ".snapshot.json":
                continue
            p = Path(dirpath) / name
            h.update(p.relative_to(root).as_posix().encode("utf-8") + b"\0")
            try:
                h.update(p.read_bytes().replace(b"\r\n", b"\n"))
            except OSError:
                pass
    return h.hexdigest()


def snapshot_state(root: Path) -> str:
    """'missing', 'current' or 'outdated' compared with the hub at `root`."""
    snap = snapshot_dir()
    if not (snap / "skill-hub-mcp" / "skill_hub_mcp" / "__main__.py").is_file():
        return "missing"
    try:
        if snap.resolve() == root.resolve():
            return "current"
        meta = json.loads((snap / ".snapshot.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "outdated"
    return "current" if meta.get("hash") == tree_hash(root) else "outdated"


def write_snapshot(root: Path) -> None:
    snap = snapshot_dir()
    if snap.exists() and snap.resolve() == root.resolve():
        return
    snap.parent.mkdir(parents=True, exist_ok=True)
    tmp = snap.parent / "hub.new"
    if tmp.exists():
        remove_tree(tmp)
    shutil.copytree(str(root), str(tmp), ignore=shutil.ignore_patterns(*SNAPSHOT_SKIP))
    (tmp / ".snapshot.json").write_text(json.dumps(
        {"version": hub_version(root), "repo": REPO, "hash": tree_hash(root),
         "note": "Snapshot of skill-hub used by the skill-hub MCP server. Managed by install.py."}, indent=2) + "\n",
        encoding="utf-8")
    if snap.exists():
        remove_tree(snap)
    tmp.rename(snap)


def server_entry(allow_install: bool = False) -> dict:
    """The MCP server entry written into agent configs: this Python, the snapshot, stdio."""
    args = ["-m", "skill_hub_mcp"] + (["--allow-install"] if allow_install else [])
    return {"command": sys.executable or "python", "args": args,
            "env": {"PYTHONPATH": str(snapshot_dir() / "skill-hub-mcp")}}


def mcp_info(agent: str) -> dict | None:
    return AGENTS[agent].get("mcp")


def mcp_config_path(agent: str, use_global: bool, project: Path) -> Path | None:
    info = mcp_info(agent)
    if not info:
        return None
    raw = info["global"] if use_global else info["project"]
    if isinstance(raw, dict):
        raw = raw["nt" if os.name == "nt" else "posix"]
    if not raw:
        return None
    path = _expand(raw) if use_global else project / raw
    if info.get("style") == "opencode" and not path.is_file() and path.with_suffix(".jsonc").is_file():
        return path.with_suffix(".jsonc")
    return path


# ---- JSON configs
def get_servers(data: dict, key: str):
    """The object holding the servers; `key` may name a nested one ("mcp.servers")."""
    for part in key.split("."):
        if not isinstance(data, dict):
            return data
        data = data.get(part) or {}
    return data


def set_servers(data: dict, key: str, servers: dict) -> None:
    first, _, rest = key.partition(".")
    if not rest:
        data[first] = servers
        return
    inner = data.get(first) if isinstance(data.get(first), dict) else {}
    set_servers(inner, rest, servers)
    data[first] = {k: v for k, v in inner.items() if v != {}}


def styled_entry(info: dict, entry: dict) -> dict:
    """A server entry the way this agent writes it."""
    if info.get("style") != "opencode":
        return entry
    out = {"type": "local", "command": [entry["command"], *entry.get("args", [])]}
    if entry.get("env"):
        out["environment"] = entry["env"]
    return out


def read_json_config(path: Path) -> dict:
    """{} for a missing or empty file. ValueError if it is not a JSON object (comments, syntax errors)."""
    if not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        return {}
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("top level is not a JSON object")
    return data


def _same_entry(a, b) -> bool:
    def norm(e):
        if not isinstance(e, dict):
            return e
        e = dict(e)
        if e.get("type") == "stdio":            # some agents add this when they save
            del e["type"]
        if not e.get("env"):
            e.pop("env", None)
        return e
    return norm(a) == norm(b)


# ---- TOML configs (Codex). Only the one [mcp_servers.<name>] table being changed is touched, as text.
def _toml_table(line: str):
    """For a table header line, its dotted key parts; None for any other line."""
    s = line.strip()
    if not s.startswith("["):
        return None
    m = re.match(r'^\[\[?\s*([^\]]+?)\s*\]\]?\s*(#.*)?$', s)
    if not m:
        return []
    return [p.strip().strip('"').strip("'") for p in m.group(1).split(".")]


def toml_split(text: str, key: str, name: str = MCP_NAME):
    """(text without the [key.name] table and its sub-tables, that table's text or None)."""
    keep, ours, inside = [], [], False
    for line in text.splitlines(True):
        parts = _toml_table(line)
        if parts is not None:
            inside = len(parts) >= 2 and parts[0] == key and parts[1] == name
        (ours if inside else keep).append(line)
    return "".join(keep), ("".join(ours) if ours else None)


def toml_server_names(text: str, key: str) -> list:
    names = []
    for line in text.splitlines():
        parts = _toml_table(line)
        if parts and len(parts) == 2 and parts[0] == key and parts[1] not in names:
            names.append(parts[1])
    return names


def toml_render(key: str, entry: dict, name: str = MCP_NAME) -> str:
    q = json.dumps                                    # JSON strings are valid TOML basic strings
    lines = [f"[{key}.{name}]", f"command = {q(entry['command'])}",
             "args = [" + ", ".join(q(a) for a in entry["args"]) + "]"]
    if entry.get("env"):
        lines.append("env = { " + ", ".join(f"{k} = {q(v)}" for k, v in entry["env"].items()) + " }")
    return "\n".join(lines) + "\n"


# ---- writing JSON configs
def configured_servers(path: Path, info: dict) -> list:
    """Names of every MCP server in one config file ([] if missing or unreadable)."""
    try:
        if info["format"] == "toml":
            return toml_server_names(path.read_text(encoding="utf-8-sig"), info["key"]) if path.is_file() else []
        servers = get_servers(read_json_config(path), info["key"])
        return list(servers) if isinstance(servers, dict) else []
    except (OSError, ValueError):
        return []


def json_text(data, path: Path) -> str:
    """`data` as JSON, indented the way `path` already is (2 spaces for a new file), so a merge changes as
    little of the user's file as possible. Short arrays and objects written on one line come back expanded."""
    indent = 2
    try:
        m = re.search(r'\n([ \t]+)["}\]]', path.read_text(encoding="utf-8-sig")) if path.is_file() else None
    except OSError:
        m = None
    if m:
        indent = "\t" if m.group(1).startswith("\t") else len(m.group(1))
    return json.dumps(data, indent=indent, ensure_ascii=False) + "\n"


def write_json_config(path: Path, data: dict, adding: bool) -> None:
    """Write a merged JSON config. When a removal leaves nothing but empty values in a file skill-hub created
    (there is no backup, so the file did not exist before skill-hub's first edit), delete the file instead."""
    leftover = {k: v for k, v in data.items() if v not in ({}, [], None)}
    if not adding and not leftover and not path.with_name(path.name + BACKUP_SUFFIX).exists():
        if path.is_file():
            path.unlink()
        return
    _write_atomic(path, json_text(data, path), backup_first=adding)


def needs_attention(item: str) -> None:
    """Record something the installer left for the user to do by hand (shown at the end; exit code 3)."""
    ATTENTION.append(item)


def _write_atomic(path: Path, text: str, backup_first: bool = True) -> None:
    """Write via a temp file. Before the first change to an existing file, keep a .skillhub-backup copy."""
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = path.with_name(path.name + BACKUP_SUFFIX)
    if backup_first and path.is_file() and not backup.exists():
        shutil.copy2(str(path), str(backup))
    tmp = path.with_name(path.name + ".skillhub-tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(str(tmp), str(path))


# ============================================================================ prompt hook
# skill-dispatcher reads what the user asks and tells the agent which skills fit and what can run in
# parallel. Agents with a "prompt_hook" entry in AGENTS get it registered as a hook. Three config styles:
#   nested  {"hooks": {EVENT: [{"hooks": [handler]}]}}   merged with the user's other hooks
#   named   {NAME: {EVENT: [handler]}}                    our own named entry in a shared file
#   file    a whole hook file of our own                  {"version": 1, "hooks": {EVENT: [handler]}}
HOOK_SKILL = "skill-dispatcher"
HOOK_NEEDS = ("skill-dispatcher", "skill-router")      # the dispatcher imports the router's matcher
HOOK_NAME = "skill-hub-dispatcher"                      # our entry's name in "named" files
HOOK_TIMEOUT = 15


def hook_info(agent: str) -> dict | None:
    return AGENTS[agent].get("prompt_hook")


def hook_config_path(agent: str, use_global: bool, project: Path) -> Path | None:
    """The file the hook goes in; None when the agent has no such file at this scope."""
    info = hook_info(agent)
    if not info:
        return None
    if not use_global:
        return project / info["project"] if info.get("project") else None
    home = os.environ.get(info["home_env"]) if info.get("home_env") else None
    return Path(home) / info["home_rel"] if home else _expand(info["global"])


def _quoted(part: str) -> str:
    return f'"{part}"' if re.search(r"\s", part) else part


def hook_commands(info: dict, skill_dir: Path) -> tuple:
    """(posix-shell command, PowerShell command) running this Python on the installed dispatcher. Paths without
    spaces stay unquoted, so the same text also works in cmd and PowerShell."""
    py = Path(sys.executable).as_posix() if sys.executable else "python"
    parts = [py, (skill_dir / "scripts" / "dispatch.py").as_posix(), *info["args"]]
    cmd = " ".join(_quoted(p) for p in parts)
    return cmd, ("& " + cmd if cmd.startswith('"') else cmd)


def hook_entry(info: dict, skill_dir: Path):
    """What we write for this agent: a handler (nested), an event map (named) or a whole file (file)."""
    cmd, ps = hook_commands(info, skill_dir)
    if info["style"] == "file":
        return {"version": 1, "hooks": {info["event"]: [{"type": "command", "bash": cmd, "powershell": ps,
                                                         "timeoutSec": HOOK_TIMEOUT}]}}
    handler = {"type": "command", "command": cmd, "timeout": HOOK_TIMEOUT}
    return {info["event"]: [handler]} if info["style"] == "named" else handler


def _is_our_hook(h) -> bool:
    cmd = h.get("command", "") if isinstance(h, dict) else ""
    return isinstance(cmd, str) and HOOK_SKILL in cmd and "dispatch.py" in cmd


def hook_skills_folder(agent: str, use_global: bool, project: Path) -> Path | None:
    """Where this agent finds skill-dispatcher: the first folder it reads that has it, else its own folder
    (where the installer puts it). Agents that read another agent's folder get no second copy."""
    for folder in reads(agent, use_global, project):
        if (folder / HOOK_SKILL / "SKILL.md").is_file():
            return folder
    return own_dir(agent, use_global, project)


# ============================================================================ token hooks
# --token-hooks registers token-optimizer's hook script, for agents with a "token_hooks" entry in AGENTS:
# a read guard before file reads (blocks a whole read of a big file once, pointing the agent to a short
# version) and a usage import at session end. Opt-in: not part of --setup; --uninstall removes it.
TOKEN_SKILL = "token-optimizer"
TOKEN_SCRIPT = "token_hook.py"
TOKEN_HOOK_TIMEOUT = 30


def token_handlers(info: dict, skill_dir: Path) -> list:
    """[(event, matcher or None, handler)] running this Python on the installed token_hook.py."""
    py = Path(sys.executable).as_posix() if sys.executable else "python"
    out = []
    for h in info["hooks"]:
        parts = [py, (skill_dir / "scripts" / TOKEN_SCRIPT).as_posix(), *h["args"]]
        out.append((h["event"], h.get("matcher"),
                    {"type": "command", "command": " ".join(_quoted(p) for p in parts), "timeout": TOKEN_HOOK_TIMEOUT}))
    return out


def _is_token_hook(h) -> bool:
    cmd = h.get("command", "") if isinstance(h, dict) else ""
    return isinstance(cmd, str) and TOKEN_SKILL in cmd and TOKEN_SCRIPT in cmd


# ---- hooks files: {"hooks": {EVENT: [{"matcher"?: ..., "hooks": [handler, ...]}]}}, shared with the user's own hooks
def hooks_matching(data: dict, is_ours) -> list:
    """[(event, matcher or None, handler)] for every hook in a hooks file that `is_ours(handler)` picks."""
    hooks = data.get("hooks") if isinstance(data.get("hooks"), dict) else {}
    return [(event, g.get("matcher"), h) for event, groups in hooks.items() if isinstance(groups, list)
            for g in groups if isinstance(g, dict) and isinstance(g.get("hooks"), list)
            for h in g["hooks"] if is_ours(h)]


def merge_hooks(data: dict, is_ours, handlers: list) -> dict:
    """A copy of a hooks file with every hook `is_ours` picks taken out and `handlers` ([(event, matcher or None,
    handler)]) added, each in a group of its own. Every other hook and setting is kept, in order; groups and
    events left empty are dropped. Merging the same handlers twice gives the same file."""
    data = json.loads(json.dumps(data))
    hooks = data.get("hooks") if isinstance(data.get("hooks"), dict) else {}
    for event in list(dict.fromkeys(list(hooks) + [e for e, _, _ in handlers])):
        adds = [dict({"matcher": m} if m else {}, hooks=[h]) for e, m, h in handlers if e == event]
        groups = hooks.get(event)
        if not isinstance(groups, list):
            if adds:
                hooks[event] = adds
            continue
        kept = []
        for g in groups:
            if isinstance(g, dict) and isinstance(g.get("hooks"), list) and any(is_ours(h) for h in g["hooks"]):
                g = dict(g, hooks=[h for h in g["hooks"] if not is_ours(h)])
                if not g["hooks"]:
                    continue
            kept.append(g)
        kept += adds
        if kept:
            hooks[event] = kept
        else:
            hooks.pop(event, None)
    if hooks:
        data["hooks"] = hooks
    else:
        data.pop("hooks", None)
    return data


# ============================================================================ config entries
# What install.py writes into agents' config files: an MCP server entry, the skill-dispatcher hook and the
# token-optimizer hooks. Each is a ConfigEntry adapter that knows only its file and format; ConfigEntry does
# the rest: one row per file (agents sharing a file share it), safe reading, the plan lines, dry runs, and
# files that can't be read (never written; apply prints what to add by hand and records it). Callers do
#     rows = part.plan(agents, use_global, project, names)    # or removing=True
#     work = part.show(rows)                                  # prints this part of the plan; files to change
#     part.apply(rows, dry)                                   # once the user agreed; returns files changed
# A row is {"path", "agents", "want", "status", "reason"}. "want" is what goes in the file (None: remove ours).
# "status" is "missing", "same" or "differs" (adding), "present" or "missing" (removing), or "unreadable"
# with the "reason".
class ConfigEntry:
    key = ""            # this adapter's entry in AGENTS[agent]
    title = ""          # plan header
    thing = ""          # what the plan lines add, update or remove ("the hook")
    tag = ""            # what the apply lines name ("hook  skill-dispatcher")
    label = ""          # what the attention items name ("the skill-dispatcher hook")
    empty_note = None   # set: the header always shows, with this line when no chosen agent has a file

    # ---- the interface
    def plan(self, agents: list, use_global: bool, project: Path, names: list | None = None,
             removing: bool = False) -> list:
        """Rows for the agents' config files. names: the skills being installed alongside (an adapter skips
        agents that will not have the skill its entry runs); None checks every agent as it stands."""
        rows: dict = {}
        for a in agents:
            path = self.path(a, use_global, project)
            if path is None:
                continue
            if path in rows:
                rows[path]["agents"].append(a)
                continue
            want = None if removing else self.wanted(a, use_global, project, names)
            if want is None and not removing:
                continue
            row = {"path": path, "agents": [a], "want": want, "status": "", "reason": ""}
            try:
                row["status"] = self.state(a, path, want)
            except (OSError, ValueError) as exc:
                row["status"], row["reason"] = "unreadable", str(exc)
            rows[path] = row
        return list(rows.values())

    def show(self, rows: list) -> int:
        """Print this part of the plan; return how many changes it makes."""
        lines, work = [], 0
        for line, changes in self.preamble():
            lines.append(line)
            work += changes
        for r in rows:
            st, where = r["status"], fmt(r["path"])
            who = ", ".join(AGENTS[a]["name"] for a in r["agents"])
            if st == "unreadable":
                lines.append(f"  ! {where} ({who}) can't be read safely ({r['reason']}); it will be left alone")
            elif r["want"] is None:
                if st != "missing":
                    lines.append(f"  - remove {self.thing} from {where}   ({who})")
                    work += 1
            elif st == "same":
                lines.append(f"  = already set up in {where}   ({who})")
            else:
                note = self.info(r["agents"][0]).get("note")
                who += f"; {note}" if note else ""
                lines.append(f"  + add {self.thing} to {where}   ({who})" if st == "missing"
                             else f"  ~ update {self.thing} in {where}   ({who})")
                work += 1
        if not lines and self.empty_note is None:
            return 0
        print("\n" + paint(self.title + ":", "bold"))
        for line in lines:
            say(line)
        if not rows and self.empty_note:
            print(f"  {self.empty_note}")
        return work

    def apply(self, rows: list, dry: bool = False) -> int:
        """Make the planned changes (dry: only say them). Returns how many config files changed."""
        pre, n = "would " if dry else "", 0
        self.prepare(dry)
        for r in rows:
            st, where, agent, removing = r["status"], fmt(r["path"]), r["agents"][0], r["want"] is None
            if st == "unreadable":
                if not removing:
                    print(f"  skip  {where}: add this by hand ({self.info(agent)['docs']}):\n"
                          + "\n".join("        " + line for line in self.by_hand(agent, r["want"]).splitlines()))
                needs_attention(f"{where}: can't be read safely ({r['reason']}), so {self.label} "
                                + ("was not checked; if it is there, remove it by hand" if removing
                                   else "was not added; add it by hand as shown above"))
                continue
            if st == ("missing" if removing else "same"):
                continue
            verb = "remove" if removing else ("add" if st == "missing" else "update")
            print(f"  {pre}{verb} {self.tag}  in  {where}")
            try:
                if not dry:
                    self.write(agent, r["path"], r["want"])
            except PermissionError as exc:
                needs_attention(f"{where} was not changed. " + permission_help(exc))
                continue
            n += 1
        return n

    def check(self, agent: str, use_global: bool, project: Path) -> str | None:
        """One agent's state as it stands: "same", "differs", "missing" or "unreadable: <why>"; None when it has
        no such file."""
        rows = self.plan([agent], use_global, project)
        if not rows:
            return None
        return f"unreadable: {rows[0]['reason']}" if rows[0]["status"] == "unreadable" else rows[0]["status"]

    # ---- what an adapter provides
    def info(self, agent: str) -> dict:
        return AGENTS[agent].get(self.key) or {}

    def path(self, agent: str, use_global: bool, project: Path) -> Path | None:
        raise NotImplementedError

    def wanted(self, agent: str, use_global: bool, project: Path, names: list | None):
        """What this agent's file should hold; None when it gets nothing."""
        raise NotImplementedError

    def state(self, agent: str, path: Path, want) -> str:
        """missing / same / differs (want=None: missing / present). OSError or ValueError when unreadable."""
        raise NotImplementedError

    def write(self, agent: str, path: Path, want) -> None:
        """Put `want` in the file (None removes ours), keeping everything else in it."""
        raise NotImplementedError

    def by_hand(self, agent: str, want) -> str:
        """What to add by hand when the file can't be read."""
        raise NotImplementedError

    def preamble(self) -> list:
        """[(plan line, changes it makes)] shown before the files."""
        return []

    def prepare(self, dry: bool) -> None:
        """Work done before the files are written."""


class McpServer(ConfigEntry):
    """One MCP server entry (entry=None when only checking or removing), in JSON or TOML (Codex) configs."""
    key = "mcp"
    thing = "the server"
    empty_note = "(none of the chosen agents has a known MCP config location)"

    def __init__(self, name: str = MCP_NAME, entry: dict | None = None):
        self.name, self.entry = name, entry
        self.title, self.tag, self.label = f"MCP server ({name})", f"mcp  {name}", f"the {name} MCP server"

    def path(self, agent, use_global, project):
        return mcp_config_path(agent, use_global, project)

    def wanted(self, agent, use_global, project, names):
        return self.entry

    def state(self, agent, path, want):
        info = self.info(agent)
        if info["format"] == "toml":
            _, ours = toml_split(path.read_text(encoding="utf-8-sig") if path.is_file() else "", info["key"],
                                 self.name)
            if ours is None:
                return "missing"
            same = want is not None and ours.strip() == toml_render(info["key"], want, self.name).strip()
        else:
            servers = get_servers(read_json_config(path), info["key"])
            if not isinstance(servers, dict):
                raise ValueError(f"'{info['key']}' is not an object")
            if self.name not in servers:
                return "missing"
            same = want is not None and _same_entry(servers[self.name], styled_entry(info, want))
        return "present" if want is None else ("same" if same else "differs")

    def write(self, agent, path, want):
        info = self.info(agent)
        if info["format"] == "toml":
            text = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
            rest, _ = toml_split(text, info["key"], self.name)
            if want is not None:
                rest = rest.rstrip("\n") + ("\n\n" if rest.strip() else "") + toml_render(info["key"], want, self.name)
            _write_atomic(path, rest, backup_first=want is not None)
            return
        data = read_json_config(path)
        servers = get_servers(data, info["key"])
        if not isinstance(servers, dict):
            servers = {}
        if want is None:
            servers.pop(self.name, None)
        else:
            servers[self.name] = styled_entry(info, want)
        set_servers(data, info["key"], servers)
        write_json_config(path, data, adding=want is not None)

    def by_hand(self, agent, want):
        info = self.info(agent)
        if info["format"] == "toml":
            return toml_render(info["key"], want, self.name)
        data: dict = {}
        set_servers(data, info["key"], {self.name: styled_entry(info, want)})
        return json.dumps(data, indent=2)


class SkillHubServer(McpServer):
    """The skill-hub server. It runs from a copy of the hub, so adding it also copies or refreshes that copy."""

    def __init__(self, root: Path, allow_install: bool = False):
        super().__init__(MCP_NAME, server_entry(allow_install))
        self.root, self.snap = root, snapshot_state(root)

    def preamble(self):
        where = fmt(snapshot_dir())
        if self.snap == "missing":
            return [(f"  + copy the hub to {where} (the server runs from there)", 1)]
        if self.snap == "outdated":
            return [(f"  ~ refresh the hub copy in {where} (it differs from this hub)", 1)]
        return [(f"  = hub copy in {where} is up to date", 0)]

    def prepare(self, dry):
        if self.snap != "current":
            print(f"  {'would ' if dry else ''}copy hub  ->  {fmt(snapshot_dir())}")
            if not dry:
                write_snapshot(self.root)


class PromptHook(ConfigEntry):
    """The skill-dispatcher hook, in the agent's style: nested, named or a file of its own (see above)."""
    key = "prompt_hook"
    title = f"Prompt hook ({HOOK_SKILL}: routes requests to skills, plans parallel work)"
    thing, tag, label = "the hook", f"hook  {HOOK_SKILL}", f"the {HOOK_SKILL} hook"

    def path(self, agent, use_global, project):
        return hook_config_path(agent, use_global, project)

    def wanted(self, agent, use_global, project, names):
        folder = hook_skills_folder(agent, use_global, project)
        if folder is None or (names is not None and not all(n in names or (folder / n / "SKILL.md").is_file()
                                                            for n in HOOK_NEEDS)):
            return None
        return hook_entry(self.info(agent), folder / HOOK_SKILL)

    def state(self, agent, path, want):
        info, data = self.info(agent), read_json_config(path)
        if info["style"] == "file":
            current = data if path.is_file() else None
        elif info["style"] == "named":
            current = data[HOOK_NAME] if HOOK_NAME in data else None
        else:
            current = [(e, h) for e, _, h in hooks_matching(data, _is_our_hook)] or None
            want = None if want is None else [(info["event"], want)]
        if current is None:
            return "missing"
        return "present" if want is None else ("same" if current == want else "differs")

    def write(self, agent, path, want):
        info = self.info(agent)
        if info["style"] == "file":
            if want is not None:
                _write_atomic(path, json.dumps(want, indent=2) + "\n")
            elif path.is_file():
                path.unlink()
            return
        data = read_json_config(path)
        if info["style"] == "named":
            if want is None:
                data.pop(HOOK_NAME, None)
            else:
                data[HOOK_NAME] = want
        else:
            data = merge_hooks(data, _is_our_hook, [] if want is None else [(info["event"], None, want)])
        write_json_config(path, data, adding=want is not None)

    def by_hand(self, agent, want):
        return f"({self.info(agent)['event']} hook)\n" + json.dumps(want, indent=2)


class TokenHooks(ConfigEntry):
    """token-optimizer's hooks (a read guard and a usage import), merged into a nested hooks file."""
    key = "token_hooks"
    title = f"Token hooks ({TOKEN_SKILL}: read guard for big files, usage import at session end)"
    thing, tag, label = "the token hooks", "token hooks", f"the {TOKEN_SKILL} hooks"

    def path(self, agent, use_global, project):
        info = self.info(agent)
        if not info:
            return None
        if not use_global:
            return project / info["project"] if info.get("project") else None
        return _expand(info["global"])

    def wanted(self, agent, use_global, project, names):
        folder = next((f for f in reads(agent, use_global, project) if (f / TOKEN_SKILL / "SKILL.md").is_file()),
                      own_dir(agent, use_global, project))
        if folder is None or (names is not None and TOKEN_SKILL not in names
                              and not (folder / TOKEN_SKILL / "SKILL.md").is_file()):
            return None
        return token_handlers(self.info(agent), folder / TOKEN_SKILL)

    def state(self, agent, path, want):
        ours = hooks_matching(read_json_config(path), _is_token_hook)
        if not ours:
            return "missing"
        if want is None:
            return "present"
        def key(x):
            return json.dumps(x, sort_keys=True)
        return "same" if sorted(map(key, ours)) == sorted(map(key, want)) else "differs"

    def write(self, agent, path, want):
        write_json_config(path, merge_hooks(read_json_config(path), _is_token_hook, want or []),
                          adding=want is not None)

    def by_hand(self, agent, want):
        return "\n".join(f"{e}" + (f" (matcher {m})" if m else "") + f": {h['command']}" for e, m, h in want)


PROMPT_HOOK = PromptHook()
TOKEN_HOOKS = TokenHooks()


def check_server(timeout: int = 60) -> str:
    """Start the snapshot's server with --check. Returns its one-line summary or an error."""
    import subprocess
    entry = server_entry()
    env = dict(os.environ, **entry["env"])
    try:
        out = subprocess.run([entry["command"]] + entry["args"] + ["--check"], env=env, timeout=timeout,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    except (OSError, subprocess.SubprocessError) as exc:
        return f"FAILED: {exc}"
    msg = (out.stderr or out.stdout).strip().splitlines()
    return ("ok: " if out.returncode == 0 else "FAILED: ") + (msg[-1] if msg else f"exit {out.returncode}")


# ============================================================================ other MCP servers
# --add-mcp writes any stdio MCP server into every chosen agent's config, with the same merging and
# backups as the skill-hub entry. Presets are well-known servers from their maintainers' docs; any
# other server works with --mcp-command. Secrets: --mcp-env NAME copies the value from your environment.
MCP_PRESETS = {
    "filesystem": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem"],
                   "needs_args": "the folders it may read and write (--mcp-arg <folder>, repeatable)",
                   "description": "Read, write and search files in the folders you allow",
                   "docs": "https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem"},
    "memory": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory"],
               "description": "Persistent knowledge-graph memory across sessions",
               "docs": "https://github.com/modelcontextprotocol/servers/tree/main/src/memory"},
    "sequential-thinking": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"],
                            "description": "Step-by-step problem solving with revisable thoughts",
                            "docs": "https://github.com/modelcontextprotocol/servers/tree/main/src/sequentialthinking"},
    "fetch": {"command": "uvx", "args": ["mcp-server-fetch"],
              "description": "Fetch web pages and convert them to markdown",
              "docs": "https://github.com/modelcontextprotocol/servers/tree/main/src/fetch"},
    "git": {"command": "uvx", "args": ["mcp-server-git"],
            "description": "Read, search and change local git repositories",
            "docs": "https://github.com/modelcontextprotocol/servers/tree/main/src/git"},
    "time": {"command": "uvx", "args": ["mcp-server-time"],
             "description": "Current time and time-zone conversion",
             "docs": "https://github.com/modelcontextprotocol/servers/tree/main/src/time"},
    "playwright": {"command": "npx", "args": ["-y", "@playwright/mcp@latest"],
                   "description": "Drive a browser: open pages, click, fill forms, take snapshots",
                   "docs": "https://github.com/microsoft/playwright-mcp"},
    "github": {"command": "docker",
               "args": ["run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN", "ghcr.io/github/github-mcp-server"],
               "env": ["GITHUB_PERSONAL_ACCESS_TOKEN"],
               "description": "GitHub issues, pull requests, code search and repos (needs Docker and a token)",
               "docs": "https://github.com/github/github-mcp-server"},
    "everything": {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-everything"],
                   "description": "Reference server exposing every MCP feature, for testing clients",
                   "docs": "https://github.com/modelcontextprotocol/servers/tree/main/src/everything"},
}
SERVER_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
RUNTIME_HINTS = {"npx": "Node.js (https://nodejs.org)", "uvx": "uv (https://docs.astral.sh/uv/)",
                 "docker": "Docker (https://docs.docker.com/get-docker/)"}


class McpError(Exception):
    """A server definition that cannot be written (bad name, missing argument or secret)."""


def _split_command(cmd: str) -> list:
    import shlex
    if os.name == "nt":                       # keep backslashes in Windows paths; drop wrapping quotes
        return [p[1:-1] if len(p) > 1 and p[0] == p[-1] and p[0] in "\"'" else p for p in shlex.split(cmd, posix=False)]
    return shlex.split(cmd)


def build_server(name: str, command: str | None = None, extra_args: list | None = None,
                 env_pairs: list | None = None, environ: dict | None = None) -> tuple:
    """(entry, notes) for a preset or a custom command. Raises McpError when something required is missing."""
    environ = os.environ if environ is None else environ
    if not SERVER_NAME_RE.match(name or ""):
        raise McpError(f"server name {name!r} must be letters, digits, '-' or '_' (max 64)")
    if name == MCP_NAME:
        raise McpError("the skill-hub server is managed with --mcp (or --setup)")
    preset = MCP_PRESETS.get(name) if not command else None
    if preset is None and not command:
        raise McpError(f"{name!r} is not a preset. Pass --mcp-command \"<command> <args>\" "
                       f"(presets: {', '.join(MCP_PRESETS)})")
    parts = _split_command(command) if command else [preset["command"]] + list(preset["args"])
    if not parts:
        raise McpError("--mcp-command is empty")
    args = parts[1:] + list(extra_args or [])
    if preset and preset.get("needs_args") and not extra_args:
        raise McpError(f"{name} needs {preset['needs_args']}")
    env, notes = {}, []
    wanted = [(p.split("=", 1) if "=" in p else [p, None]) for p in (env_pairs or [])]
    named = {k for k, _ in wanted}
    wanted += [[k, None] for k in (preset or {}).get("env", []) if k not in named]
    for key, value in wanted:
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", key):
            raise McpError(f"bad environment variable name {key!r}")
        if value is None:
            value = environ.get(key)
            if not value:
                raise McpError(f"{name} needs {key}. Set it in your environment first (it is copied from "
                               f"there, so it stays out of your shell history), or pass --mcp-env {key}=<value>")
        env[key] = value
    exe = parts[0]
    found = shutil.which(exe)
    if not found:
        notes.append(f"'{exe}' is not on PATH yet; install {RUNTIME_HINTS.get(exe, exe)} before using this server")
    if os.name == "nt" and found and found.lower().endswith((".cmd", ".bat")):
        args, exe = ["/c", exe] + args, "cmd"     # agents start servers without a shell; .cmd needs cmd /c
    entry = {"command": exe, "args": args}
    if env:
        entry["env"] = env
        notes.append("secrets are written into the agents' config files: keep those files private")
    return entry, notes


def find_probe(root: Path):
    """The mcp_probe module from the mcp-server-builder skill, or None."""
    import importlib.util
    path = skill_index(root).get("mcp-server-builder")
    script = path / "scripts" / "mcp_probe.py" if path else None
    if not script or not script.is_file():
        return None
    spec = importlib.util.spec_from_file_location("skillhub_mcp_probe", str(script))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_server(root: Path, entry: dict, timeout: float = 120) -> tuple:
    """(ok, summary): start the server, handshake, list tools. Uses mcp-server-builder's probe."""
    probe = find_probe(root)
    if probe is None:
        return False, "the mcp-server-builder skill (with its probe) is not in this hub"
    saved = dict(os.environ)
    os.environ.update(entry.get("env") or {})
    try:
        report = probe.run_probe([entry["command"]] + entry["args"], timeout=timeout)
    except probe.ProbeError as exc:
        return False, str(exc).splitlines()[0]
    finally:
        os.environ.clear()
        os.environ.update(saved)
    errors = [m for lv, m in report["findings"] if lv == "ERROR"]
    tools = [t.get("name") for t in report.get("tools", []) if isinstance(t, dict)]
    summary = f"{(report.get('server') or {}).get('name', '?')}: {len(tools)} tool(s)" + \
              (f" ({', '.join(tools[:6])}{', ...' if len(tools) > 6 else ''})" if tools else "")
    return not errors, summary + ("; " + "; ".join(errors[:3]) if errors else "")


def manage_server(root: Path, name: str, agents: list, use_global: bool, project: Path, entry: dict | None,
                  yes: bool = False, dry: bool = False, test: bool = False) -> int:
    """Add/update (entry) or remove (entry=None) one server for the agents. Returns config files changed."""
    server = McpServer(name, entry)
    rows = server.plan(agents, use_global, project, removing=entry is None)
    work = server.show(rows)
    if not work:
        print("\nNothing to change." if entry is not None else f"\n{name} is not set up for these agents.")
        return 0
    if test and entry is not None:
        print(f"\nTesting {name} (starts it, runs the MCP handshake, lists its tools) ...")
        ok, summary = test_server(root, entry)
        print(("  ok: " if ok else "  FAILED: ") + summary)
        if not ok:
            print("Nothing was changed. Fix the server, or run without --mcp-test to add it anyway.")
            return 0
    if not dry and not yes and not yes_no("\nGo ahead?", True):
        print("Cancelled. Nothing was changed.")
        return 0
    print()
    n = server.apply(rows, dry)
    print(f"\n{'Would change' if dry else 'Changed'} {n} MCP config file(s)."
          + ("" if dry else " Restart or reload your agents to pick it up."))
    return n


def print_servers(agents: list, project: Path) -> None:
    """Every MCP server configured for the agents, user-level and for this project, then the presets."""
    for use_global, label in ((True, "user-level"), (False, f"project {fmt(project)}")):
        print(f"\nMCP servers, {label}:")
        seen = False
        for a in agents:
            path = mcp_config_path(a, use_global, project)
            if path is None:
                continue
            names = configured_servers(path, mcp_info(a))
            if names:
                seen = True
                print(f"  {AGENTS[a]['name']:<26} {', '.join(names)}   ({fmt(path)})")
        if not seen:
            print("  (none)")
    print("\nPresets for --add-mcp <name>:")
    for k, p in MCP_PRESETS.items():
        extra = "  [needs " + ", ".join(p["env"]) + "]" if p.get("env") else ""
        extra += "  [needs --mcp-arg]" if p.get("needs_args") else ""
        print(f"  {k:<20} {p['description']}{extra}")
    print('  any other:          --add-mcp <name> --mcp-command "<command> <args>"')


# ============================================================================ prompting
_TTY = None


def _console():
    """Read answers from the terminal even when the script itself arrived on stdin (curl | python)."""
    global _TTY
    if _TTY is None:
        script = globals().get("__file__")
        script_on_stdin = not script or script == "<stdin>"
        if sys.stdin is not None and (sys.stdin.isatty() or not script_on_stdin):
            _TTY = sys.stdin                   # a terminal, or answers piped into a script file
        else:
            try:
                _TTY = open("CONIN$" if os.name == "nt" else "/dev/tty", encoding="utf-8")
            except OSError:
                _TTY = False
    return _TTY


def ask(prompt: str, default: str = "") -> str:
    con = _console()
    if not con:
        sys.exit("No terminal available for questions. Re-run with options instead, e.g.\n"
                 "  --agent detected --plugin git-skills --global --yes")
    sys.stdout.write(prompt)
    sys.stdout.flush()
    line = con.readline()
    if not line:
        print("\nCancelled. Nothing was changed.")
        sys.exit(EXIT_CANCELLED)
    if not con.isatty():                       # answers were piped in: echo them so the log reads well
        print(line.strip())
    return line.strip() or default


def yes_no(prompt: str, default: bool = False) -> bool:
    ans = ask(f"{prompt} [{'Y/n' if default else 'y/N'}] ", "y" if default else "n").lower()
    return ans in ("y", "yes")


def pick(prompt: str, options: list, all_keys: list | None = None, all_label: str = "all") -> list:
    """options: [(key, label)]. Accepts a (= all_keys), n/none, numbers, ranges (1-3) or keys.
    all_keys=None disables the 'a' shortcut. Returns the chosen keys."""
    for i, (_, label) in enumerate(options, 1):
        print("  " + paint(f"{i:>2})", "bold", "cyan") + f" {label}")
    hint = f"a = {all_label}, " if all_keys else ""
    hint += "numbers like 1,3 or 2-4, n = none"
    while True:
        ans = ask(f"{prompt} ({hint}): ").strip().lower()
        if ans in ("n", "none", "q", "quit"):
            return []
        if all_keys and ans in ("a", "all", "y", "yes"):
            return list(all_keys)
        keys, ok = [], True
        for part in ans.replace(" ", ",").split(","):
            if not part:
                continue
            try:
                if "-" in part and part.replace("-", "").isdigit():
                    lo, hi = (int(x) for x in part.split("-", 1))
                    keys += [options[i - 1][0] for i in range(lo, hi + 1)]
                elif part.isdigit():
                    keys.append(options[int(part) - 1][0])
                elif part in {k for k, _ in options}:
                    keys.append(part)
                else:
                    ok = False
            except (IndexError, ValueError):
                ok = False
        if ok and keys:
            return list(dict.fromkeys(keys))
        print("  Didn't understand that. Try again.")


# What the hub offers, in the words of someone choosing. Every plugin is in one theme (checked by a test).
OFFERS = (
    ("Plan and build with AI", "clarify an idea, write a spec, build in tested steps, review, ship",
     ("core-skills", "spec-driven-tools")),
    ("Testing", "Playwright, Cypress, pytest, JUnit, Robot Framework, Kotlin, REST APIs",
     ("playwright-tools", "cypress-tools", "pytest-tools", "junit-tools", "robotframework-tools", "testing-tools",
      "api-testing-tools")),
    ("Android and automotive", "Android and car (AAOS) apps and tests, Android CLI, adb, Gradle, AOSP",
     ("android-app-tools", "android-automation", "adb-tools", "gradle-tools", "uiautomator-tools", "aosp-tools")),
    ("Code quality and security", "linting, upgrades, design, databases, accessibility, secrets, LLM security",
     ("code-quality-tools", "software-design-tools", "security-tools", "repo-tools", "database-tools",
      "web-tools")),
    ("Git, CI and delivery", "everyday Git to recovery, GitHub Actions, GitLab pipelines, Docker",
     ("git-skills", "git-getting-started", "git-branching", "git-collaboration", "git-power-tools",
      "git-customization", "git-internals", "git-integrations", "git-reference", "gitlab-ci-tools", "delivery-tools")),
    ("AI agents and token cost", "MCP servers, prompts, evals, RAG, long sessions, smaller context",
     ("ai-agent-tools", "ai-efficiency-tools", "context-management-tools", "hub-tools")),
    ("Productivity", "meetings, status, planning, estimates, decisions, incidents, research, messages, CSV",
     ("productivity-tools",)),
    ("Documents, media and learning", "CVs and docs, images, videos, lectures, PowerShell",
     ("writing-tools", "image-tools", "video-tools", "youtube-tools", "learning-tools", "shell-tools")),
)


def offers(root: Path) -> list:
    """[(title, one line, skill names)] for the themes this hub has skills for."""
    plugins, out = load_plugins(root), []
    for title, line, names in OFFERS:
        names = [n for n in names if n in plugins]
        if names:
            out.append((title, line, resolve(root, names, [])))
    return out


def browse_offers(root: Path) -> None:
    """Show what is in the hub, theme by theme. Changes nothing."""
    try:
        catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
        about = {s["name"]: s["description"] for s in catalog["skills"]}
    except (OSError, ValueError, KeyError):
        about = {}
    themes = offers(root)
    while True:
        print("\n" + paint("What skill-hub offers", "bold") + f"   ({len(all_skills(root))} skills)")
        for i, (title, line, skills) in enumerate(themes, 1):
            print(f"  {paint(f'{i:>2}', 'bold', 'cyan')}  {paint(f'{title:<30}', 'bold')} {len(skills):>3} skills  "
                  + paint(line, "dim"))
        ans = ask("Number to see its skills (Enter = back to the menu): ").strip()
        if not ans:
            return
        if not ans.isdigit() or not 1 <= int(ans) <= len(themes):
            print("  Please type one of the numbers above.")
            continue
        title, _, skills = themes[int(ans) - 1]
        width = max(40, shutil.get_terminal_size((100, 24)).columns - 6)
        print("\n" + paint(title, "bold", "cyan"))
        for s in skills:
            print("  " + paint(s, "bold"))
            text = about.get(s, "").split(" Use when")[0]
            if text:
                print("      " + paint(textwrap.shorten(text, width, placeholder=" ..."), "dim"))


def project_menu(root: Path, args, agents: list, project: Path) -> int:
    """Menu entry: set up one project, the way --init does."""
    why = not_a_project(project)
    while why:
        print(f"  {why}.")
        answer = ask("Path to your project folder (Enter = stop): ").strip().strip('"')
        if not answer:
            print("Nothing was changed.")
            return EXIT_OK
        project = Path(answer).expanduser().resolve()
        why = not_a_project(project)
    current = read_project_file(project) or {}
    if current.get("hub", REPO) != REPO:
        fail(f"{PROJECT_FILE} uses the hub {current['hub']!r}. If you trust it, run: install.py --init --repo "
             f"{current['hub']}", EXIT_USAGE)
    here = (clone_ref(root) or args.ref) if root == find_local_root() else args.ref
    ref = current.get("ref") or here
    return init_project(root if ref == here else download_hub(ref), agents, project, ref, [], [])


def guided(root: Path, args) -> int:
    """The interactive menu. Returns the exit code (EXIT_*)."""
    print("\n" + paint("  skill-hub  ", "bold", "cyan") + paint("the right few skills for your AI coding tools", "bold"))
    print(paint("  A skill is a set of instructions your AI tool follows for one kind of task. It is loaded only when "
                "it fits.", "dim"))
    found = detect_agents()
    agents = with_shared(list(found))
    project = (args.project or Path.cwd()).expanduser().resolve()
    print("\n" + paint("Your AI tools", "bold"))
    for k in found:
        print("  " + paint("[x]", "green") + f" {AGENTS[k]['name']}")
    if not found:
        print("  " + paint("none found yet", "yellow"))
    print("  " + paint("[x]", "green") + " Any other tool that reads the shared .agents/skills folder")
    choices = (
        ("One-time setup for me", f"{len(core_skills(root))} core skills in every project, and a search over all "
                                  f"{len(all_skills(root))}   [default]"),
        ("Set up a project", "skills that fit its code, shared with the team"),
        ("See what skill-hub offers", "browse the skills; changes nothing"),
        ("Choose skills myself", "install or update"),
        ("Update or remove skills", "the ones already installed"),
        ("MCP servers", "add or remove, in every tool at once"),
        ("Check my setup", "what is installed, and is it healthy"),
        ("Remove everything", "all that skill-hub set up"),
    )
    while True:
        print("\n" + paint("What would you like to do?", "bold"))
        for i, (title, line) in enumerate(choices, 1):
            print(f"  {paint(str(i), 'bold', 'cyan')}  {paint(f'{title:<27}', 'bold')} {paint(line, 'dim')}")
        choice = ask(f"Your choice [1-{len(choices)}, q = quit]: ", "1").strip().lower()
        if choice in ("q", "quit"):
            print("Nothing was changed.")
            return EXIT_CANCELLED
        if choice == "3":
            browse_offers(root)
        elif choice in [str(i) for i in range(1, len(choices) + 1)]:
            break
        else:
            print("  Please type one of the numbers above.")
    if choice in ("1", "8"):
        agents = [a for a in agents if AGENTS[a]["global"]]
        names = default_set(root, agents, True, project) if choice == "1" else all_skills(root) + sorted(renamed_skills(root))
        if choice == "1":
            print("\nThis sets up your own user account, once. Nothing goes into your projects.")
        code = execute(root, agents, names, True, project, mcp=True, remove=choice == "8",
                       uninstall=choice == "8", tidy=True, hook=True, offer_update=True)
        con = _console()
        if choice == "1" and code == EXIT_OK and con and con.isatty() and not not_a_project(project, True) and yes_no(
                f"\nAlso set up the project in {project}?", False):
            return project_menu(root, args, agents, project)
        return code
    if choice == "2":
        return project_menu(root, args, agents, project)
    if choice == "7":
        return EXIT_ERROR if doctor(root, list(found) or [k for k in AGENTS if k != "universal"], project) else EXIT_OK

    print("\nWhich agents?")
    opts = [(k, AGENTS[k]["name"] + ("" if k in found else "   (not detected)"))
            for k in list(found) + [k for k in AGENTS if k not in found]]
    agents = pick("Your choice", opts, all_keys=list(found), all_label=f"all {len(found)} detected")
    if not agents:
        print("No agents chosen. Nothing was changed.")
        return EXIT_OK
    use_global, agents = ask_where(agents, project)
    if not agents:
        print("None of these agents has a user-level folder. Nothing was changed.")
        return EXIT_OK
    if choice == "5":
        return manage_installed(root, agents, use_global, project)
    if choice == "6":
        return manage_mcp(root, agents, use_global, project)

    names, update = choose_skills(root, agents, use_global, project)
    print("\nAlso set up the skill-hub MCP server? It lets the agents search the whole hub and load any skill\n"
          "on demand, even ones you did not install.")
    mcp = yes_no("Set up the MCP server?", True)
    hook = False
    if any(hook_info(a) for a in agents) and all(n in names for n in HOOK_NEEDS):
        print(f"\nAlso route every prompt to skills automatically? A prompt hook runs {HOOK_SKILL} on each\n"
              "prompt and tells the agent which skills fit and what can run in parallel.")
        hook = yes_no("Set up the prompt hook?", True)
    if not names and not mcp and not hook:
        print("Nothing chosen. Nothing was changed.")
        return EXIT_OK
    return execute(root, agents, names, use_global, project, mcp=mcp, force=update, ask_options=True, hook=hook)


def ask_where(agents: list, project: Path) -> tuple:
    """Ask user-level or this project. Returns (use_global, the agents that can be set up there)."""
    print("\nWhere?\n   1) For me, in every project (user-level)  [default]\n"
          "   2) Only this project: " + str(project))
    use_global = ask("Your choice [1/2]: ", "1").strip() != "2"
    if use_global:
        nohome = [k for k in agents if not AGENTS[k]["global"]]
        if nohome:
            print("  Skipping (no user-level folder): " + ", ".join(AGENTS[k]["name"] for k in nohome))
            agents = [a for a in agents if a not in nohome]
    return use_global, agents


MARKS = {"installed": "[x]", "update": "[!]", None: "[ ]"}
MARKS_KEY = "[x] installed  [!] update available  [ ] not installed"


def skill_states(root: Path, agents: list, use_global: bool, project: Path) -> dict:
    """{skill: 'installed' or 'update'} for every hub skill in a folder these agents read.
    'update' means at least one copy differs from the hub (an older hub version, or edited locally)."""
    folders = list(dict.fromkeys(f for a in agents for f in reads(a, use_global, project)))
    states = {}
    for s in all_skills(root):
        copies = [f / s for f in folders if (f / s / "SKILL.md").is_file()]
        if copies:
            src = skill_src(root, s)
            states[s] = "installed" if all(same_skill(src, c) for c in copies) else "update"
    return states


def _tally(names: list, states: dict) -> str:
    have = [s for s in names if s in states]
    if not have:
        return ""
    upd = sum(states[s] == "update" for s in have)
    return f"{len(have)} installed" + (f", {upd} to update" if upd else "")


def choose_skills(root: Path, agents: list, use_global: bool, project: Path) -> tuple:
    """Ask which skills: everything, whole plugins, the ones with an update, or single skills found by name.
    Returns (skill names with their requirements, True if the user asked for updates)."""
    every, plugins = all_skills(root), load_plugins(root)
    states = skill_states(root, agents, use_global, project)
    upd = [s for s in every if states.get(s) == "update"]
    print(f"\nWhich skills? ({len(every)} available; {_tally(every, states) or 'none installed here yet'})")
    opts = [("__all__", f"Everything ({len(every)} skills)"),
            ("__one__", "Pick single skills (search by name)")]
    if upd:
        opts.append(("__upd__", f"Only the {len(upd)} installed skill(s) with an update"))
    w = max((len(p) for p in plugins), default=0)
    opts += [(p, f"{p:<{w}} {len(v['skills']):>3} skills  {_tally(v['skills'], states):<24} {v['description'][:45]}")
             for p, v in plugins.items()]
    chosen = pick("Your choice", opts, all_keys=["__all__"], all_label="everything")
    if "__all__" in chosen:
        return every, False
    names = list(upd) if "__upd__" in chosen else []
    names += resolve(root, [c for c in chosen if not c.startswith("__")], [])
    if "__one__" in chosen:
        names += pick_single_skills(every, states)
    names = list(dict.fromkeys(names))
    return (with_requirements(root, names) if names else []), "__upd__" in chosen


def pick_single_skills(every: list, states: dict) -> list:
    """Search skills by a word in the name and pick from the matches, each marked with its install state."""
    while True:
        word = ask("\nSearch skills (a word from the name; Enter = list all): ").strip().lower()
        hits = [s for s in every if word in s.lower()]
        if not hits:
            print("  No skill name contains that. Try another word.")
            continue
        print(f"  {MARKS_KEY}")
        chosen = pick("Your choice", [(s, f"{MARKS[states.get(s)]} {s}") for s in hits],
                      all_keys=hits, all_label=f"all {len(hits)} shown")
        if chosen or not yes_no("Nothing chosen. Search again?", True):
            return chosen


def manage_installed(root: Path, agents: list, use_global: bool, project: Path) -> int:
    """List the hub skills installed for these agents, then update or remove the ones the user picks."""
    states = skill_states(root, agents, use_global, project)
    if not states:
        print("\nNo hub skills are installed here yet. Choose option 4 to install some.")
        return EXIT_OK
    names = sorted(states)
    upd = [s for s in names if states[s] == "update"]
    print(f"\nInstalled hub skills: {len(names)}, {len(upd)} with an update.   {MARKS_KEY}")
    opts = ([("__upd__", f"All {len(upd)} with an update")] if upd else []) + \
           [(s, f"{MARKS[states[s]]} {s}") for s in names]
    chosen = pick("Which ones", opts, all_keys=names, all_label=f"all {len(names)} installed")
    chosen = list(dict.fromkeys((upd if "__upd__" in chosen else []) + [c for c in chosen if c != "__upd__"]))
    if not chosen:
        print("Nothing chosen. Nothing was changed.")
        return EXIT_OK
    print(f"\nWhat should happen to these {len(chosen)} skill(s)?\n"
          "   1) Update them to the hub version  [default]\n   2) Remove them")
    if ask("Your choice [1/2]: ", "1").strip() == "2":
        return execute(root, agents, chosen, use_global, project, remove=True,
                       hook=any(s in chosen for s in HOOK_NEEDS), token_hook=TOKEN_SKILL in chosen)
    return update_skills(root, agents, chosen, use_global, project)


def update_skills(root: Path, agents: list, names: list, use_global: bool, project: Path,
                  yes: bool = False, dry: bool = False) -> int:
    """Replace the installed copies of `names` that differ from the hub. Never installs new copies."""
    ATTENTION.clear()
    folders = list(dict.fromkeys(f for a in agents for f in reads(a, use_global, project)))
    stale = [(f, s) for f in folders for s in names
             if (f / s / "SKILL.md").is_file() and not same_skill(skill_src(root, s), f / s)]
    if not stale:
        print("\nAll of them are already up to date. Nothing to change.")
        return EXIT_OK
    per_folder: dict = {}
    for f, s in stale:
        per_folder.setdefault(f, []).append(s)
    print("\nPlan (local edits in these copies are replaced):")
    for f, skills in per_folder.items():
        print(f"  ~ update {len(skills):>3} skill(s) in {fmt(f)}" + (f": {', '.join(skills)}" if VERBOSE else ""))
    if not dry and not yes and not yes_no("\nGo ahead?", True):
        print("Cancelled. Nothing was changed.")
        return EXIT_CANCELLED
    if not dry:
        for f, s in stale:
            copy_skill(root, s, f)
    return summary(f"{'would update' if dry else 'updated'} {len(stale)} skill folder(s).", dry)


def configured_by_agent(agents: list, use_global: bool, project: Path) -> dict:
    """{server name: [agent, ...]} for the MCP servers already in these agents' config files."""
    out: dict = {}
    for a in agents:
        path = mcp_config_path(a, use_global, project)
        if path is not None:
            for n in configured_servers(path, mcp_info(a)):
                out.setdefault(n, []).append(a)
    return out


def manage_mcp(root: Path, agents: list, use_global: bool, project: Path) -> int:
    """List the skill-hub server, the presets and the servers already configured; add or remove the picked ones."""
    have = configured_by_agent(agents, use_global, project)
    names = list(dict.fromkeys([MCP_NAME, *MCP_PRESETS, *sorted(have)]))

    def label(n: str) -> str:
        state = f"[x] in {len(have[n])}/{len(agents)} agent(s)" if n in have else "[ ] not set up"
        desc = ("search and load any hub skill on demand" if n == MCP_NAME
                else MCP_PRESETS[n]["description"] if n in MCP_PRESETS else "your own server")
        return f"{n:<20} {state:<24} {desc}"

    print(f"\nMCP servers for {', '.join(AGENTS[a]['name'] for a in agents)}:")
    chosen = pick("Which servers", [(n, label(n)) for n in names], all_keys=names, all_label="all")
    if not chosen:
        print("Nothing chosen. Nothing was changed.")
        return EXIT_OK
    print("\nWhat should happen to them?\n   1) Add them, or bring them up to date  [default]\n   2) Remove them")
    removing = ask("Your choice [1/2]: ", "1").strip() == "2"
    if removing:
        skipped = [n for n in chosen if n not in have]
        chosen = [n for n in chosen if n in have]
        if skipped:
            print("  Not set up, so nothing to remove: " + ", ".join(skipped))
    code = EXIT_OK
    for n in chosen:
        print(f"\n== {n}")
        if n == MCP_NAME:
            code = max(code, execute(root, agents, [], use_global, project, mcp=True, remove=removing))
            continue
        if removing:
            manage_server(root, n, agents, use_global, project, None)
            continue
        if n not in MCP_PRESETS:
            print(f"  {n} is your own server. Change it with:  --add-mcp {n} --mcp-command \"<command> <args>\"")
            continue
        extra = []
        if MCP_PRESETS[n].get("needs_args"):
            raw = ask(f"  {n} needs {MCP_PRESETS[n]['needs_args'].split(' (')[0]}.\n"
                      "  Enter them separated by commas (Enter = skip this server): ")
            extra = [x.strip() for x in raw.split(",") if x.strip()]
            if not extra:
                print("  Skipped.")
                continue
        try:
            entry, notes = build_server(n, None, extra)
        except McpError as exc:
            print(f"  Skipped: {exc}")
            continue
        for note in notes:
            print(f"  note: {note}")
        manage_server(root, n, agents, use_global, project, entry)
    return code


def doctor(root: Path, agents: list, project: Path) -> int:
    """Report skills and MCP setup per agent, user-level and for this project. Returns problems found."""
    problems = 0
    known = set(all_skills(root))
    print(f"\nskill-hub {hub_version(root) or '(unknown version)'}: {len(known)} skills, Python {sys.version.split()[0]}")
    snap = snapshot_state(root)
    print(f"Hub copy for the MCP server: {fmt(snapshot_dir())}  ({snap})")
    if snap != "missing":
        result = check_server()
        print(f"MCP server self-check: {result}")
        problems += result.startswith("FAILED")
    server = McpServer(MCP_NAME, server_entry())
    stale_total, mcp_bad = set(), 0
    user_skills, user_mcp = {}, {}              # per agent, from the user-level pass, to explain project rows
    for use_global, label in ((True, "user-level (applies to every project)"),
                              (False, f"project {fmt(project)} (only this folder; optional)")):
        print(f"\n{label}:")
        for a in agents:
            folders = reads(a, use_global, project) if (AGENTS[a]["global"] or not use_global) else []
            pairs = [(f, s) for f in folders for s in known if (f / s / "SKILL.md").is_file()]
            names = {s for _, s in pairs}
            stale = {s for f, s in pairs if not same_skill(skill_src(root, s), f / s)}
            st = server.check(a, use_global, project)
            if st is None:
                mcp = "no known MCP config"
            else:
                mcp = {"same": "set up", "missing": "not set up", "differs": "set up, but out of date"}.get(st, st)
                mcp_bad += st == "differs" or st.startswith("unreadable")
            skills = f"{len(names)}" + (f" ({len(stale)} differ from the hub)" if stale else "")
            stale_total |= stale
            if use_global:
                user_skills[a], user_mcp[a] = len(names), mcp == "set up"
            else:
                if not names and user_skills.get(a):
                    skills = "0 (user-level covers it)"
                if mcp == "not set up" and user_mcp.get(a):
                    mcp = "not needed (user-level covers it)"
            hook_txt, st = "", PROMPT_HOOK.check(a, use_global, project)
            if st is not None:
                hook_txt = "  hook: " + {"same": "set up", "missing": "off",
                                         "differs": "set up, but out of date"}.get(st, st)
            print(f"  {AGENTS[a]['name']:<26} skills: {skills:<29} MCP: {mcp}{hook_txt}")
    if stale_total:
        print(f"\nSkills that differ from the hub (an older hub version, or edited locally): "
              f"{', '.join(sorted(stale_total))}.\n"
              "  Fix: python install.py --setup --update   (replaces them with the hub version; asks first)")
    if mcp_bad:
        print("\nAn MCP entry is out of date or unreadable.\n  Fix: python install.py --setup")
    problems += len(stale_total) + mcp_bad
    print("\nAll good." if not problems else f"\n{problems} thing(s) to fix (see above).")
    return problems


_LICENSE = re.compile(r"^license:[ \t]*[\"']?([^\"'\r\n]*)", re.M)


def license_note(root: Path, names: list) -> str:
    """A one-line notice when some of `names` are under a non-commercial license ('' when none are)."""
    nc = {}                                   # skill -> its license text
    for s in names:
        try:
            m = _LICENSE.search((skill_src(root, s) / "SKILL.md").read_text(encoding="utf-8")[:2000])
        except OSError:
            continue
        if m and re.search(r"-NC\b|non-?commercial", m.group(1), re.I):
            nc[s] = m.group(1)
    if not nc:
        return ""
    lic = re.search(r"CC BY-NC[\w-]*(?: \d\.\d)?", next(iter(nc.values())))
    which = "git-* skills" if all(s.startswith("git-") for s in nc) else "skills"
    return (f"  note: {len(nc)} {which} are licensed {lic.group(0) if lic else 'for non-commercial use'} "
            "(non-commercial use only). For work use, choose plugins with --plugin instead of everything.")


def load_router(root: Path):
    """The hub's skill-router module, which knows how to read a project's stack; None if this hub has none."""
    path = skill_index(root).get("skill-router")
    path = path / "scripts" / "route.py" if path else None
    if not path or not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("skillhub_install_router", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module if hasattr(module, "detect_stack") else None


def suggest_skills(root: Path, project: Path) -> tuple:
    """(detected stack names, suggested skills) for a project: the base set plus one skill per stack in turn."""
    known, router = set(all_skills(root)), load_router(root)
    names = [s for s in INIT_BASE if s in known]
    if router is None:
        return [], names
    stacks = router.load_stacks()
    found = [s for s in stacks["stacks"] if s in router.detect_stack(project, stacks)]
    specific = [s for s in found if s in router.FRAMEWORKS] + [s for s in found if s not in router.FRAMEWORKS]
    lists = [[k for k in stacks["stacks"][s].get("skills", []) if k in known] for s in specific]
    for turn in range(max((len(x) for x in lists), default=0)):
        for skills in lists:
            if turn < len(skills) and skills[turn] not in names and len(names) < INIT_MAX:
                names.append(skills[turn])
    return found, names


def read_project_file(project: Path) -> dict | None:
    """skill-hub.json of a project, checked; None if there is none. Stops with a message if it is damaged."""
    path = project / PROJECT_FILE
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        skills = data["skills"]
        if not isinstance(skills, list) or not all(isinstance(s, str) for s in skills):
            raise ValueError("'skills' must be a list of names")
        ref = data.get("ref", "")
        if not isinstance(ref, str) or not re.fullmatch(r"[\w./-]*", ref) or ".." in ref:
            raise ValueError("'ref' must be a branch or tag name")
        if not isinstance(data.get("content", {}), dict):
            raise ValueError("'content' must list a fingerprint per skill")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        fail(f"{fmt(path)} cannot be used: {exc}", EXIT_USAGE)
    return data


def init_project(root: Path, agents: list, project: Path, ref: str, plugins_arg: list, skills_arg: list,
                 yes: bool = False, dry: bool = False, update: bool = False, restore: bool = False) -> int:
    """Install the project's agreed skills, or suggest and record a set when it has none. Returns the exit code.

    skill-hub.json records the hub version and a fingerprint per skill, so everyone gets the same content.
    restore: put back installed copies that were edited. update: move the project to the version in `root`."""
    current = read_project_file(project)
    if current is not None:
        print(f"\n{PROJECT_FILE} lists {len(current['skills'])} skill(s) for this project.")
        names = resolve(root, [], current["skills"])
    else:
        found, names = suggest_skills(root, project)
        print("\nThis project uses: " + (", ".join(found) or "nothing this hub recognises"))
    names = with_requirements(root, list(dict.fromkeys(names + resolve(root, plugins_arg, skills_arg))))
    content = {s: fingerprint(skill_src(root, s)) for s in names}
    agreed = (current or {}).get("content", {})
    moved = [s for s in names if s in agreed and agreed[s] != content[s]]
    if moved and not update:
        fail(f"{ref} no longer has the content that {PROJECT_FILE} records for: {', '.join(moved)}.\n"
             "Nothing was changed. To move the project to the current version: install.py --init --update", EXIT_USAGE)
    print(f"Skills for this project, from {ref}:")
    for s in names:
        print(f"  - {s}" + ("  (updated)" if s in moved else ""))
    code = execute(root, agents, names, False, project, yes=yes, dry=dry, force=update or restore)
    if dry or code not in (EXIT_OK, EXIT_PARTIAL):
        return code
    wanted = dict(current or {}, hub=REPO, ref=ref, skills=names, content=content)
    if wanted != current:
        path = project / PROJECT_FILE
        path.write_text(json.dumps(wanted, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"Wrote {fmt(path)}. Commit it; teammates run `install.py --init` to get the same skills.")
        if not is_release(ref):
            print(f"  note: {ref} is not a release, so its content can change. To fix the version, use the installer of a "
                  "release, or --ref <release tag>.")
    return code


def check_project(project: Path, agents: list) -> int:
    """Compare a project's installed skills with skill-hub.json: 0 when they match, else 1. Reads only; no network.

    Without agents, a skill must be in at least one agent's project folder. With agents, each of them must see it."""
    current = read_project_file(project)
    if current is None:
        print(f"No {PROJECT_FILE} in {fmt(project)}. Create it with: install.py --init")
        return EXIT_ERROR
    agreed = current.get("content", {})
    folders = [f for f in dict.fromkeys(project / a["project"] for a in AGENTS.values()) if f.is_dir()]
    problems = []
    for s in current["skills"]:
        copies = [f / s for f in folders if (f / s / "SKILL.md").is_file()]
        if s not in agreed:
            problems.append(f"{s}: no fingerprint recorded")
        problems += [f"{s}: differs from {PROJECT_FILE}  ({fmt(c)})" for c in copies
                     if s in agreed and fingerprint(c) != agreed[s]]
        if not copies:
            problems.append(f"{s}: not installed")
        problems += [f"{s}: {AGENTS[a]['name']} cannot see it" for a in agents if copies
                     and not any((f / s / "SKILL.md").is_file() for f in reads(a, False, project))]
    if problems:
        print(f"{len(problems)} problem(s) with this project's skills:")
        for p in problems:
            print(f"  - {p}")
        print("Fix with: install.py --init (add --force to replace edited copies, --update to accept a new version)")
        return EXIT_ERROR
    print(f"OK: {len(current['skills'])} skill(s) match {PROJECT_FILE} ({current.get('ref', 'no version')}).")
    return EXIT_OK


def summary(done: str, dry: bool) -> int:
    """Print the closing lines and return the exit code: 3 if anything was left for the user to do."""
    if dry:
        print(f"\n{done}")
        if ATTENTION:
            print(f"{len(ATTENTION)} item(s) would need your attention (see the '!' lines above).")
        return EXIT_OK
    if not ATTENTION:
        print("\n" + paint("Done:", "bold", "green") + f" {done}")
        return EXIT_OK
    print("\n" + paint("Partly done:", "bold", "yellow") + f" {done}\n{len(ATTENTION)} item(s) need your attention:")
    for item in ATTENTION:
        say(f"  ! {item}")
    return EXIT_PARTIAL


def add_other_outdated(root: Path, plan: dict, names: list, folders: list) -> None:
    """Add to the plan the skills this installer put here earlier that are not in `names` and differ from the hub,
    so that setting up again refreshes everything, not only the core set."""
    known = set(all_skills(root)) - set(names)
    for f in folders:
        for s in sorted(known & set(read_manifest(f)["skills"])):
            if (f / s / "SKILL.md").is_file() and not same_skill(skill_src(root, s), f / s):
                plan["outdated"].setdefault(f, []).append(s)


def ask_update(root: Path, outdated: dict) -> bool:
    """Offer to replace installed skills that differ from the hub. Copies from another hub version are most likely
    just old (default yes); copies of this same version were edited by someone (default no)."""
    now, old, edited = hub_version(root), set(), set()
    for f, skills in outdated.items():
        ours = read_manifest(f)["skills"]
        for s in skills:
            (old if s in ours and ours[s].get("version") != now else edited).add(s)
    print()
    if old:
        print(f"From another version of skill-hub: {', '.join(sorted(old))}")
    if edited:
        print(f"Changed on this computer: {', '.join(sorted(edited))}")
    return yes_no("Update them to this version? Your own changes in them would be lost.", not edited)


def execute(root: Path, agents: list, names: list, use_global: bool, project: Path, mcp: bool = False,
            allow_install: bool = False, force: bool = False, tidy: bool = False, drop_merged: bool = False, each: bool = False,
            yes: bool = False, dry: bool = False, remove: bool = False, uninstall: bool = False,
            ask_options: bool = False, hook: bool = False, token_hook: bool = False,
            offer_update: bool = False) -> int:
    """Plan everything (skills + MCP server + prompt hook + token hooks), show it, confirm once, then apply.
    Returns the exit code (EXIT_*)."""
    ATTENTION.clear()                            # one run's items only (tests and importers call this repeatedly)
    if remove:
        return remove_all(names, agents, use_global, project, mcp, uninstall, yes, dry, hook=hook,
                          token_hook=token_hook)
    plan = make_plan(root, names, agents, use_global, project, each=each) if names else None
    skill_work, old_copies, drop_old = 0, [], False
    if plan:
        if offer_update:
            add_other_outdated(root, plan, names,
                               list(dict.fromkeys(f for a in agents for f in reads(a, use_global, project))))
        show_plan(plan, agents)
        note = license_note(root, list(dict.fromkeys(s for skills in plan["install"].values() for s in skills)))
        if note:
            print(note)
        if ask_options:
            force = bool(plan["outdated"]) and (
                force or yes_no("\nReplace the skills that differ with the hub version?", False))
            tidy = bool(plan["redundant"]) and yes_no("Remove the redundant identical copies?", True)
        else:
            if offer_update and plan["outdated"] and not (force or yes or dry):
                force = ask_update(root, plan["outdated"])
            elif plan["outdated"] and not force:
                print("  (use --update to replace the skills that differ)")
            if plan["redundant"] and not tidy:
                print("  (use --tidy to remove the redundant copies)")
        skill_work = len(plan["install"]) + (force and len(plan["outdated"])) + (tidy and len(plan["redundant"]))
        folders = list(dict.fromkeys(f for a in agents for f in reads(a, use_global, project)))
        old_copies = merged_away(root, folders, names)
        drop_old = tidy and (drop_merged or not yes)     # without a question, only when --tidy was typed
        if old_copies:
            print(f"  - {len(old_copies)} installed skill(s) are now part of a larger skill"
                  + (" and will be removed (local edits in them are lost)" if drop_old else "; use --tidy to remove them"))
            skill_work += len(old_copies) if drop_old else 0
    server = SkillHubServer(root, allow_install) if mcp else None
    rows = server.plan(agents, use_global, project) if server else []
    mcp_work = server.show(rows) if server else 0
    hook_rows = PROMPT_HOOK.plan(agents, use_global, project, names) if hook else []
    hook_work = PROMPT_HOOK.show(hook_rows)
    token_rows = TOKEN_HOOKS.plan(agents, use_global, project, names) if token_hook else []
    hook_work += TOKEN_HOOKS.show(token_rows)
    if not skill_work and not mcp_work and not hook_work:
        print("\nNothing to change. Everything selected is already set up.")
        return EXIT_OK
    if not dry and not yes and not yes_no("\nGo ahead?", True):
        print("Cancelled. Nothing was changed.")
        return EXIT_CANCELLED
    print()
    n = apply_plan(root, plan, force, tidy, dry) if plan else 0
    for f, s in old_copies if drop_old else []:
        if VERBOSE or dry:
            print(f"  {'would remove' if dry else 'remove'}  {s}  (now part of {renamed_skills(root)[s]})")
        if not dry and (f / s).is_dir():
            remove_tree(f / s)
            record(f, s, None)
    m = server.apply(rows, dry) if server else 0
    if hook and not dry:                         # skills are in place now: point each hook at the real copy
        hook_rows = PROMPT_HOOK.plan(agents, use_global, project, names)
    h = PROMPT_HOOK.apply(hook_rows, dry)
    if token_hook and not dry:
        token_rows = TOKEN_HOOKS.plan(agents, use_global, project, names)
    t = TOKEN_HOOKS.apply(token_rows, dry)
    hooks = (f" and {h} prompt hook(s)" if hook_rows else "") + (f", {t} token hook file(s)" if token_rows else "")
    if dry:
        return summary(f"Would write {n} skill folder(s), {m} MCP config file(s){hooks}.", True)
    code = summary(f"{n} skill folder(s), {m} MCP config file(s){hooks} written.", False)
    print("Restart or reload your agents, then just describe your task. " + paint("A good first request:", "bold")
          + "\n  " + paint("Ask me what is unclear about this feature, then write a spec.", "cyan"))
    if server and m:
        print(f"The MCP server runs with {server.entry['command']}; if you remove or upgrade that Python, "
              "run --setup again.")
    if mcp:
        print("Check the setup any time with:  python install.py --doctor")
    return code


def remove_all(names: list, agents: list, use_global: bool, project: Path, mcp: bool, uninstall: bool,
               yes: bool, dry: bool, hook: bool = False, token_hook: bool = False) -> int:
    """Delete installed copies of the named hub skills, and (mcp) our MCP entries, after one confirmation.
    Returns the exit code (EXIT_*)."""
    folders = list(dict.fromkeys(f for a in agents for f in reads(a, use_global, project)))
    found = [(f, s) for f in folders for s in names if (f / s / "SKILL.md").is_file()]
    server = McpServer()
    rows = server.plan(agents, use_global, project, removing=True) if mcp else []
    drop_snapshot = uninstall and snapshot_dir().exists()
    if found:
        print("\nInstalled skill copies:")
        per_folder: dict = {}
        for f, s in found:
            per_folder.setdefault(f, []).append(s)
            if VERBOSE:
                print(f"  - {fmt(f / s)}")
        if not VERBOSE:
            for f, skills in per_folder.items():
                print(f"  - {len(skills)} skill(s) in {fmt(f)}")
    mcp_work = server.show(rows) if mcp else 0
    hook_rows = PROMPT_HOOK.plan(agents, use_global, project, removing=True) if hook else []
    hook_work = PROMPT_HOOK.show(hook_rows)
    token_rows = TOKEN_HOOKS.plan(agents, use_global, project, removing=True) if token_hook else []
    hook_work += TOKEN_HOOKS.show(token_rows)
    if drop_snapshot:
        print(f"  - delete the hub copy {fmt(snapshot_dir())}")
    if not found and not mcp_work and not hook_work and not drop_snapshot:
        print("Nothing to remove. None of the selected items are set up for these agents.")
        return EXIT_OK
    if dry:
        print(f"\nWould remove {len(found)} skill folder(s), {plural(mcp_work, 'MCP server entry', 'MCP server entries')}"
              f" and {hook_work} hook file(s).")
        return EXIT_OK
    if not yes and not yes_no("\nRemove these?", False):
        print("Cancelled. Nothing was changed.")
        return EXIT_CANCELLED
    for f, s in found:
        remove_tree(f / s)
        record(f, s, None)
    m = server.apply(rows) if mcp else 0
    h = PROMPT_HOOK.apply(hook_rows) + TOKEN_HOOKS.apply(token_rows)
    if drop_snapshot:
        remove_tree(snapshot_dir())
    kept = drop_backups([r["path"] for r in rows + hook_rows + token_rows]) if uninstall else []
    code = summary(f"removed {len(found)} skill folder(s), {plural(m, 'MCP server entry', 'MCP server entries')} "
                   f"and {h} hook file(s)." + (f" Deleted {fmt(snapshot_dir())}." if drop_snapshot else ""), False)
    if kept:
        print("Kept these backups because the files changed since skill-hub first edited them "
              "(delete them when you no longer need them):")
        for b in kept:
            print(f"  {fmt(b)}")
    return code


def plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def drop_backups(paths: list) -> list:
    """After an uninstall, delete each .skillhub-backup whose file is back to what the backup holds (same JSON
    data, or the same text), since it is no longer needed. Returns the backups kept because the file differs."""
    kept = []
    for path in dict.fromkeys(paths):
        backup = path.with_name(path.name + BACKUP_SUFFIX)
        if not backup.is_file():
            continue
        try:
            old = backup.read_text(encoding="utf-8-sig")
            new = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
            try:
                same = json.loads(old or "{}") == json.loads(new or "{}")
            except ValueError:
                same = old.strip() == new.strip()
        except OSError:
            same = False
        if same:
            backup.unlink()
        else:
            kept.append(backup)
    return kept


# ============================================================================ CLI


def print_installed(root: Path, agents: list, use_global: bool, project: Path) -> None:
    """Hub skills in the folders these agents read: installed version, and whether it matches this hub."""
    current, known = hub_version(root), set(all_skills(root))
    folders = list(dict.fromkeys(f for a in agents for f in reads(a, use_global, project)))
    total = 0
    for f in folders:
        versions = read_manifest(f)["skills"]
        names = sorted(s for s in known if (f / s / "SKILL.md").is_file())
        if not names:
            continue
        print(f"\n{fmt(f)}")
        for s in names:
            v = versions.get(s, {}).get("version") or "unknown version"
            state = "up to date" if same_skill(skill_src(root, s), f / s) else "differs from the hub"
            print(f"  {s:<42} {v:<16} {state}")
            total += 1
    print(f"\n{total} hub skill(s) installed. This hub is version {current or 'unknown'}."
          + (" Use --update to refresh the ones that differ." if total else ""))


def make_zips(root: Path, names: list, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for n in names:
        zpath = out / f"{n}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            src = skill_src(root, n)
            for f in sorted(src.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    z.write(f, Path(n) / f.relative_to(src))
        print(f"  zip  {zpath}")


def print_detect() -> dict:
    found = detect_agents()
    print("Agents detected on this machine:")
    for k, a in AGENTS.items():
        if k == "universal":
            continue
        mark = "x" if k in found else " "
        why = "; ".join(found.get(k, [])[:2])
        print(f"  [{mark}] {k:<12} {a['name']:<28} {why}")
    return found


def print_list(root: Path) -> None:
    print_detect()
    print("\nAgents (--agent), with their folders:")
    for k, a in AGENTS.items():
        print(f"  {k:<12} project: {a['project']:<18} user: {a['global'] or '-'}")
    print("  detected     every agent marked [x] above")
    print("\nPlugins (--plugin):")
    for p, v in load_plugins(root).items():
        print(f"  {p:<22} {len(v['skills']):>3} skills")
    print("\nSkills (--skill):")
    for s in all_skills(root):
        print(f"  {s}")


_SHOWN = ""


def with_shared(agents: list) -> list:
    """The agents plus the shared .agents/skills folder, which many AI tools read, including ones added later."""
    return agents + [a for a in ("universal",) if a not in agents]


def choose_agents(ap, spec: str) -> list:
    """Agent ids from --agent: 'detected' or a comma list. Exits with a message on unknown ids."""
    if spec.strip() == "detected":
        agents = list(detect_agents())
        global _SHOWN
        line = ("Detected: " + (", ".join(AGENTS[a]["name"] for a in agents) or "no known AI tool")
                + "  (plus the shared .agents/skills folder, for any other AI tool)")
        if line != _SHOWN:                           # asked for twice in one run: say it once
            print(line)
            _SHOWN = line
        return with_shared(agents)
    agents = list(dict.fromkeys(a.strip() for a in spec.split(",") if a.strip()))
    for a in agents:
        if a not in AGENTS:
            unknown("agent", a, list(AGENTS) + ["detected"])
    return agents


def build_parser() -> argparse.ArgumentParser:
    """The installer's command line. Option groups also drive the reference in user-guide.html."""
    ap = argparse.ArgumentParser(description="Install skill-hub skills into AI coding agents. "
                                             "Run with no options for the guided mode.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Agents: " + ", ".join(AGENTS) + ", detected\n" + EXIT_CODES)
    g = ap.add_argument_group("One command","Set up, check or remove everything at once")
    g.add_argument("--setup", action="store_true",
                   help="set up in one go: the core skills plus the MCP server, which reaches every other skill on "
                        "demand, for every detected agent, user-level (--all installs every skill; narrow it with "
                        "--agent, --plugin, --skill or --project)")
    g.add_argument("--init", action="store_true",
                   help="set up one project: install the skills in its skill-hub.json, or suggest a few that fit its "
                        "stack and record them there (add more with --skill or --plugin)")
    g.add_argument("--check", action="store_true",
                   help="with --init: change nothing; exit 1 if the project's skills are missing, edited or not the "
                        "recorded version (for CI; needs no network)")
    g.add_argument("--doctor", action="store_true",
                   help="check what is set up: skills, MCP config, prompt hook, server self-check")
    g.add_argument("--uninstall", action="store_true",
                   help="remove everything skill-hub set up: skills, MCP entries and the hub copy")

    g = ap.add_argument_group("Choose agents and skills","What to install, for which agents, and where")
    g.add_argument("--agent", help="comma-separated agent ids, or 'detected' for every installed agent")
    g.add_argument("--plugin", action="append", default=[], help="install every skill of a plugin/category")
    g.add_argument("--skill", action="append", default=[], help="install one skill (repeatable)")
    g.add_argument("--all", action="store_true", help="install every skill in the hub")
    g.add_argument("--global", dest="use_global", action="store_true", help="install for the user, not the project")
    g.add_argument("--project", type=Path, default=None, help="project root (default: current directory)")
    g.add_argument("--dest", type=Path, help="install into this exact folder instead of an agent's folder")
    g.add_argument("--zip", type=Path, metavar="DIR", help="write one .zip per skill into DIR (for upload UIs)")
    g.add_argument("--each", action="store_true",
                   help="copy into every agent's own folder instead of the fewest shared folders")

    g = ap.add_argument_group("Update and remove","Keep installed skills in step with the hub")
    g.add_argument("--installed", action="store_true",
                   help="list the hub skills already installed, with their version (for --agent, default: detected)")
    g.add_argument("--force", action="store_true", help="replace installed skills that differ from the hub")
    g.add_argument("--update", action="store_true", help="same as --force: refresh installed skills from the hub; with --init, also move "
                                                            "skill-hub.json to this version")
    g.add_argument("--remove", action="store_true", help="uninstall the selected skills from the selected agents")
    g.add_argument("--tidy", action="store_true", help="remove redundant identical copies the plan finds")

    g = ap.add_argument_group("MCP servers","The skill-hub MCP server and any other MCP server, in every agent")
    g.add_argument("--mcp", action="store_true",
                   help="also register the skill-hub MCP server with the chosen agents (alone: only the server)")
    g.add_argument("--mcp-allow-install", action="store_true",
                   help="let the MCP server install skills (after you approve each plan in the agent)")
    g.add_argument("--add-mcp", metavar="NAME",
                   help="add any MCP server to the chosen agents (default: every detected agent, user-level): "
                        "a preset (see --list-mcp) or your own with --mcp-command")
    g.add_argument("--remove-mcp", metavar="NAME", help="remove an MCP server from the chosen agents")
    g.add_argument("--list-mcp", action="store_true", help="list the MCP servers each agent has, and the presets")
    g.add_argument("--mcp-command", metavar='"CMD ARGS"', help='command that starts the server, e.g. "npx -y my-server"')
    g.add_argument("--mcp-arg", action="append", default=[], metavar="ARG",
                   help="extra argument for the server (repeatable), e.g. a folder for the filesystem preset")
    g.add_argument("--mcp-env", action="append", default=[], metavar="NAME[=VALUE]",
                   help="environment variable for the server (repeatable); NAME alone copies it from your environment")
    g.add_argument("--mcp-test", action="store_true",
                   help="with --add-mcp: start the server and check it answers before writing anything")

    g = ap.add_argument_group("Prompt hook", "Route every prompt to the right skills automatically "
                              f"({HOOK_SKILL}), in agents whose prompt hook can add context")
    g.add_argument("--prompt-hook", action="store_true",
                   help=f"register {HOOK_SKILL} as the agent's prompt-submit hook (part of --setup and --uninstall)")
    g.add_argument("--no-prompt-hook", action="store_true",
                   help="with --setup or --uninstall: leave the prompt hook alone")
    g.add_argument("--token-hooks", action="store_true",
                   help=f"register {TOKEN_SKILL}'s hooks: a read guard that sends whole reads of big files to a "
                        "short version, and a usage import at session end (opt-in; --uninstall removes them)")

    g = ap.add_argument_group("Information and safety","Look before you change anything")
    g.add_argument("--detect", action="store_true", help="only show which agents are installed")
    g.add_argument("--list", action="store_true", help="list agents, plugins and skills")
    g.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
    g.add_argument("--yes", "-y", action="store_true", help="don't ask for confirmation")
    g.add_argument("--verbose", "-v", action="store_true", help="one line per skill instead of one per folder")
    g.add_argument("--version", action="store_true", help="show the installer and hub version, then exit")

    g = ap.add_argument_group("Source","Where the skills come from when not run from a clone")
    g.add_argument("--ref", default=os.environ.get("SKILLHUB_REF") or DEFAULT_REF,
                   help="branch or release tag to download when not run from a clone (or $SKILLHUB_REF)")
    g.add_argument("--repo", metavar="OWNER/NAME",
                   help="GitHub repository to download from (default: %s, or $SKILLHUB_REPO)" % DEFAULT_REPO)
    return ap


def main() -> None:
    global REPO, SOURCE, VERBOSE
    ap = build_parser()
    args = ap.parse_args()
    if args.repo:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
            ap.error("--repo must look like owner/name")
        REPO = args.repo
    VERBOSE = args.verbose
    local = find_local_root()
    if args.version:
        print(f"skill-hub installer (built for {DEFAULT_REF}, Python {sys.version.split()[0]})"
              + (f"; hub {hub_version(local) or 'unknown'} at {local}" if local else
                 f"; downloads {REPO}@{args.ref} when run"))
        return

    if args.detect:
        print_detect()
        return
    if local:
        SOURCE = f"local clone at {local}"
    project = (args.project or Path.cwd()).expanduser().resolve()
    if args.init:
        if args.setup or args.uninstall or args.remove or args.use_global or args.all:
            ap.error("--init sets up one project; do not combine it with --setup, --uninstall, --remove, --all or --global")
        agreed = read_project_file(project) or {}
        if agreed.get("hub", REPO) != REPO:      # never fetch from an address only a project file names
            fail(f"{PROJECT_FILE} uses the hub {agreed['hub']!r}. If you trust it, add: --repo {agreed['hub']}", EXIT_USAGE)
        if args.check:
            sys.exit(check_project(project, choose_agents(ap, args.agent) if args.agent else []))
        asked_ref = any(a == "--ref" or a.startswith("--ref=") for a in sys.argv)
        if agreed.get("ref") and not args.update:
            if asked_ref and args.ref != agreed["ref"]:
                ap.error(f"{PROJECT_FILE} is at {agreed['ref']}. To move the project to {args.ref}, add --update")
            args.ref = agreed["ref"]
        if local:                                # a clone serves only the version it is at
            at = clone_ref(local)
            if args.ref == DEFAULT_REF and not asked_ref and (args.update or not agreed.get("ref")):
                args.ref = at or args.ref
            if args.ref not in (at, DEFAULT_REF):
                local = None
                SOURCE = ""
        why = not_a_project(project, args.dry_run)
        if why:
            fail(f"{why}.\nGo to your project's folder first (cd path/to/project), or add: --project path/to/project",
                 EXIT_USAGE)
    elif args.check:
        ap.error("--check goes with --init")
    root = local or download_hub(args.ref)
    if args.list:
        print_list(root)
        return
    if not args.doctor:                          # doctor prints its own version line
        print(f"skill-hub {hub_version(root) or '(unknown version)'}, {len(all_skills(root))} skills. "
              f"Source: {SOURCE}")
    drop_merged = args.tidy
    if args.init:
        names = [x.strip() for v in args.skill for x in v.split(",") if x.strip()]
        plugins = [x.strip() for v in args.plugin for x in v.split(",") if x.strip()]
        sys.exit(init_project(root, choose_agents(ap, args.agent or "detected"), project, args.ref, plugins, names,
                              args.yes, args.dry_run, args.update, args.force))
    if args.setup or args.uninstall:             # one-shot modes: sensible defaults, all overridable
        args.agent = args.agent or "detected"
        args.mcp = True
        drop_merged = args.tidy
        args.tidy = args.tidy or args.setup
        if not (args.plugin or args.skill or args.all):
            if args.uninstall:
                args.all = True
            else:
                setup_agents = choose_agents(ap, args.agent)
                args.skill = [",".join(default_set(root, setup_agents, args.project is None, project))]
        if args.project is None:
            args.use_global = True
        args.remove = args.remove or args.uninstall
        args.prompt_hook = not args.no_prompt_hook
        args.token_hooks = args.token_hooks or args.uninstall
    if args.doctor:
        if args.agent and args.agent.strip() != "detected":
            agents = [a.strip() for a in args.agent.split(",") if a.strip()]
        else:
            agents = list(detect_agents()) or [k for k in AGENTS if k != "universal"]
        sys.exit(1 if doctor(root, agents, project) else 0)
    if args.add_mcp or args.remove_mcp or args.list_mcp:
        agents = choose_agents(ap, args.agent or "detected")
        if args.list_mcp:
            print_servers(agents, project)
            return
        use_global = args.use_global or args.project is None      # user-level unless --project is given
        if args.remove_mcp:
            manage_server(root, args.remove_mcp, agents, use_global, project, None, args.yes, args.dry_run)
            return
        try:
            entry, notes = build_server(args.add_mcp, args.mcp_command, args.mcp_arg, args.mcp_env)
        except McpError as exc:
            sys.exit(f"Can't add {args.add_mcp}: {exc}")
        print(f"Server {args.add_mcp}: {entry['command']} {' '.join(entry['args'])}")
        for note in notes:
            print(f"  note: {note}")
        if entry.get("env") and not use_global:
            print("  WARNING: this writes the secret into project files that may be committed. "
                  "Prefer user-level (omit --project).")
        manage_server(root, args.add_mcp, agents, use_global, project, entry, args.yes, args.dry_run, args.mcp_test)
        return
    if args.installed:
        if args.agent and args.agent.strip() != "detected":
            agents = [a.strip() for a in args.agent.split(",") if a.strip()]
            for a in agents:
                if a not in AGENTS:
                    ap.error(f"unknown agent {a!r}. Agents: {', '.join(AGENTS)}, detected")
        else:
            agents = list(detect_agents()) or list(AGENTS)
        if args.use_global:
            agents = [a for a in agents if AGENTS[a]["global"]]
        print_installed(root, agents, args.use_global, project)
        return

    plugins_arg = [x.strip() for v in args.plugin for x in v.split(",") if x.strip()]
    skills_arg = [x.strip() for v in args.skill for x in v.split(",") if x.strip()]
    nothing_chosen = not (args.agent or args.dest or args.zip or plugins_arg or skills_arg or args.all or args.mcp
                          or args.prompt_hook or args.token_hooks)
    if nothing_chosen:
        sys.exit(guided(root, args) or EXIT_OK)

    if not (plugins_arg or skills_arg or args.all or args.mcp or args.prompt_hook or args.token_hooks):
        ap.error("choose what to install with --plugin, --skill, --all, --mcp, --prompt-hook or --token-hooks "
                 "(or use --setup for everything, or run with no options for guided mode)")
    if args.remove:                              # old names too: their copies may still be installed
        renamed = renamed_skills(root)
        old = [s for s in skills_arg if s in renamed] + (sorted(renamed) if args.all else [])
        skills_arg = [s for s in skills_arg if s not in renamed]
    else:
        old = []
    names = (all_skills(root) if args.all else resolve(root, plugins_arg, skills_arg)) + old
    if not args.remove:                         # removing a skill leaves the skills it needed in place
        names = with_requirements(root, names)
    if (args.zip or args.dest) and not names:
        ap.error("--zip and --dest need --plugin, --skill or --all")

    if args.zip:
        make_zips(root, names, args.zip)
        return
    if args.dest:
        print(f"\ncustom folder: {args.dest}")
        for s in names:
            if (args.dest / s).exists() and not args.force:
                print(f"  skip  {s}  (exists; use --force to replace)")
            elif args.dry_run:
                print(f"  would install  {s}  ->  {args.dest / s}")
            else:
                print(f"  install  {s}  ->  {args.dest / s}")
                copy_skill(root, s, args.dest)
        return

    if not args.agent:
        ap.error("choose --agent (an id, a comma list, or 'detected'), --dest or --zip")
    agents = choose_agents(ap, args.agent)
    if args.use_global:
        nohome = [a for a in agents if not AGENTS[a]["global"]]
        if nohome:
            sys.exit(", ".join(AGENTS[a]["name"] for a in nohome) + " has no user-level skills folder. "
                     "Install into the project instead (omit --global).")

    sys.exit(execute(root, agents, names, args.use_global, project, mcp=args.mcp,
                     allow_install=args.mcp_allow_install, force=args.force or args.update, tidy=args.tidy, drop_merged=drop_merged,
                     each=args.each, yes=args.yes, dry=args.dry_run, remove=args.remove, uninstall=args.uninstall,
                     hook=args.prompt_hook, token_hook=args.token_hooks, offer_update=args.setup))


def run() -> None:
    """main(), with a short message instead of a traceback for the things users run into."""
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(errors="replace")         # a skill's text must not crash an old code page
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
        sys.exit(EXIT_CANCELLED)
    except PermissionError as exc:
        fail(permission_help(exc))


if __name__ == "__main__":
    run()
