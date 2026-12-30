# Codex Reliability Workflow

[中文说明](README.zh-CN.md)

A portable, risk-adaptive personal workflow for complex, multi-step Codex tasks. It combines a versioned goal baseline, factual verification, risk-based triggers, and independent design/acceptance reviews. The goal is fewer consequential errors at reasonable total cost; no achieved numeric error rate is claimed.

## Workflow

- **L0**: simple questions, status and reversible, directly checkable changes; direct work and factual checks as needed.
- **L1**: bounded multi-step work; brief baseline, design, execution and verification; targeted independence when a consequential disagreement warrants it.
- **L2**: reserve full design and release reviews for consequential or hard-to-verify work. Reuse current authority for bounded reversible work inside a reviewed branch. Existing guarded calls always retain their checks.

See [POLICY.md](POLICY.md) and [WORKFLOW.md](WORKFLOW.md). Existing projects add or refresh their checklist on the next substantive session, not in a bulk migration. Missing critical evidence is UNVERIFIED. Verified errors are FAIL; review agreement is not evidence. Continue within authorized scope; ask for material user decisions and required approvals.

For selected L2 work, [the guarded CLI](GATE.md) mechanically rejects stale intent, reviewer disagreement, missing or failed evidence, and candidate changes at integrated entrypoints. L0 and ordinary L1 stay lightweight. Run `python3 -B -m unittest discover -s tests` to exercise the installed checker path and sanitized positive/negative controls.

## Continuous project supervision

For an open entrusted project, continue from actual task results rather than waiting for a status request. Prefer completion callbacks, add bounded scheduled checks only as needed and supported, and retain a private next-action receipt or verifiable resumption condition. The continuation states (ACTIVE / CHECK / REPAIR / WAIT / DECISION / DONE / NO-GO) complement the existing gates; they do not introduce a new approval workflow. See [the continuation record and premature-stop audit](WORKFLOW.md#continuous-supervision-and-recovery). A local defect is not a reason to close the entire project. This policy describes behavior; installing it does not create a scheduler or guarantee that every client or hosted platform enforces resumption.

## Install

Requires Python 3.11+ and a local Codex client supporting the documented custom-agent schema. Inspect the package before installing.

```sh
git clone https://github.com/aPuzzledCodingBear/codex-reliability-workflow.git
cd codex-reliability-workflow
python3 install.py --policy-only --dry-run
python3 install.py --policy-only
```

`--target PATH` selects a Codex home. Otherwise the installer uses `CODEX_HOME`, falling back to `~/.codex`. Start a new session or restart the client afterward; existing sessions can retain old instructions.

`--policy-only` updates the managed policy, workflow, gate guide and checker; it preserves all model, role, and other client settings. Without this option, the legacy full installer merges a marked block into global `AGENTS.md` and an existing `AGENTS.override.md`, installs nine custom roles and `reliability/WORKFLOW.md`, enables up to three child threads, and sets main/default child model to `gpt-6.2-sol` with medium reasoning. It preserves unrelated instructions and settings, including permissions, authentication, provider, MCP and plugins. Replaced files are backed up. Repeated installation is idempotent.

The complete parsed TOML is checked against exactly the intended changes. Unsupported layouts fail before writes rather than silently changing unrelated content.

## Project decisions in v2.2.1

The project owner handles technical decisions, corrections and delivery. The coordinator tracks results. This replaces automatic upward escalation for routine uncertainty and merges duplicate handoff checks into one project decision. Existing approval boundaries and guarded execution stay in place. Policy-only updates preserve installed roles, so compare the lightweight worker template separately.

In a local deployment, five fresh prompt renderings contained the updated guidance. Nine role profiles parsed and 23 isolated routing checks passed. These are deployment checks. They cannot prove that ongoing sessions reloaded, that a model judged the evidence correctly or that supervision costs fell. The portable [example](examples/project-decision/decision.py) uses synthetic inputs. It omits private adapters and logs.

Review naturally occurring decisions at days 3 and 7 from activation. Compare similar work by phase and risk. Count eligible decisions independently of receipts, distinguish incidents from repeated reminders and exclude ordinary acceptance, user choices and test calls. Track missed checks, false holds, rework, resumption and verified delivery. Report missing exposure, time or attributable cost as unknown. No effectiveness result is available yet.

## Role templates and migration

The [role settings](MODEL-SELECTION.md) cover planning, bounded work and independent review. To preserve the current main model, use the policy-only installation and separately compare and back up the nine role files before copying any desired templates. The full installer changes client defaults. If a previous manual installation appended duplicate route guidance outside the managed markers, compare it with [GATE.md](GATE.md) before retiring only the duplicate text.

The global policy routes work. [WORKFLOW.md](WORKFLOW.md) keeps evidence and recovery guidance on demand. GATE.md owns the guarded record format. This revision leaves the executable, authority checks and review counts intact. Use existing task traces to compare interventions, verified outcomes and review cost by task class. Static byte counts alone cannot measure token or cost savings.

## Multiple devices

Install on **each execution host**. Remote clients controlling a configured host use that host's configuration. This package does not automatically synchronize devices or configure remote access. Pull updates and rerun the policy-only installer on each host. Use the full installer only if the bundled model and role configuration is explicitly desired.

Hosted ChatGPT Work/web does not read local Codex files. Managed rules, project instructions and explicit overrides may affect behavior.

## Evidence, privacy and restoration

`WORKFLOW.md` defines task-local evidence: requirement → criterion → method → threshold → evidence → PASS/FAIL/UNVERIFIED. Keep runtime records private unless sharing is authorized.

Backups under `<Codex home>/reliability/backups/<timestamp>/` can contain private existing configuration: **never commit or upload them**. Raw prompt diagnostics, local verification reports, caches and task evidence are excluded. Publication review checked published sources for credentials, private paths, contact details and host-specific records; this bounded inspection is not a guarantee against every possible secret.

```sh
python3 -m unittest discover -s tests -v
python3 install.py --dry-run
```

Where supported, `codex debug prompt-input` verifies instruction discovery. Its output may contain private context; do not publish it. Some diagnostic subcommands reject `--strict-config`.

For rollback, consult the backup's `manifest.json`, restore backed-up existing files and remove only newly created files listed there. Preserve unrelated changes made since installation rather than blindly restoring old configuration.

## Reliability limits

The CLI enforces only the execution and local artifact promotion paths integrated with it. Behavioral instructions alone do not intercept tool calls, and the synthetic CI is not required merge protection. This is not a separate sandbox or a statistical certificate. Three agreeing reviewers do not establish a small error probability. Numeric reliability requires trusted outcome labels, held-out full-workflow evaluation for a defined task class, uncertainty bounds and distribution-drift checks. Track completion and abstention alongside escaped errors.

## References

- [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [Global AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Settings and environment boundaries](https://learn.chatgpt.com/docs/developer-settings)
- [Conformal Risk Control](https://arxiv.org/abs/2208.02814)
- [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296)
- [Effective harnesses for long-running agents (Anthropic, November 2025)](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)
- [Third Moment Research long-running agent case (OpenAI, October 2026)](https://openai.com/index/third-moment-research/)

No license has been selected for this initial publication; public availability alone does not grant an open-source license.

Current role settings and historical pricing evidence in [English / 中文](MODEL-SELECTION.md).

Practitioner research note: [Accountable agentic work (English)](ACCOUNTABLE-AGENTIC-WORK.md) · [中文](ACCOUNTABLE-AGENTIC-WORK.zh-CN.md). The note describes observed cases, not calibrated effectiveness.
