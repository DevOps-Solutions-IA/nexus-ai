# A06 — reproducible AMD64-host ARM64 emulation profile

Review-only proposal pending A06.1 full SIP results, exact-head validation and independent review.

The historical clean-room run used Docker 29 and distro QEMU 8.2.2. The previous green GitHub run used QEMU 10.2.3. The pinned image and version are taken from the actual green CI log, not a moving tag. Clean-room formerly registered a floating binfmt image after pytest and suppressed installation failures. Registration must precede fixture builds and tests.

Run only in an authorized idle dedicated Linux AMD64 QA VM with a local Docker daemon. Explicitly confirm exclusive access and preserve existing logs/volumes before starting. The host-scoped registration changes only ARM64 binfmt; no production or shared-host use. The script fails closed on an absent opt-in, wrong daemon/platform, active detected test/build jobs, version mismatch, failed registration or failed ARM64 execution. The operator remains responsible for excluding concurrent work; process checks alone are not a lock. On failure preserve output and diagnose; do not disable guards.

For a fresh isolated clean-room invocation: set NXS_CLEAN_ROOM_DEDICATED_LAB=1 and run bash scripts/clean-room.sh. This workflow deliberately cleans its own venv and Compose project volumes; never use it against a previous evidence project or shared database. Archive fixture build metadata, exact SHA, log, exit status and CI results. ARM64 emulation is not native capacity evidence. CI uses the same digest via the existing pinned setup action. No production feature, phase state or gate changed.
