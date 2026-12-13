#!/usr/bin/env bash
# Aariful — dynamic DNS updater.
# Keeps your domain pointed at this server's current public IP (for home
# servers with a changing IP). Configure DDNS_* in .env.
#
# Supported providers: duckdns (free). Extend the case below for others.
set -euo pipefail

cd "$(dirname "$0")/.."
# shellcheck disable=SC1091
[ -f .env ] && { set -a; . ./.env; set +a; }

PROVIDER="${DDNS_PROVIDER:-}"

case "$PROVIDER" in
  duckdns)
    : "${DUCKDNS_DOMAINS:?set DUCKDNS_DOMAINS in .env (e.g. yourname)}"
    : "${DUCKDNS_TOKEN:?set DUCKDNS_TOKEN in .env}"
    # ip= empty lets DuckDNS auto-detect the caller's public IP.
    resp="$(curl -fsS "https://www.duckdns.org/update?domains=${DUCKDNS_DOMAINS}&token=${DUCKDNS_TOKEN}&ip=" || true)"
    echo "duckdns: ${resp:-<no response>}"
    [ "$resp" = "OK" ] || { echo "DDNS update FAILED (check token/domain)."; exit 1; }
    echo "DDNS update OK: ${DUCKDNS_DOMAINS}.duckdns.org"
    ;;
  ""|none)
    echo "DDNS disabled — set DDNS_PROVIDER in .env (e.g. duckdns)."
    exit 0
    ;;
  *)
    echo "Unknown DDNS_PROVIDER: '$PROVIDER' (supported: duckdns)."
    exit 1
    ;;
esac
