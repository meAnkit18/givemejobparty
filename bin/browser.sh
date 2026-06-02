#!/usr/bin/env bash
# browser.sh — canonical browser interface for the workspace.
#
# Ensures BrowserOS is up (bootstrapping if needed), then forwards all arguments to
# browseros-cli. Every browser action in the workspace should go through this wrapper
# so it is robust to the dynamic MCP port and to BrowserOS not being started yet.
#
# Examples:
#   bin/browser.sh nav https://www.linkedin.com/jobs
#   bin/browser.sh text
#   bin/browser.sh snap
#   bin/browser.sh fill <snapshot-id> "hello"
#   bin/browser.sh ss --path logs/shot.png
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLI="$HOME/.browseros/bin/browseros-cli"
[ -x "$CLI" ] || CLI="browseros-cli"

if ! "$CLI" health >/dev/null 2>&1; then
  bash "$SCRIPT_DIR/bootstrap-browseros.sh" --quiet >/dev/null 2>&1
fi

exec "$CLI" "$@"
