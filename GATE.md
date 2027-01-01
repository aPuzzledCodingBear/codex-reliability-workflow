# Guarded L2 execution and release

The installed checker is `reliability/gate.py` under the effective Codex home
(`CODEX_HOME` or `~/.codex`). It is for an **L2 branch**, not routine questions
or status updates. No new gate is required for L0; the existing lightweight L1
procedure remains and upgrades its affected decision when risk or scope requires.
A caller cannot select an L0 exemption in this CLI; the orchestrator routes work
before choosing an entrypoint.

## Before work: independent understanding, then design

1. The orchestrator freezes exact original user excerpts, including current
   steering, and writes a separate versioned contract. Use distinguishable
   material IDs for purpose, boundaries, exclusions, premises, criteria and
   authorization. Define each premise's falsifier and each actual acceptance
   criterion's test method, pass threshold, and failure observation. For
   example, a successful network ping cannot replace full ordered recovery.
2. The two independent reviewers get the original source first, **not** the
   proposed plan or each other’s reading. Each returns a separate initial
   interpretation receipt with verbatim source anchors. Freeze those receipts.
   Then give each the contract and plan. Both map their initial readings back
   to every material item, report missing original requirements or changed
   meanings, and judge whether the design actually tests those requirements.
   The intent review and feasibility review have different emphases; neither
   can waive a blocking finding. An omitted or uncertain original requirement
   is a HOLD, not approval by majority. Resolve it from original evidence or
   current user authority; don't treat the planner's restatement as authority.
3. The orchestrator (or trusted automation independent of the implementer)
   puts the digests of the reviewed inputs in a lock **outside** the working
   bundle. Supply the current original-request digest from the authoritative
   intake at invocation, with its current scope and revision, never from an
   untrusted candidate. When correction,
   changed permission, overturned premise, criterion substitution, or
   consequential design change invalidates the baseline, withdraw the stale
   lock and redo the affected review. Independent initial reading before
   comparison is a workflow obligation with separate receipts, not something
   the CLI can infer from timestamps or prove from hashes.

### Existing-solution-first admission in the same gate

The external lock must be owner-only (e.g. mode 0600), outside the candidate bundle, and contain `route_kind` and the canonical JSON digest `route_evidence_sha256`. Root owns its creation and adjudication; same-account access is not an identity or security boundary. The plan's `route_evidence` repeats kind, scope, revision and records purpose, gap, selected_route, why_simplest, bounded_action, budget_stop, stage and references. Each reference has relative path, SHA-256, kind (primary-source, raw-trial, prior-reviewed-plan, prior-lock), locator and relevance. Both existing design receipts include `route_check` with PASS, matching kind and evidence_sha256, and independent finding.

- `existing-probe` / `custom-probe`: probe-only stage, root stable 64-hex probe_id and prior_probe_status=none. Custom also needs an existing_outcome FAIL, INAPPLICABLE or NO_FEASIBLE_ROUTE and specific counterevidence. FAIL requires real raw trial and root adjudication. Before launching a probe, `run-design` reserves its ID atomically in the owner-only ledger. Failure or timeout still consumes the ID. A new ID requires a different reviewed purpose. The caller enforces the external timeout and cumulative budget.
- `reuse-validated` / `custom-refine`: validated-route stage, raw-trial ref, trial_outcome=PASS and root trial_adjudication binding raw_trial_sha256, outcome, prior_scope, semantic_outcome and limits; plan trial_limits must equal those limits.
- `technical-fix`: within-reviewed-route, actual raw defect, same_constraints=true, observed_defect, exact parent reviewed plan/lock refs and root parent_route binding plan_sha256, lock_sha256 and scope. Return to full original-route acceptance for release.
- `research`: research stage and method_and_falsifier tied to primary-source evidence.

The root and both design reviewers check raw trial outcomes and limits against the underlying purpose. Primary-source references are mandatory except for `technical-fix`. For a failed existing trial, bind the FAIL adjudication to the raw trial and limits just as for a successful trial. The lock binds the evidence object with the same canonical JSON encoding as the source manifest.

Probe and technical-fix paths cannot promote or pass release checks. The gate verifies bytes, structure, lock permissions and review bindings, not the authenticity or semantic truth of a document. Root and actual independent reviewers must read raw evidence. An arbitrary JSON PASS, synthetic fixture, or compliant text is not proof of real execution; enforcement covers only callers of this gate, not every execution path. Existing old locks without route evidence must be reissued before guarded progress.

## Entry points

```sh
GATE="${CODEX_HOME:-$HOME/.codex}/reliability/gate.py"
python3 "$GATE" check --phase design --bundle "$BUNDLE" --lock "$LOCK" --current-intent-sha256 "$CURRENT_REQUEST_HASH" --current-scope "$SCOPE" --current-revision "$REVISION"
python3 "$GATE" run-design --bundle "$BUNDLE" --lock "$LOCK" --current-intent-sha256 "$CURRENT_REQUEST_HASH" --current-scope "$SCOPE" --current-revision "$REVISION"
python3 "$GATE" check --phase release --bundle "$BUNDLE" --lock "$LOCK" --current-intent-sha256 "$CURRENT_REQUEST_HASH" --current-scope "$SCOPE" --current-revision "$REVISION"
python3 "$GATE" promote --bundle "$BUNDLE" --lock "$LOCK" --current-intent-sha256 "$CURRENT_REQUEST_HASH" --current-scope "$SCOPE" --current-revision "$REVISION" --destination "$REVIEWED_ABSOLUTE_DESTINATION"
```

Python 3.11+. `check` never runs work or promotes artifacts. `run-design`
only runs the plan's reviewed Python script bytes and exact argv, using the
same Python interpreter, reviewed working directory and verified files declared
as dependencies. It passes a minimal PATH, does not invoke a shell, and is not
an OS sandbox: imports/tools/undeclared or later-mutated dependencies and any
effects of the approved program remain the execution environment's responsibility.
Build a separate trusted preflight for non-Python tools if necessary; do not call
that workflow mechanically guarded unless its actual entrypoint checks first.
External actions still require their normal platform and user permissions.

`promote` is the guarded delivery path for **one local artifact** (use an
immutable archive for a multi-file bundle). It rehashes the staged bytes before
a no-overwrite atomic copy into the exact reviewed destination. Parent must
already exist, be canonical and on a filesystem supporting hard links. It
does not upload, merge or print. Use a directory under trusted control; this
is not designed to withstand hostile concurrent directory replacement. Guard downstream actions with their own
trusted integration and re-check an exact immutable artifact at handoff.

Exit **0 = PASS**, **3 = HOLD** for blockers, contradictory/stale/missing evidence
or unresolved findings, **2 = ERROR** for malformed or unreadable inputs and
unsupported filesystem operations. Both nonzero exits forbid guarded progress.
A failing reviewed child command yields HOLD and its exit code in the report.
Reviewed program output is on stderr; the gate report is one JSON line on
stdout. A release check does not prove the guarded design command was used;
a deployment requiring that must validate its independent launch receipt as a
release criterion. A result structural PASS does not claim a project or physical artifact is
effective by itself.

## Minimal JSON format

See the repository fixtures in `tests/test_gate.py` for a complete working bundle.
References use `{"path":"relative/to/bundle","sha256":"..." }`; absolute/traversal
or symlinked bundle paths are rejected. Because records are hashed as-written,
a changed byte creates a new digest. No pass criterion may use a placeholder.

- **Trusted lock:** `schema:1`, `scope`, `revision`, `current_intent_sha256`,
  refs `contract`, `plan`, `intakes` and `design_reviews`, each the last two
  keyed by `intent` and `feasibility`. Release adds refs `candidate`,
  `results` and `release_audits` (roles `coverage` and `evidence`).
- **Contract:** `scope`, `revision`, `current_source`, `sources` (ID→ref,
  with exact original text files), and `items` (ID→kind, statement, anchor).
  Anchor is `{"source":"source-ID","quote":"verbatim excerpt"}`. Kinds:
  `objective`, `boundary`, `exclusion`, `premise`, `criterion`,
  `authorization`. Premises require `falsifier`; criteria also require
  `method`, `threshold`, and reciprocal `targets` (its own ID and the material
  items it actually examines). Project-specific coverage (e.g., all numbered parts)
  must be represented by material IDs or a frozen population verified by a
  separate domain checker; the generic gate cannot derive a bill of materials.
- **Plan:** `contract_sha256`, `author`, `implementer`, `coverage` for every
  material ID (how, limits, list of original criterion IDs), `execution`
  (interpreter `gate-python` with `interpreter_sha256` of the active Python
  binary, cwd `.` or a relative directory with a
  `cwd_marker` file ref in it, script ref, argv and explicit input refs),
  and absolute `release_destination` in the private record.
- **Initial intake:** role, reviewer, distinct receipt, `status`,
  `current_intent_sha256`, `source_manifest_sha256` (SHA-256 of the complete
  `sources` object as UTF-8 canonical JSON with sorted keys, no added whitespace
  or ASCII escaping), and independent `interpretations` (ID→kind, meaning and
  exact source anchor). **Design comparison:** same role/reviewer with a new
  receipt, `contract_sha256`, `plan_sha256`, `intake_sha256`, and a
  `comparisons` entry for every contract ID: independent interpretation IDs
  it maps to, reason, status. Every initial interpretation must be accounted for once and anchored to
  the corresponding material item. Plan coverage and frozen criterion targets
  must be reciprocal, preventing an unrelated proxy from supplying coverage.
- **Results:** `contract_sha256`, `plan_sha256`, `candidate_sha256` and one
  `criteria` result for every declared criterion, without extras. PASS needs a
  concrete `result` and at least one observed evidence ref with a `locator`
  (e.g., actual command transcript lines or manifest location). A file can
  cover multiple criteria only with their own location and observed result.
  FAIL and UNVERIFIED need a reason and both stop release.
- **Release audits:** separate fresh reviewers distinct from planner, implementer
  and design reviewers, with new receipt, role, `contract_sha256`,
  `plan_sha256`, `candidate_sha256`, `results_sha256`, overall `status` and
  coverage of every actual `criteria` result (finding and status). One auditor
  checks original scope coverage against the artifact; the second checks the
  measurements, source and reproducibility against it. Do not convert an
  isolated successful subtest into a full PASS.

## What is actually enforced

The CLI checks structure, source anchors, bindings, byte integrity, item
coverage and unresolved statuses; it does not prove semantic truth, stakeholder
intent, adequate falsification, reviewer identity, genuine independence or
user authorization merely because a file asserts them. Review/authority
provenance and current revision must come from the orchestrator or a protected
service independent of the bundle author. Supplying a previously valid lock
and also lying about which request is current is outside the checker's trust
boundary; a trusted launcher must derive the current digest independently.
Keep original user records, manifests, absolute paths and receipts private.

Installed global instructions route L2 work to guarded entrypoints. They don't
intercept arbitrary editor, browser, MCP, message or server calls. Repository
CI runs synthetic regressions only; it is not an enforced GitHub merge policy.
An adopting repository must attach a trusted required status or deployment
check to the real release action and protect the gate implementation and
authority source where bypass matters. Do not add private work bundles to a
public PR.

## Risk-proportionate entrypoint boundary

Ordinary actions outside a guarded entrypoint may reuse a current reviewed parent only within its reversible scope, acceptance and budget. An existing guard remains mandatory. A failed gate cannot be relabeled as routine. Scope expansion, new authority, changed constraints or consequential design changes require renewed review of the affected decision.
