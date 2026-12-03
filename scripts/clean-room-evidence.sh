#!/usr/bin/env bash
# Dedicated fresh QA VM only. Existing evidence is never removed.
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
test "${NXS_CLEAN_ROOM_DEDICATED_LAB:-}" = 1
evidence="${NXS_CLEAN_ROOM_EVIDENCE_DIR:?external evidence directory required}"
test "$(realpath "$evidence")" = "$evidence"
case "$evidence/" in "$root/"*) exit 2 ;; esac
test -d "$evidence"
test ! -e "$evidence/steps.log"
test ! -e .venv
test -z "$(git status --porcelain --untracked-files=all)"
test -z "${DOCKER_HOST:-}"
test "$(docker context inspect --format '{{.Endpoints.docker.Host}}')" = unix:///var/run/docker.sock
test -z "$(docker ps -q)"
export COMPOSE_PROJECT_NAME="nxs-cleanroom-$(basename "$evidence" | tr '[:upper:]' '[:lower:]')"
[[ "$COMPOSE_PROJECT_NAME" =~ ^[a-z0-9][a-z0-9_-]+$ ]]
test -z "$(docker compose ps -aq)"
test -z "$(docker volume ls -q --filter "label=com.docker.compose.project=$COMPOSE_PROJECT_NAME")"
for tag in nexus-p19-kamailio:6.1.4-development nexus-p19-kamailio:6.1.4-arm64-wolfi-development nexus-p19-asterisk:22.11.0-development; do
  test -z "$(docker image ls -q "$tag")"
done
mkdir "$evidence/uv-cache"
export UV_CACHE_DIR="$evidence/uv-cache"
export NXS_ENVIRONMENT=test
export NXS_POSTGRES_PORT=15432 NXS_VALKEY_PORT=16379 NXS_NATS_PORT=14222 NXS_NATS_HTTP_PORT=18222
export NXS_DATABASE__DSN='postgresql+asyncpg://nexus_runtime:local-runtime-only@127.0.0.1:15432/nexus_local'
export NXS_DATABASE__MIGRATION_DSN='postgresql+asyncpg://nexus_migration:local-migration-only@127.0.0.1:15432/nexus_local'
export NXS_CACHE__URL='redis://127.0.0.1:16379/0' NXS_MESSAGING__URL='nats://127.0.0.1:14222'
: > "$evidence/steps.log"
step() { local label="$1"; shift; "$@"; printf '%s\n' "$label" >> "$evidence/steps.log"; }
step emulation bash scripts/prepare-arm64-emulation.sh
step frozen_sync uv sync --frozen --all-groups
step lock uv lock --check
step validate uv run python -m scripts.nxs_validate
step format uv run ruff format --check .
step lint uv run ruff check .
step typing uv run mypy
step compose docker compose up -d --wait
step bootstrap uv run python -m scripts.nxs_dbadmin bootstrap
step upgrade uv run alembic upgrade head
step migration_check uv run alembic check
step schema uv run python -m scripts.nxs_schema_guard
step sip_fixtures bash scripts/build-sip-fixtures.sh
step collection uv run pytest -q --collect-only --no-cov -p scripts.nxs_control.pytest_family_capture --nxs-family-report="$evidence/collection.json"
step regression uv run pytest -q -p scripts.nxs_control.pytest_family_capture --nxs-family-report="$evidence/test-family-capture.json" --junitxml="$evidence/pytest.xml" --cov-report=json:"$evidence/coverage.json"
amd="nexus-ai:$COMPOSE_PROJECT_NAME-amd64"
arm="nexus-ai:$COMPOSE_PROJECT_NAME-arm64"
test -z "$(docker image ls -q "$amd")"
test -z "$(docker image ls -q "$arm")"
step image docker build --pull --platform linux/amd64 -t "$amd" .
test "$(docker image inspect "$amd" --format '{{.Config.User}} {{.Architecture}}')" = "65532:65532 amd64"
printf '%s\n' nonroot >> "$evidence/steps.log"
docker buildx build --load --pull --platform linux/arm64 -t "$arm" .
test "$(docker image inspect "$arm" --format '{{.Config.User}} {{.Architecture}}')" = "65532:65532 arm64"
printf '%s\n' multiarch >> "$evidence/steps.log"
container_id="$(docker run --detach --network host --env NXS_ENVIRONMENT=local --env "NXS_DATABASE__DSN=$NXS_DATABASE__DSN" --env "NXS_CACHE__URL=$NXS_CACHE__URL" --env "NXS_MESSAGING__URL=$NXS_MESSAGING__URL" --env NXS_AUTH__ALLOW_EPHEMERAL_SIGNING_KEY=true "$amd")"
printf '%s\n' "$container_id" > "$evidence/container-id.txt"
for attempt in $(seq 1 30); do
  if curl --fail --silent http://127.0.0.1:8080/health/live >/dev/null; then break; fi
  sleep 1
done
step live curl --fail --silent http://127.0.0.1:8080/health/live
printf '\n'
for attempt in $(seq 1 30); do
  if curl --fail --silent http://127.0.0.1:8080/health/ready >/dev/null; then break; fi
  sleep 1
done
test "$(curl --silent --output /dev/null --write-out '%{http_code}' http://127.0.0.1:8080/health/ready)" = 200
printf '%s\n' ready >> "$evidence/steps.log"
docker stop --time 15 "$container_id"
test "$(docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}}' "$container_id")" = "0 false"
printf '%s\n' shutdown >> "$evidence/steps.log"
step handoff uv run python -m pytest tests/integration/test_agent_handoff.py -q --no-cov -p no:cacheprovider
docker compose stop
echo "CLEAN_ROOM: PASS"
