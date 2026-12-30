#!/bin/sh
# skill-hub for macOS and Linux. Run this one line in a terminal (no sudo):
#
#   curl -fsSL https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.sh | sh
#
# It finds Python 3.8+, downloads the installer to a temporary folder and opens the menu. Nothing is installed
# before you say yes. With options:  curl -fsSL <the address above> | sh -s -- --setup --dry-run
# SKILLHUB_REF=<tag or branch> picks a version, SKILLHUB_REPO=<owner/name> a fork.
main() {
    repo="${SKILLHUB_REPO:-NILANJAN-01/skill-hub}"
    python=""
    for try in python3 python; do
        if "$try" -c 'import sys; sys.exit(sys.version_info < (3, 8))' >/dev/null 2>&1; then python="$try"; break; fi
    done
    if [ -z "$python" ]; then
        echo "Python 3.8 or newer was not found. Install it (https://www.python.org/downloads/), then run this again." >&2
        return 1
    fi
    folder="$(mktemp -d)" || return 1
    trap 'rm -rf "$folder"' EXIT
    file="$folder/install.py"
    raw="https://raw.githubusercontent.com/$repo"
    if [ -n "${SKILLHUB_REF:-}" ]; then
        curl -fsSL "$raw/$SKILLHUB_REF/tools/install.py" -o "$file" || return 1
    else
        curl -fsSL "https://github.com/$repo/releases/latest/download/install.py" -o "$file" 2>/dev/null
        # Releases before 2.0 have no --init and no menu like this one: use the current version instead.
        grep -q '"--init"' "$file" 2>/dev/null || curl -fsSL "$raw/main/tools/install.py" -o "$file" || return 1
    fi
    # This script arrives on stdin, so the questions must read the terminal instead.
    if [ ! -t 0 ] && (: </dev/tty) 2>/dev/null; then
        "$python" -I "$file" "$@" </dev/tty
    else
        "$python" -I "$file" "$@"
    fi
}
main "$@"
