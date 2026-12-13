#!/usr/bin/env bash
# Aariful — lightweight security monitor.
# Scans container logs for suspicious activity (failed logins, auth errors),
# summarizes, and emails an alert if anything crosses a threshold.
#
# Usage: ./scripts/security-monitor.sh          (scan last 24h)
#        ./scripts/security-monitor.sh 1h        (scan last hour)
set -euo pipefail

cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .env ] && { set -a; . ./.env; set +a; }

SINCE="${1:-24h}"
ALERT_THRESHOLD="${ALERT_THRESHOLD:-10}"   # failed attempts before emailing
REPORT_DIR="${REPORT_DIR:-./reports}"
mkdir -p "$REPORT_DIR"
TS="$(date '+%Y-%m-%d_%H-%M-%S')"
OUT="$REPORT_DIR/security_${TS}.txt"

if docker compose version >/dev/null 2>&1; then COMPOSE="docker compose"; else COMPOSE="docker-compose"; fi

LOGS="$($COMPOSE logs --since "$SINCE" 2>/dev/null || true)"

FAILED=$(printf '%s\n' "$LOGS" | grep -icE "failed password|authentication failure|invalid user|auth.*fail" || true)
BADIPS=$(printf '%s\n' "$LOGS" | grep -oE "from ([0-9]{1,3}\.){3}[0-9]{1,3}" | sort | uniq -c | sort -rn | head -10 || true)

{
  echo "=============================================="
  echo " Aariful Security Monitor"
  echo " Window: last $SINCE   Generated: $(date)"
  echo "=============================================="
  echo
  echo "Failed/invalid auth attempts: $FAILED  (alert threshold: $ALERT_THRESHOLD)"
  echo
  echo "-- Top source IPs in auth failures -------------"
  if [ -n "$BADIPS" ]; then printf '%s\n' "$BADIPS"; else echo "  (none)"; fi
  echo
  echo "-- Container status ----------------------------"
  $COMPOSE ps 2>/dev/null || echo "(compose not running)"
  echo "=============================================="
} | tee "$OUT"

echo
echo "Saved: $OUT"

# Email an alert if attempts exceed threshold.
if [ "${FAILED:-0}" -ge "$ALERT_THRESHOLD" ] 2>/dev/null; then
  echo "==> Threshold exceeded — sending alert email"
  ./scripts/notify.sh "⚠️ Aariful security alert: $FAILED failed auth attempts" "$OUT" || true
fi
