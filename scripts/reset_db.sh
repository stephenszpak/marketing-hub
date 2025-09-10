#!/usr/bin/env sh
set -eu

echo "[reset-db] Stopping services and removing volumes..."
docker compose down -v

echo "[reset-db] Starting Postgres fresh..."
docker compose up -d db

echo "[reset-db] Waiting for Postgres to become healthy..."
# simple wait loop on health status
tries=0
until [ "$tries" -ge 30 ]; do
  status=$(docker inspect -f '{{.State.Health.Status}}' marketinghub-db 2>/dev/null || echo "unknown")
  if [ "$status" = "healthy" ]; then
    break
  fi
  tries=$((tries+1))
  sleep 1
done

echo "[reset-db] Seeding database..."
docker compose run --rm seed

echo "[reset-db] Done."

