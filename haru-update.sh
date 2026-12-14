#!/usr/bin/env bash
# Keep Haru up to date from GitHub, once a month, without asking anything.
#
#   haru-update.sh          what the timer runs: update if this month's check is not done yet
#   haru-update.sh now      look for a new version right away
#   haru-update.sh on       turn monthly updates on
#   haru-update.sh off      turn monthly updates off
#   haru-update.sh status   say whether they are on, and what is installed
#
# It downloads the latest version of the main branch, and only installs it when
# it differs from the one installed. If anything goes wrong (no internet,
# GitHub down), the icons you have stay as they are and it tries again the
# next day. A version that fails to install is undone, and skipped until a
# newer one appears.
set -uo pipefail
REPO="rsmirke/haru-icon-theme"
BRANCH="main"
LIB="$HOME/.local/share/haru"
STATE="$HOME/.local/state/haru"
UNITS="$HOME/.config/systemd/user"
LOG="$STATE/update.log"

log() { echo "$(date '+%Y-%m-%d %H:%M') $*" | tee -a "$LOG"; }

case "${1:-auto}" in
on)
    mkdir -p "$STATE"; echo on > "$STATE/auto-update"; rm -f "$STATE/failed"
    systemctl --user daemon-reload
    systemctl --user enable --now haru-update.timer
    echo "Monthly updates are on."; exit 0 ;;
off)
    systemctl --user disable --now haru-update.timer 2>/dev/null
    mkdir -p "$STATE"; echo off > "$STATE/auto-update"
    echo "Monthly updates are off."; exit 0 ;;
status)
    if systemctl --user is-enabled haru-update.timer >/dev/null 2>&1; then
        echo "Monthly updates: on"
    else
        echo "Monthly updates: off"
    fi
    echo "Installed version: $(cat "$STATE/version" 2>/dev/null || echo unknown)"
    echo "Last check: $(cat "$STATE/last-check" 2>/dev/null || echo never)"
    exit 0 ;;
auto|now) ;;
*) echo "Usage: $0 [now|on|off|status]"; exit 2 ;;
esac
mode="${1:-auto}"

# install.sh replaces this very file; run from a copy so bash is not confused
if [ -z "${HARU_UPDATE_COPY:-}" ]; then
    copy="$(mktemp --tmpdir haru-update.XXXXXX.sh)" || exit 1
    cp "$0" "$copy"
    HARU_UPDATE_COPY="$copy" bash "$copy" "$@"; rc=$?
    rm -f "$copy"; exit $rc
fi

mkdir -p "$STATE"
exec 9>"$STATE/update.lock"
flock -n 9 || exit 0          # another update is already running

month="$(date +%Y-%m)"
if [ "$mode" = auto ] && [ "$(cat "$STATE/last-check" 2>/dev/null)" = "$month" ]; then
    exit 0                    # already checked this month
fi
# keep the log short
[ -f "$LOG" ] && tail -n 200 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"

work="$(mktemp -d --tmpdir haru-update.XXXXXX)" || exit 0
trap 'rm -rf "$work"' EXIT

# Download and unpack with Python (always there, Haru needs it); prints the commit id.
if ! commit="$(python3 - "$REPO" "$BRANCH" "$work" 2>/dev/null <<'EOF'
import io, os, sys, tarfile, urllib.request
repo, branch, dest = sys.argv[1:]
url = os.environ.get("HARU_UPDATE_URL") or f"https://github.com/{repo}/archive/refs/heads/{branch}.tar.gz"
req = urllib.request.Request(url, headers={"User-Agent": "haru-update"})
data = urllib.request.urlopen(req, timeout=60).read()
with tarfile.open(fileobj=io.BytesIO(data)) as t:
    sha = t.pax_headers.get("comment", "")
    kw = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
    for m in t.getmembers():
        if m.name.startswith("/") or ".." in m.name.split("/"):
            raise SystemExit("unsafe archive")
    t.extractall(dest, **kw)
print(sha)
EOF
)"; then
    log "Could not download the latest version (no internet?). Will try again tomorrow."
    exit 0
fi
src="$(find "$work" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
if [ -z "$src" ] || [ ! -f "$src/install.sh" ] || [ ! -f "$src/haru.py" ]; then
    log "The download did not look like Haru. Will try again tomorrow."
    exit 0
fi

if [ -n "$commit" ] && [ "$commit" = "$(cat "$STATE/version" 2>/dev/null)" ]; then
    echo "$month" > "$STATE/last-check"
    rm -f "$STATE/failed"
    log "Already up to date (${commit:0:7})."
    exit 0
fi

if [ "$mode" = auto ] && [ -n "$commit" ] && [ "$commit" = "$(cat "$STATE/failed" 2>/dev/null)" ]; then
    exit 0                    # this version already failed to install here; wait for a newer one
fi

# Keep the working version, so a failed install can be undone.
backup="$work/backup"
mkdir -p "$backup/units"
cp -a "$LIB" "$backup/lib"
cp -a "$UNITS"/haru* "$backup/units/" 2>/dev/null

log "Installing the new version (${commit:0:7})..."
if bash "$src/install.sh" --auto-update >>"$LOG" 2>&1; then
    [ -n "$commit" ] && echo "$commit" > "$STATE/version"
    echo "$month" > "$STATE/last-check"
    rm -f "$STATE/failed"
    log "Updated to ${commit:0:7}."
else
    log "The new version did not install; putting the previous one back."
    rm -rf "$LIB" && cp -a "$backup/lib" "$LIB"
    cp -a "$backup/units/"* "$UNITS/" 2>/dev/null
    systemctl --user daemon-reload
    python3 "$LIB/haru.py" generate >>"$LOG" 2>&1
    gsettings set org.gnome.desktop.interface icon-theme 'Haru'
    systemctl --user restart haru-accent.service 2>/dev/null
    # no last-check: try again tomorrow, but only once there is a newer version
    [ -n "$commit" ] && echo "$commit" > "$STATE/failed"
fi
exit 0
