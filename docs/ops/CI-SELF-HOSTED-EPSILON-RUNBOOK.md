# CI/CD Self-Hosted Migration — Epsilon Runbook (2026-12-03)

Owner: NowingPO. Scope: migrate `deptrai/nowing` CI off GitHub-hosted Actions
(billing exhausted — jobs die after 2–3s) onto self-hosted runners on server
**epsilon**. Status: active pilot, runner label `self-hosted` selected per-repo
via variable `NOWING_RUNNER`.

## 1. Architecture

- GitHub Actions workflows stay **unchanged in structure** — every job's
  `runs-on` is `${{ vars.NOWING_RUNNER || 'ubuntu-latest' }}`.
- Repo variable `NOWING_RUNNER=self-hosted` → all migrated jobs land on the
  self-hosted runner(s) registered to `deptrai/nowing` on epsilon.
- Unset/blank the variable (or set it to `ubuntu-latest`) → jobs fall back to
  GitHub-hosted runners instantly. **This is the rollback switch.**
- Runner service on epsilon: systemd units `actions.runner.deptrai-nowing.epsilon-nowing-*.service`
  running as user `epsilon` (in `docker` group — required for service
  containers + docker-compose e2e).
- Runner install dirs: `/home/epsilon/actions-runner-nowing[-NN]/`, workdir `_work`.

## 2. Workflow classification (18 files)

### Group A — PR/push blocking, migrated to epsilon NOW
| Workflow | Jobs | Trigger | Notes |
|---|---|---|---|
| test.yml | 9 (lint, unit×4 shards, integration, contract, frontend-build, burn-in, report, gate) | push+PR main/dev, dispatch, weekly | core pipeline |
| backend-tests.yml | 4 | PR main/dev | overlaps test.yml backend jobs |
| code-quality.yml | 7 | PR main/dev | pre-commit, security, biome, docs-drift |
| e2e-tests.yml | 1 | PR main/dev + dispatch | docker-compose stack + Playwright, 30min timeout |
| obsidian-plugin-lint.yml | 1 | push/PR ** (path-filtered) | trivial lint |

### Group B — heavy gates, migrated (run on demand / schedule / path-filtered)
| Workflow | Trigger | Resource risk |
|---|---|---|
| mutation-gate.yml | weekly + dispatch | heavy (cosmic-ray, 360min timeout) |
| mutation-gate-24.3.yml | push+PR develop/main/dev (path-filtered) | heavy, 360min |
| chainlens-research-mutation-gate.yml | push develop + weekly | heavy, 120min |
| chaos-gate.yml | PR path-filtered + dispatch | 300s stress + docker build |
| jev-eval-gate.yml | PR path-filtered + dispatch | hermetic cheap; live-gate paid manual |
| lead-extraction-regression-gate.yml | PR path-filtered + dispatch | hermetic cheap |
| memory-recall-gate.yml | PR main/develop + dispatch | hermetic cheap |
| memory-recall-release-gate.yml | dispatch only | hits live backend, manual |
| chat-regression-gate.yml | dispatch only | manual |

### Group C — stays GitHub-hosted (needs GitHub infra; currently broken until billing refilled)
| Workflow | Why |
|---|---|
| docker-build.yml | buildx multi-arch, pushes GHCR |
| desktop-release.yml | matrix macOS/Windows signing + notarize |
| release-obsidian-plugin.yml | creates GitHub release |
| notary-status.yml | macos-latest only |

**Consequence: releases are blocked until either (1) deptrai billing refilled,
or (2) a later migration of docker-build onto epsilon buildx (x64 only — arm64
needs qemu, slow). Luis must decide.**

## 3. Security posture (public repo!)

- Repo is PUBLIC. Fork PRs execute arbitrary code on the runner host.
- Mitigation applied 2026-12-03: fork-pr-contributor-approval =
  `all_external_contributors` (every outside PR needs a maintainer to click
  "approve and run" before ANY workflow runs).
- Residual risk: a maintainer approving a malicious fork PR runs its code on
  epsilon (docker socket access!). Rule: only approve after reading the diff;
  never approve PRs that touch `.github/workflows/`, docker files, or shell
  scripts from unknown contributors. Consider moving runner into a disposable
  VM later (no docker socket, no tailnet secrets).
- Runner registration token + `.gh-token` style secrets live ONLY on epsilon,
  root/epsilon-owned, never committed (repo is public).

## 4. Capacity — measured on epsilon (2026-12-03, cold)

| Metric | Value | Notes |
|---|---|---|
| `uv sync` cold (514 pkgs incl. torch) | 8m17s wall, peak RSS 172MB | network-bound download |
| `pytest -m unit` (partial, -x) | 18m31s wall, peak RSS 1.86GB | collection ~6-7min (torch/transformers import) |
| server | 24 cores / 46GB RAM / 99GB free disk | shared with Dokploy, chainlens staging, posthog, medirus, drew staging, other teams' CI (users ghrunner, drewci) |

Observed: concurrent cold CI (3+ pnpm installs + pytest + uv) pushed load
average to **140+ on 24 cores** — machine became SSH-unresponsive for minutes.
`timeout-minutes` in workflows (lint 10m, unit 20m, e2e 30m) are tuned for
warm GitHub runners; cold self-hosted runs time out. After caches warm
(actions/cache works on self-hosted), times drop sharply.

### 4b. Job-level samples (PR #17, 2026-12-03)

| Gate | Job | Result | Wall |
|---|---|---|---|
| Code Quality | Security Scan | success | 9m40s |
| Memory Recall | recall gate + MCP contract | failure (pre-existing test bug) | ~13m |
| Backend | Integration Tests | failed to initialize containers | ~25m then hung |
| E2E | Journey | Build & start backend stack | >55m, never finished |

Two more problems surfaced while running for real:

1. **`dev` branch never existed.** `test.yml`, `backend-tests.yml`,
   `code-quality.yml`, `e2e-tests.yml` triggered on `[main, dev]`, so PRs into
   `develop` (the branch this team actually lands work on) ran **nothing**.
   Fixed to `[main, develop]`.
2. **Service containers bound fixed host port 5432** and collided on the shared
   docker host (`Bind for 0.0.0.0:5432 failed: port is already allocated`, and a
   second time containers came up but never became healthy). Fixed: publish on
   an ephemeral host port and read it from
   `${{ job.services.postgres.ports['5432'] }}`.

### 4c. epsilon disk saturation (open, blocks heavy gates)

Load average above 700 with <4% CPU utilization — the queue is **I/O wait**,
not compute. Evidence gathered 05:45–05:55 UTC:

- `vmstat` shows `wa` 26–33% with ~740 processes in `D` state, almost all
  `runc` / `sh` / shell children of docker exec calls.
- `sdb` (the single LVM PV backing `/var/lib/docker`) at **92% utilization**,
  60 write ops/s, 6.7 MB/s.
- Kernel: `dockerd blocked for more than 368/491 seconds` (`hung_task`).
- `dockerd` has written **320 GB** lifetime; `systemd` journal 112 GB.
- Logs (152 MB journal) and free space (59 GB of 217 GB, **0 bytes PV free**)
  are not the cause; it is saturated write throughput on one disk shared by
  86 running containers plus 3+ teams' CI.

Consequence: jobs that build docker images on the box (`e2e-tests`,
`backend-tests` integration with service containers, `chaos-gate`) effectively
stall. Until this is resolved, treat them as schedule-only or move their
docker work off epsilon.

## 5. Operations

### Check runner status
```
ssh epsilon 'systemctl status "actions.runner.deptrai-nowing.*" --no-pager | grep -E "●|Active"'
gh api repos/deptrai/nowing/actions/runners --jq '.runners[] | "\(.name) \(.status) busy=\(.busy)"'
```

### Restart / stop runners
```
ssh epsilon 'sudo systemctl restart actions.runner.deptrai-nowing.epsilon-nowing-01.service'
```

### Add a runner (parallelism)
```
TOKEN=$(gh api -X POST repos/deptrai/nowing/actions/runners/registration-token --jq .token)
ssh epsilon
mkdir ~/actions-runner-nowing-0N && cd ~/actions-runner-nowing-0N
curl -fsSL -o r.tgz https://github.com/actions/runner/releases/download/v2.338.2/actions-runner-linux-x64-2.338.2.tar.gz
tar xzf r.tgz && rm r.tgz
./config.sh --unattended --url https://github.com/deptrai/nowing --token "$TOKEN" \
  --name epsilon-nowing-0N --labels self-hosted,linux,x64,epsilon,nowing --work _work
sudo ./svc.sh install epsilon && sudo ./svc.sh start
```
Max recommended: 2–3 runners on epsilon given the 46GB shared box. Each backend
pytest job peaks ~2GB RSS + a postgres service container; e2e adds a full
docker-compose stack + Playwright browsers.

### Clean runner workspace disk
```
ssh epsilon 'rm -rf ~/actions-runner-nowing/_work/nowing/nowing && docker system prune -f'
```

## 6. Rollback

**Instant (no code change):**
```
gh variable delete NOWING_RUNNER -R deptrai/nowing
# or: gh variable set NOWING_RUNNER -R deptrai/nowing -b ubuntu-latest
```
→ next queued jobs go back to GitHub-hosted runners (need billing refilled).

**Full:** revert commit `3fe468068` (branch `chore/ci-self-hosted-epsilon`)
and delete the runners:
```
ssh epsilon 'for s in actions.runner.deptrai-nowing.*.service; do sudo systemctl stop "$s"; sudo systemctl disable "$s"; done'
# plus ./config.sh remove --token <fresh token> in each runner dir to unregister from GitHub
```

## 7. Known issues / open items

1. Two runners live (`epsilon-nowing-01`, `-02`). `test.yml` alone has 9
   jobs; a single push queued 4 test jobs and the queue passed 44 min.
   Mitigation: every workflow already carries a concurrency group on its ref
   with `cancel-in-progress` (a new push supersedes the old run). Raising to
   3–4 runners is not advised on this disk — see 4c.
2. Cold-cache runs hit workflow `timeout-minutes` (observed: Lint cancelled at
   exactly 10min before the bump). Ceilings raised: lint/unit/integration/
   contract 40m, frontend-build 25m, e2e 45m.
3. **Disk saturation on epsilon blocks docker-heavy gates** (4c). Not a
   nowing-config issue; needs disk work or a separate box — **escalated to
   Luis / ChainOps**.
4. One PR-blocking gate is red for a **pre-existing bug on develop**, not the
   migration: `nowing_evals/tests/suites/test_memory_recall_selfcheck_ci.py::
   test_release_gate_isolates_eval_data_dir_per_run_attempt` asserts a step in
   `memory-recall-release-gate.yml` computes `EVAL_DATA_DIR` from
   `github.run_id`; the workflow now uses `${GITHUB_RUN_ID}` shell vars, so the
   literal check fails (the `skipif` guard only checks `github.run_attempt`).
   Fix the assertion (or the workflow) in a separate PR — flagged for QA.
5. Release path (group C) still dead without GitHub billing — Luis decision.
6. deploy staging/prod: NOT GitHub-Actions based — Dokploy on epsilon builds
   from git directly (autoDeploy=false, manual). No migration needed; optional
   cd-poller like chainlens/vibe-trading can be added later.
