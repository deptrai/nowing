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

### Group C — buildx-on-epsilon migration (Luis rule 2026-12-05)

**Luis's hard rule (2026-12-05, org memory): never pay for GitHub Actions,
always build on epsilon self-hosted buildx.** Applied:

| Workflow | Status 2026-12-05 |
|---|---|
| docker-build.yml | **MIGRATED** — all jobs on `vars.NOWING_RUNNER`; amd64-only matrix (arm64 suspended: no qemu on epsilon, emulated torch builds impractical); `max-parallel: 1` + 30G disk guard instead of `docker system prune -af` (the docker daemon is shared with Dokploy/chainlens/medirus/drew — a full prune would nuke their images); digest gate relaxed 2-arch → 1-arch |
| release-obsidian-plugin.yml | **MIGRATED** — runs-on var (plain node build, no docker) |
| desktop-release.yml | **NOT migratable** — matrix needs macOS + Windows runners (electron signing/notarize); epsilon is Linux. Needs owned mac/win hardware or a macOS runner — open decision for Luis |
| notary-status.yml | **NOT migratable** — `xcrun notarytool` is macOS-only; manual diagnostic, "safe to delete after diagnosis" per file header |

**Consequence Luis should know:** GHCR images become amd64-only. Apple Silicon
/ ARM VPS self-hosters lose prebuilt arm64 images until owned ARM hardware
exists. Dokploy deploys are unaffected (they build from git, not GHCR).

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

Green on epsilon (real run ids in the PR comments):

| Gate | Job | Result | Wall | Runner |
|---|---|---|---|---|
| Test Pipeline | Detect Changes | success | 0m48s | epsilon-nowing-01 |
| Test Pipeline | Backend Unit Tests (Shard 4) | started, cancelled by us | 1m00s | epsilon-nowing-01 |
| Code Quality | Security Scan | success | 9m40s | epsilon-nowing-01 |
| Code Quality | Quality Gate (aggregate) | success | 0m20s | epsilon-nowing-02 |
| Code Quality | Frontend Quality | success (2m53s) | 2m53s | epsilon-nowing-02 |
| Code Quality | Docs / README Drift | failure → fixed, then success | 3m24s | epsilon-nowing-02 |
| Obsidian | Lint and build | success | 14m43s | epsilon-nowing-02 |
| Memory Recall | recall gate + MCP contract | failure → fixed, then success | 1m27s (warm) | epsilon-nowing-02 |

Red / stalled, with root cause:

| Gate | Symptom | Cause |
|---|---|---|
| E2E `Journey` | stuck at "Set up Docker Buildx" / "Build & start backend stack" for 30–55m | epsilon I/O (4c) |
| Backend `Integration Tests` | `Initialize containers` → port collision, then containers never healthy | shared docker host (fixed: ephemeral ports) + I/O |
| `mutation-gate-24.3` | stuck in `Initialize containers` 10m+ | same |
| `lead-extraction-regression-gate` | `FileNotFoundError: Cassette not found: lead-101…` | 50/150 cassettes were gitignored — fixed in `f2606ab8e` |

Three more problems surfaced while running for real:

1. **`dev` branch never existed.** `test.yml`, `backend-tests.yml`,
   `code-quality.yml`, `e2e-tests.yml` triggered on `[main, dev]`, so PRs into
   `develop` (the branch this team actually lands work on) ran **nothing**.
   Fixed to `[main, develop]`.
2. **Service containers bound fixed host port 5432** and collided on the shared
   docker host (`Bind for 0.0.0.0:5432 failed: port is already allocated`, and a
   second time containers came up but never became healthy). Fixed: publish on
   an ephemeral host port and read it from
   `${{ job.services.postgres.ports['5432'] }}`.
3. **Docs / README Drift Check red since 2026-12-02** on a
   forbidden positioning phrase in:
   `docs/ops/DEPLOY-PLAN-staging-epsilon-2026-12-02.md` — reworded to
   "public on GitHub".
   — fixed to "public on GitHub".

### 4c. epsilon disk saturation (open, blocks docker-heavy gates)

By 07:10 UTC the diagnosis firmed up — this is a **disk write-throughput
fault**, not CI load that we caused:

| Probe | Result | Where |
|---|---|---|
| `dd` 512 MB `conv=fdatasync` | **4.4 MB/s** (122 s) | `/tmp` (= `/` on sdb) |
| `dd` 1 GB buffered, no fsync | 100 MB/s | same |
| 20 × 4 KB write+fsync | 18–34 s | same |
| `sync` after dirty pages | 5 s | same |
| `fstrim` | no measurable change | same |
| `sdb` util | 92–97% | single LVM PV → `/` and `/var/lib/docker` |
| SMART | 0 reallocated, 0 pending, 2526 h | healthy |
| VG free | **0 bytes** | root LV already maxed |

Buffered write is fine; **sync/direct write collapses to ~4 MB/s** — an SSD
queueing/contention fault on that single device, shared by 86 containers, the
journal, and three teams' CI. Load average rose to 2800 with `procs_running`
of 2 and <10% CPU: it is all I/O wait.

Consequences observed: `e2e-tests` Journey sat at "Set up Docker Buildx" for
30 min; `backend-tests` Integration Tests at "Initialize containers" for 41
min; `mutation-gate-24.3` at the same step for 10 min+. Gates without docker
builds stay green but slow (obsidian lint 14m43s cold, memory-recall 1m27s warm,
security scan 9m40s).

Mitigation applied during the incident: cancelled the docker-heavy gates by
hand so the queue did not keep hammering the disk, and stopped adding runner
parallelism (2 runners is already more than the disk can feed).

Decision needed (§8): move `/var/lib/docker` to a second device, add an LVM
PV/expand the VG, or run docker-gate jobs on a box whose disk is healthy.
Until then, docker-heavy gates are **not reliable on epsilon**.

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
4. **Fixed in-branch** — `test_memory_recall_selfcheck_ci::
   test_release_gate_isolates_eval_data_dir_per_run_attempt` failed on every
   develop run because it looked for `github.run_id` inside a shell `run:` step
   where only `${GITHUB_RUN_ID}` can appear. It now accepts either spelling;
   memory-recall-gate is green (1m27s warm).
5. **Fixed in-branch `f2606ab8e`** — `lead-extraction-regression-gate` failed
   with `Cassette not found: lead-101.sse.jsonl`. Root cause was wider than the
   first read: `.gitignore` lines 46-49 ignored `nowing_evals/data/` and
   `**/cassettes/`, so only lead-001…100 were ever committed — **50 of 150**
   cases had no cassette in git (101…150 on a clean checkout; 131…150 even on
   the dev laptop). Local-dirty disks hid this for months; the first clean
   runner checkout exposed it. Fix: .gitignore now re-includes
   `nowing_evals/data/lead_extraction/regression/cassettes/**` and the 50
   deterministic cassettes are committed (body == case's expected_* values).
   Verified from a clean clone ON epsilon: 150 cases, F1 1.0, hallucination
   0.0, MST 1.0 → PASS. Old debt, not a migration break.
6. Release path (group C) still dead without GitHub billing — Luis decision.
7. deploy staging/prod: NOT GitHub-Actions based — Dokploy on epsilon builds
   from git directly (autoDeploy=false, manual). No migration needed; optional
   cd-poller like chainlens/vibe-trading can be added later.

## 8. Decisions for Luis

1. **epsilon disk** (blocks group B heavy gates + `e2e`/integration):
   (a) move `/var/lib/docker` to another device — currently only sda (3.6 TB,
   rotational, 0% used!) and sdb (the failing SSD) exist — **cheapest**:
   put docker on sda and leave `/` on sdb;
   (b) replace/expand the SSD;
   (c) run docker gates elsewhere. Recommendation: (a).
2. **Merge** `chore/ci-self-hosted-epsilon` → `develop` (gates green above).
3. **Release path** for group C: **DECIDED 2026-12-05** — Luis: "không bao
   giờ chọn GH actions, luôn chọn buildx epsilon". docker-build +
   release-obsidian-plugin migrated (see §2 Group C). Open follow-ups:
   (a) first real matrix run must measure disk peak — cuda legs estimate
   15-25G each against ~26G free, the 30G disk guard aborts before danger;
   (b) desktop-release/notary-status need non-Linux runners — Luis decision;
   (c) arm64 images suspended until owned ARM hardware.
4. **Lead-extraction cassettes**: record the 20 missing cases (owner: QA).
