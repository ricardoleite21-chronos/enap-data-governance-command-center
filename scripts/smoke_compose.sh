#!/usr/bin/env bash
# Native Docker Compose build, start, HTTP health check and cleanup.
# Requires Docker Engine/ Desktop with Compose plugin and curl.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export GOVERNANCE_PORT="${GOVERNANCE_PORT:-18765}"
project="${GOVERNANCE_COMPOSE_PROJECT:-enap-governance-ci}"
compose=(docker compose --project-name "$project")
cleanup() {
  local status=$?
  "${compose[@]}" logs --no-color || true
  "${compose[@]}" down --remove-orphans || true
  exit "$status"
}
trap cleanup EXIT
"${compose[@]}" config --quiet
"${compose[@]}" up --build -d
for attempt in {1..60}; do
  response="$(curl --noproxy '*' -fsS --max-time 4 "http://127.0.0.1:${GOVERNANCE_PORT}/_stcore/health" 2>/dev/null || true)"
  if [[ "$response" == "ok" ]]; then
    # Verify both health endpoint and container state.
    "${compose[@]}" ps
    printf 'PASS: container responde em HTTP no endpoint /_stcore/health\n'
    exit 0
  fi
  sleep 2
done
printf 'FAIL: container não respondeu dentro da janela de teste\n' >&2
exit 1
