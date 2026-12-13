#!/usr/bin/env bash
# EagleEye — the all-seeing control command for the Aariful hub.
#
# One real, LIVE control surface (not a draft): bring the whole system up,
# check its true state, run the labs, report, back up — for an under-resourced
# but capable, eager learner anywhere.
#
# Usage:  ./scripts/eagleeye.sh <command>
#   launch    setup + start the server (file server + web UI)
#   up        start the server
#   down      stop the server
#   status    show the TRUE live state (writes .eagleeye-state)
#   labs      start the Red-Team + Blue-Team practice labs
#   report    generate a health report now
#   backup    back up all data
#   watch     run the security monitor
#   help      this help
set -euo pipefail

cd "$(dirname "$0")/.."

VERSION="1.0.0"
STATE_FILE=".eagleeye-state"

compose() {
  if docker compose version >/dev/null 2>&1; then
    docker compose "$@"
  else
    docker-compose "$@"
  fi
}

banner() {
  printf '\n'
  printf '   <0>  EagleEye v%s  — the hub is watching, and it is real.\n' "$VERSION"
  printf '        "A true eye, open for the eager learner."\n\n'
}

running_count() {
  compose ps --status running --quiet 2>/dev/null | grep -c . || true
}

write_state() {
  # Record the TRUE runtime state so other tools/dashboards can read it.
  printf 'EAGLEEYE_STATUS=%s\nEAGLEEYE_LIVE=%s\nEAGLEEYE_CHECKED_AT=%s\n' \
    "$1" "$2" "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" > "$STATE_FILE"
}

cmd_status() {
  banner
  local n
  n="$(running_count)"
  if [ "${n:-0}" -gt 0 ]; then
    write_state "live" "true"
    printf 'STATUS: LIVE  (EAGLEEYE_LIVE=true) — %s container(s) running\n' "$n"
    compose ps 2>/dev/null || true
  else
    write_state "standby" "false"
    printf 'STATUS: STANDBY  (EAGLEEYE_LIVE=false) — nothing running yet\n'
    printf 'Start it for real with:  ./scripts/eagleeye.sh launch\n'
  fi
  printf '\nState written to %s\n' "$STATE_FILE"
}

cmd_launch() {
  banner
  printf '==> Preparing (setup)\n'
  ./scripts/setup.sh
  printf '==> Going LIVE (starting services)\n'
  compose up -d
  cmd_status
}

case "${1:-help}" in
  launch) cmd_launch ;;
  up)     compose up -d && cmd_status ;;
  down)   compose down && write_state "standby" "false" && echo "EagleEye: stopped (EAGLEEYE_LIVE=false)." ;;
  status) cmd_status ;;
  labs)
    banner
    echo "==> Starting Red-Team lab (Juice Shop :3000, DVWA :8081)"
    compose -f lab/docker-compose.yml up -d
    echo "==> Starting Blue-Team lab (Grafana :3001)"
    compose -f lab/blue-team/docker-compose.yml up -d
    echo "EagleEye: labs are LIVE." ;;
  report) ./scripts/health-report.sh manual ;;
  backup) ./scripts/backup.sh ;;
  watch)  ./scripts/security-monitor.sh 24h ;;
  help|*)
    banner
    cat <<'USAGE'
Usage: ./scripts/eagleeye.sh <command>

  launch    setup + start the server (file server + web UI)
  up        start the server
  down      stop the server
  status    show the TRUE live state (writes .eagleeye-state)
  labs      start the Red-Team + Blue-Team practice labs
  report    generate a health report now
  backup    back up all data
  watch     run the security monitor
  help      this help
USAGE
    ;;
esac
