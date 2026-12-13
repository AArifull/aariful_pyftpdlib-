#!/usr/bin/env bash
# Aariful — server health report.
# Usage: ./scripts/health-report.sh [hourly|daily|weekly|monthly|yearly]
# Writes a timestamped report to $REPORT_DIR and prints it.
set -euo pipefail

cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .env ] && { set -a; . ./.env; set +a; }

PERIOD="${1:-manual}"
REPORT_DIR="${REPORT_DIR:-./reports}"
DATA_DIR="${DATA_DIR:-./data}"
mkdir -p "$REPORT_DIR"
TS="$(date '+%Y-%m-%d_%H-%M-%S')"
OUT="$REPORT_DIR/report_${PERIOD}_${TS}.txt"

if docker compose version >/dev/null 2>&1; then COMPOSE="docker compose"; else COMPOSE="docker-compose"; fi

{
  echo "=============================================="
  echo " Aariful Server Report  [$PERIOD]"
  echo " Generated: $(date)"
  echo "=============================================="
  echo
  echo "-- Container status ----------------------------"
  $COMPOSE ps 2>/dev/null || echo "(compose not running)"
  echo
  echo "-- Disk usage ----------------------------------"
  df -h "$DATA_DIR" 2>/dev/null || df -h .
  echo
  echo "-- Data directory size -------------------------"
  du -sh "$DATA_DIR" 2>/dev/null || echo "(no data dir)"
  echo
  echo "-- File counts ---------------------------------"
  printf "  total files: %s\n" "$(find "$DATA_DIR" -type f 2>/dev/null | wc -l)"
  printf "  knowledge-base files: %s\n" "$(find "$DATA_DIR/knowledge-base" -type f 2>/dev/null | wc -l)"
  echo
  echo "-- Memory / load -------------------------------"
  free -h 2>/dev/null || echo "(free unavailable)"
  uptime 2>/dev/null || true
  echo
  echo "-- Recent container logs (warnings/errors) -----"
  $COMPOSE logs --since 24h 2>/dev/null | grep -iE "error|warn|fail" | tail -n 20 || echo "  (none)"
  echo
  echo "=============================================="
} | tee "$OUT"

echo
echo "Report saved: $OUT"

# Optionally email the report (no-op if NOTIFY_EMAIL unset).
if [ -x ./scripts/notify.sh ] && [ -n "${NOTIFY_EMAIL:-}" ]; then
  ./scripts/notify.sh "Aariful $PERIOD report — $(date '+%Y-%m-%d')" "$OUT" || true
fi
