#!/usr/bin/env bash
# Aariful — first-time setup and safety checks.
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==> Aariful setup"

# --- 1. Check prerequisites --------------------------------------
command -v docker >/dev/null 2>&1 || { echo "ERROR: docker not found. Install Docker first."; exit 1; }
if docker compose version >/dev/null 2>&1; then COMPOSE="docker compose";
elif command -v docker-compose >/dev/null 2>&1; then COMPOSE="docker-compose";
else echo "ERROR: docker compose not found."; exit 1; fi
echo "    docker + compose: OK"

# --- 2. Ensure .env exists ---------------------------------------
if [ ! -f .env ]; then
  cp .env.example .env
  echo "    created .env from template — EDIT IT before starting!"
fi
# shellcheck disable=SC1091
set -a; . ./.env; set +a

# --- 3. Warn on default/weak password ----------------------------
if [ "${SFTP_PASSWORD:-}" = "change-me-to-a-long-random-string" ] || [ "${SFTP_PASSWORD:-}" = "change-me" ]; then
  echo "    !! WARNING: SFTP_PASSWORD is still the default. Change it in .env."
fi

# --- 4. Create directories ---------------------------------------
mkdir -p "${DATA_DIR:-./data}" "${REPORT_DIR:-./reports}" config/ssh
touch config/filebrowser.db   # so docker mounts a file, not a dir

# --- 5. Knowledge-base skeleton ----------------------------------
mkdir -p "${DATA_DIR:-./data}/knowledge-base" \
         "${DATA_DIR:-./data}/private" \
         "${DATA_DIR:-./data}/open-access" \
         "${DATA_DIR:-./data}/backups-index"
echo "    data directories ready under ${DATA_DIR:-./data}"

# --- 6. Generate SFTP host keys if missing -----------------------
if [ ! -f config/ssh/ssh_host_ed25519_key ]; then
  ssh-keygen -t ed25519 -f config/ssh/ssh_host_ed25519_key -N "" -q
  ssh-keygen -t rsa -b 4096 -f config/ssh/ssh_host_rsa_key -N "" -q
  echo "    generated SFTP host keys"
fi

echo "==> Setup complete. Start with:  $COMPOSE up -d"
