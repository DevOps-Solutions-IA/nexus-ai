#!/usr/bin/env bash
# Host-scoped registration: use only in an explicitly authorized, idle QA VM.
set -euo pipefail

if [[ "${NXS_CLEAN_ROOM_DEDICATED_LAB:-}" != 1 ]]; then
  echo "ARM64 preparation requires NXS_CLEAN_ROOM_DEDICATED_LAB=1 and exclusive QA lab access." >&2
  exit 2
fi
if [[ -n "${DOCKER_HOST:-}" ]] ||
   [[ "$(docker context inspect --format '{{.Endpoints.docker.Host}}')" != unix:///var/run/docker.sock ]] ||
   [[ "$(docker info --format '{{.OSType}}/{{.Architecture}}')" != linux/x86_64 ]] ||
   [[ "$(uname -m)" != x86_64 ]]; then
  echo "This emulation profile requires a local Linux AMD64 Docker daemon in the dedicated lab." >&2
  exit 2
fi
if pgrep -x pytest >/dev/null || pgrep -x kamailio >/dev/null || pgrep -x docker-buildx >/dev/null; then
  echo "Stop active lab test/build jobs before changing ARM64 registration." >&2
  exit 2
fi

image='tonistiigi/binfmt@sha256:400a4873b838d1b89194d982c45e5fb3cda4593fbfd7e08a02e76b03b21166f0'
docker pull "$image"
version="$(docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges "$image" --version 2>&1)"
printf '%s\n' "$version"
[[ "$version" == 'binfmt/e29e7d7 qemu/v10.2.3 go/1.26.4' ]]

entry=/proc/sys/fs/binfmt_misc/qemu-aarch64
if [[ -e "$entry" ]]; then
  echo 'Previous ARM64 registration:'
  cat "$entry"
  docker run --rm --network none --privileged "$image" --uninstall qemu-aarch64
fi
docker run --rm --network none --privileged "$image" --install arm64
echo 'Current ARM64 registration:'
cat "$entry"
grep -qx enabled "$entry"
grep -Eq '^flags: .*F' "$entry"

# Verify execution, not only registration. The subsequent real SIP suite remains mandatory.
smoke_image='alpine@sha256:49340b346798875b5592e5d420241f2f9cfba5f47e62ebb1446a1b34734e898f'
test "$(docker run --rm --platform linux/arm64 --network none --read-only --cap-drop ALL --security-opt no-new-privileges "$smoke_image" uname -m)" = aarch64
echo 'ARM64_EMULATION: PASS'
