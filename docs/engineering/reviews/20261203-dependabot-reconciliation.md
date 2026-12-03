# Security reconciliation — 2026-12-03

Read-only audit of 19 open Dependabot alerts on default branch b605fcad98cba09cf44a9d12769803f3e7142e38 against exact P22 review candidate a1e25ced5ebaa071fbb38b617a6bfadfa2edcfc5. All 19 vulnerable ranges exclude the locked successor versions. No dismissal, merge, new dependency change or production action.

| Alert | Severity | Advisory | Dependency | Main | Candidate | Result |
|---:|---|---|---|---|---|---|
| 1 | medium | GHSA-5639-2j2p-m4mx | mako | 1.4.1 | 1.4.2 | FIXED_IN_LOCK |
| 2 | medium | GHSA-xcq7-p3pf-p88h | opentelemetry-api | 1.44.0 | 1.45.3 | FIXED_IN_LOCK |
| 3 | high | GHSA-v4x8-3wr5-3wq8 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 4 | low | GHSA-9vhv-jxww-xfm5 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 5 | high | GHSA-j586-36cw-2gc2 | msgpack | 1.2.2 | 1.2.4 | FIXED_IN_LOCK |
| 6 | critical | GHSA-6q48-6c7w-9gw2 | certifi | 2026.7.22 | 2026.11.20 | FIXED_IN_LOCK |
| 7 | medium | GHSA-6627-m3xw-93mp | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 8 | medium | GHSA-m462-7rxw-wvpg | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 9 | medium | GHSA-9c4x-gm8v-wgc4 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 10 | medium | GHSA-fq56-3cx3-fjxp | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 11 | medium | GHSA-rfpc-qcw5-3pc4 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 12 | medium | GHSA-j8f7-rjxc-mr56 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 13 | medium | GHSA-cwqr-hh33-gh44 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 14 | medium | GHSA-8mx5-7m5m-r77g | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 15 | medium | GHSA-69hj-f68j-2879 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |
| 16 | medium | GHSA-mf5v-w3w3-f6cg | opentelemetry-api | 1.44.0 | 1.45.3 | FIXED_IN_LOCK |
| 17 | medium | GHSA-xcq7-p3pf-p88h | opentelemetry-api | 1.44.0 | 1.45.3 | FIXED_IN_LOCK |
| 18 | medium | GHSA-mf5v-w3w3-f6cg | opentelemetry-api | 1.44.0 | 1.45.3 | FIXED_IN_LOCK |
| 19 | low | GHSA-567q-5qvw-pf92 | filelock | 3.32.5 | 4.3.2 | FIXED_IN_LOCK |

Exact-head security run 47046485872: source/dependency and image scan jobs 144047420197 and 144047420475 PASS. Fresh pip-audit on existing local review environment returned exit 0, 110 listed packages, 109 audited and one first-party nexus-ai package not published on PyPI; zero reported known vulnerabilities. Audited versions checked against candidate lock. This is dependency evidence, not a proof of zero software vulnerabilities or a new full clean-room.

Raw evidence SHA256:
- open-alerts.json: 9267025cdd951b75c7c311dbfa75b47ec60015482adb66b648b4981d7d59e26d
- reconciliation.json: ce501ef35ad06ae34de45c453615177365fd54d64c8b70272d753eef7ac2022a
- fresh-pip-audit.json: 309c174b2fc1f7790ff2dffce1eb73066e727090a1b25b3d2fd59768482be9db
- job-144047420197.json: 501950d8f1fd42d94a7474908687cb09e46d3c2c9c2cea0a07062dfb200566db
- job-144047420475.json: c0abfae2e31401edca0f0f7b29349ef089de32a218821586c11990c38a8683cf

Remaining: retain default branch alerts until authorized integration and GitHub reevaluation; run exact successor security scans and all phase gates; no automatic dismissal. P22 remains blocked by official closure prerequisites.
