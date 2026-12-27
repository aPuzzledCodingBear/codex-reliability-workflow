# Codex Reliability Workflow

[中文说明](README.zh-CN.md)

A portable, risk-adaptive personal workflow for complex, multi-step Codex tasks. It combines a versioned goal baseline, factual verification, risk-based triggers, and independent design/acceptance reviews. The goal is fewer consequential errors at reasonable total cost; no achieved numeric error rate is claimed.

## Workflow

- **L0**: simple questions, status and reversible, directly checkable changes; direct work and factual checks as needed.
- **L1**: bounded multi-step work; brief baseline, design, execution and verification; targeted independence when a consequential disagreement warrants it.
- **L2**: delegated projects, dependent stages, hard-to-verify or high-impact decisions; risk assessment → versioned first-principles checklist → design → parallel design review → execution → parallel execution audit → delivery. Two independent viewpoints at each gate; a third counterexample review when justified. Check original intent at initiation/resumption, design release and final acceptance. Factual anomalies trigger local source checks; changed goals, contradicted assumptions or proxy-as-acceptance trigger a focused first-principles review, then redesign only when needed.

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

`--policy-only` updates only the versioned policy and evidence workflow; it preserves all model, role, and other client settings. Without this option, the legacy full installer merges a marked block into global `AGENTS.md` and an existing `AGENTS.override.md`, installs nine custom roles and `reliability/WORKFLOW.md`, enables up to three child threads, and sets main/default child model to `gpt-6.2-sol` with medium reasoning. It preserves unrelated instructions and settings, including permissions, authentication, provider, MCP and plugins. Replaced files are backed up. Repeated installation is idempotent.

The complete parsed TOML is checked against exactly the intended changes. Unsupported layouts fail before writes rather than silently changing unrelated content.

## Models

| Role | Requested model | Reasoning |
| --- | --- | --- |
| Main orchestrator / worker | `gpt-6.2-sol` | medium |
| Difficult planner | `gpt-6.2-sol` | high |
| Plan / acceptance / enhanced reviewers | `gpt-6.2-astra` | high |
| Narrow low-risk worker | `gpt-6-luna` | medium |
| Visual / computer-use specialist | `gpt-6.1-terra` | medium |

These are requested settings, not proof of model access. If a model is unavailable, explicitly choose an available replacement and update `POLICY.md` and the role TOML files before reinstalling. If changing the main/default child model, also update its settings and semantic-preservation expectations in `install.py`. Do not silently downgrade reviews. Names and supported settings may change between client releases.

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

Model selection and dated pricing evidence: [English / 中文](MODEL-SELECTION.md).

Practitioner research note: [Accountable agentic work (English)](ACCOUNTABLE-AGENTIC-WORK.md) · [中文](ACCOUNTABLE-AGENTIC-WORK.zh-CN.md). The note describes observed cases, not calibrated effectiveness.
