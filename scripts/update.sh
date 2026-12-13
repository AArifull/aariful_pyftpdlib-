#!/usr/bin/env bash
# Aariful — pull latest container images and restart safely.
set -euo pipefail

cd "$(dirname "$0")/.."
if docker compose version >/dev/null 2>&1; then COMPOSE="docker compose"; else COMPOSE="docker-compose"; fi

echo "==> Backing up before update"
./scripts/backup.sh || echo "    (backup skipped/failed — continuing)"

echo "==> Pulling latest images"
$COMPOSE pull

echo "==> Recreating containers"
$COMPOSE up -d

echo "==> Cleaning old images"
docker image prune -f

echo "==> Update complete"
$COMPOSE ps
