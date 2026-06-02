#!/usr/bin/env bash
# bootstrap-browseros.sh — autonomously set up and start BrowserOS, then reconcile config.
#
# This is the headline automation: the workspace starts BrowserOS by itself, discovers the
# dynamic MCP port it exposes (written to ~/.browseros/server.json), points the CLI at it,
# and syncs the project .mcp.json so future Claude sessions connect to the right port.
#
# Safe to run repeatedly. If BrowserOS is already healthy it is a no-op.
#
# Usage:
#   bin/bootstrap-browseros.sh            # foreground, waits for readiness
#   bin/bootstrap-browseros.sh --quiet    # minimal output (used by SessionStart hook)
set -uo pipefail

# --- resolve paths ---------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
APPIMAGE="$PROJECT_DIR/BrowserOS.AppImage"
LOG_DIR="$PROJECT_DIR/logs"
DATA_DIR="$PROJECT_DIR/data"
MCP_JSON="$PROJECT_DIR/.mcp.json"
SERVER_JSON="$HOME/.browseros/server.json"
CLI="$HOME/.browseros/bin/browseros-cli"
[ -x "$CLI" ] || CLI="browseros-cli"   # fall back to PATH

QUIET=0
[ "${1:-}" = "--quiet" ] && QUIET=1
mkdir -p "$LOG_DIR" "$DATA_DIR"

log() { [ "$QUIET" = "1" ] || echo "[browseros] $*"; }

# --- helpers ---------------------------------------------------------------
server_healthy() {
  "$CLI" health >/dev/null 2>&1
}

read_port() {
  # Print the port from ~/.browseros/server.json, or empty.
  [ -f "$SERVER_JSON" ] || return 1
  python3 - "$SERVER_JSON" <<'PY' 2>/dev/null
import json,sys,re
try:
    d=json.load(open(sys.argv[1]))
except Exception:
    sys.exit(1)
# Accept {"port":N} or {"url":"http://127.0.0.1:N/mcp"} shapes.
port=d.get("port")
if not port:
    url=d.get("url") or d.get("server_url") or ""
    m=re.search(r":(\d+)",url)
    port=m.group(1) if m else ""
print(port or "")
PY
}

record_state() {
  # record_state <status> <url>
  python3 - "$DATA_DIR/run-state.json" "$1" "${2:-}" <<'PY' 2>/dev/null
import json,sys,os,datetime
path,status,url=sys.argv[1],sys.argv[2],sys.argv[3]
d={}
if os.path.exists(path):
    try: d=json.load(open(path))
    except Exception: d={}
d.setdefault("current_task", None)
d.setdefault("current_portal", None)
d["browser"]={"status":status,"mcp_url":url,
              "updated_at":datetime.datetime.now().isoformat(timespec="seconds")}
json.dump(d,open(path,"w"),indent=2)
PY
}

sync_mcp_json() {
  # sync_mcp_json <port> — set browseros.url in project .mcp.json
  local port="$1" url="http://127.0.0.1:$1/mcp"
  python3 - "$MCP_JSON" "$url" <<'PY' 2>/dev/null
import json,sys,os
path,url=sys.argv[1],sys.argv[2]
d={}
if os.path.exists(path):
    try: d=json.load(open(path))
    except Exception: d={}
d.setdefault("mcpServers",{})
d["mcpServers"]["browseros"]={"type":"http","url":url}
json.dump(d,open(path,"w"),indent=2)
PY
  log "synced .mcp.json -> $url"
}

# --- main ------------------------------------------------------------------
[ -f "$APPIMAGE" ] && chmod +x "$APPIMAGE" 2>/dev/null

if server_healthy; then
  log "already running"
else
  log "starting BrowserOS..."
  # Prefer the CLI launcher (knows how to wait for readiness)...
  "$CLI" launch --wait 30 >"$LOG_DIR/launch.log" 2>&1
  if ! server_healthy && [ -f "$APPIMAGE" ]; then
    # ...fall back to launching the AppImage directly (it's not in a standard install path).
    log "CLI launch did not find the app; launching AppImage directly"
    nohup "$APPIMAGE" >"$LOG_DIR/browseros.log" 2>&1 &
    disown 2>/dev/null || true
  fi
  # Poll for readiness (server.json + health), up to ~45s.
  for _ in $(seq 1 45); do
    if server_healthy || [ -f "$SERVER_JSON" ]; then break; fi
    sleep 1
  done
fi

# Point the CLI at whatever the app published.
"$CLI" init --auto >/dev/null 2>&1 || true

PORT="$(read_port)"
if server_healthy; then
  [ -n "$PORT" ] && sync_mcp_json "$PORT"
  URL="${PORT:+http://127.0.0.1:$PORT/mcp}"
  record_state "ready" "$URL"
  log "ready${PORT:+ on port $PORT}"
  exit 0
else
  record_state "unavailable" ""
  log "WARNING: BrowserOS not reachable. See $LOG_DIR/browseros.log / launch.log."
  log "A display (DISPLAY=$DISPLAY) is required; the agent will retry on first browser use."
  exit 1
fi
