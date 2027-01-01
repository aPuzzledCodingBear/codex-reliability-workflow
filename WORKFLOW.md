# Reliability workflow v2.2.1

Use the L0/L1/L2 guidance in the active global `AGENTS.md` or `AGENTS.override.md`. L0 needs no record. A short goal and verification note usually suffice for L1. Read the relevant section below for complex tasks. [GATE.md](GATE.md) defines the guarded L2 contract and entrypoints.

## Keep one authoritative record per fact

Reuse existing private project records or a task-local evidence directory. Avoid copying source text into every view. Share only authorized, sanitized material. Refresh active projects on substantive resumption without migrating dormant ones.

| Record | Owns | Other records reference |
| --- | --- | --- |
| Original sources and versioned baseline | Exact request, updates, authority, constraints, exclusions, premises and falsifiers, acceptance methods and thresholds | Source location, requirement ID and current revision |
| Frozen plan | How to meet each requirement, dependencies, write ownership, reviewed route, next bounded action, cumulative budget, stop condition and rollback | Baseline and decision IDs |
| Observed results | Actual candidate identity, method used, result and evidence location for each criterion | Frozen plan and artifact revision |
| Independent reviews | Initial interpretations, comparisons, findings, impact, reproduction and unresolved gaps | Reviewed inputs and distinct receipts |
| Event log | Actual dispatches, material changes, invalidations, decisions and recovery | Evidence, authorization and action references |

Keep original sources separate from the implementation plan. Use the guarded contract as the acceptance baseline where applicable. Maintain required machine records and separate external authority. Derive progress, decision and continuation summaries from existing evidence when possible. Record observed receipts after execution in the event log without editing a frozen plan.

## Verification and correction

Before a consequential choice, identify the gap against the original goal and the simplest viable existing solution. Use primary evidence to justify extra complexity. Set a bounded trial and a stop condition. Preserve the parent authority, scope, cost ceiling and rollback for routine in-branch fixes. Check the changed behavior and relevant regressions. Return material changes to the affected review.

For each critical claim, compare the observed result with the predeclared criterion. Use PASS, FAIL or UNVERIFIED. Record what a subtest cannot show. Follow the actual artifact through integration and normal use. If the candidate is an archive, verify its identity and the reviewed member against the delivered bytes. Distinguish digital checks, observed execution and physical acceptance. If the checker conflicts with credible evidence, examine both before revising either.

Reviewers inspect originals and the exact version independently before comparing opinions. Disclose indirect evidence, inaccessible originals or missing runtime metadata. Use separate findings for semantic fit and independent reproduction. Record supported resolutions and recheck affected results. Avoid destructive validation on live systems.

### Critical upstream evidence handoff

At a consequential transformation, reuse existing checks first. Freeze expected identities outside downstream control. Verify the actual output against source, header, entity, coordinate, unit, period, cutoff, version and value as relevant. Reconcile ratio operands under the same scope. Carry forward each critical ID or document an independently supported correction or exclusion. Hold only dependent conclusions when material evidence is missing. This optional check adds no universal gate.

## Continuous supervision and recovery

At an L2 handoff, consequential choice or substantive resumption, the project owner reconciles the original goal, authorization and latest evidence. Reuse one existing project record or its adapter. Connect the criterion and remaining gap to the actual evidence revision, proposed route and budget stop. Distinguish local progress from full delivery. A coordinator relays this decision. External lock adjudication remains with the designated authority.

For example, a faster parser can close a timing probe while missing rows still block delivery. Inspect one failing batch under the existing budget before expanding the route. If a user closes that scope, stop immediately and keep unverified claims open. A stale receipt sends only the affected decision back for repair. The [offline example](examples/project-decision/decision.py) illustrates these distinctions without executing work or granting release. The installer does not install a runtime hook. Keep one current view per ongoing project, splitting out independently blocked branches only as needed. Include the responsible owner, last verified result, next action and receipt or concrete resume condition. Preserve the stop condition and rollback point.

| State | Required action or evidence |
| --- | --- |
| ACTIVE | Verify accepted dispatch or running work. Retain the receipt. |
| CHECK | Inspect the actual result now and decide what follows. |
| REPAIR | Start an authorized correction and targeted regression. Diagnose repeated failure without new evidence. |
| WAIT | Name the dependency, owner and verifiable resume condition. Check independent branches. |
| DECISION | Explain the material choice or required approval, alternatives and consequences. Respect explicit pauses. |
| DONE | Confirm all critical requirements for the original goal with evidence. |
| NO-GO | Record cancellation or evidence that no meaningful authorized option remains, valid artifacts and reopening conditions. Count separately from success. |

CHECK and REPAIR need action or a genuine blocker. A failed branch alone cannot close the project. Prefer completion events. If a callback fails, verify actual state before retrying. Use bounded recovery checks only when supported and necessary. Cancel redundant checks at resolution. A scheduled check confirms scheduling only. If resumption is unavailable, disclose that limit and leave a recoverable handoff. A status request alone does not restart review.

## Measuring premature stops and unnecessary user intervention

Use existing traces from comparable, naturally occurring tasks. Group by risk, stage and confirmed loaded version. Keep model and effort requests separate from confirmed runtime. Missing evidence stays UNKNOWN. A missing receipt alone does not establish a premature stop.

For compatibility, classify transitions as A accepted, B real dependency or decision, C tool failure, D executable work left without dispatch or a resume path, E observed autonomous continuation, N cancellation or terminal no-go, or UNKNOWN. Separate user corrections and chases from new information, physical inputs and substantive choices. Count incidents separately from interruptive turns. A nudge followed by progress can challenge a claimed blocker without establishing causation.

Compare verified useful outputs across all attempts, escapes, interceptions, false holds, unique reviewer findings, rework and user effort. Separate result-to-action delay, tool time, review latency, wall time and attributable usage. Keep incomplete and failed cases. Change one factor at a time, retain historical cases for calibration and reserve independent outcomes for evaluation. Do not rerun live work solely for metrics. Reliability remains uncalibrated without trusted outcomes and comparable exposure.
