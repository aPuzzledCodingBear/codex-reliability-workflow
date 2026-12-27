# Managing agentic work when use and retraining are decoupled

**Status: personal practitioner research note, descriptive evidence only.** This is not a claim of novelty, general reliability, or peer-reviewed effectiveness.

I developed this as a personal exploration of agentic work, on my own time, using my own equipment and funds. All named cases are my independent personal projects; no employer resources, code, confidential information or work projects are part of this study. I directed and experimented with AI agents, rather than claiming to have manually implemented every artifact.

During a roughly six-month personal exploration of agentic workflows, I moved from comparatively bounded sequential work in June and July 2026 to longer, concurrent personal projects as persistent assistants such as Dot entered my workflow. Earlier questions about review effort and end-to-end goal drift became questions about accountability and continuity at higher delegation complexity. The frozen December sample below is a narrower retrospective evidence window, not six months of independently labeled observations.

## Problem and hypothesis

A human learns during work: experience, performance feedback and incentives may change later behavior. In many deployed LLM workflows, the operator invokes a pretrained model without updating its parameters; role/context and external memory can change, but direct weight training is separate. Traditional software also has failure modes, including nondeterminism, so neither "all previous tools are deterministic" nor "all management is reward/punishment" is a defensible universal assertion. The narrower question matters: how can a fallible agentic system deliver accountable work without assuming persistent intrinsic incentives, online model retraining, or a human rechecking every intermediate result?

My working hypothesis is to make accountability a property of the surrounding system: durable original intent, evidence-bound authorization, proportionate acceptance, targeted recovery, and actual continuation. The desired output is a deliverable whose claims can be investigated and repaired; a completed subtask is not completion of the entrusted goal. Acceptance, execution, and responsibility for remediation must remain distinct.

## What has been built

The repository includes risk-based instructions (L0/L1/L2), independent design and release reviews anchored to original requirements, a Python gate that binds inputs/outputs and blocks stale authorities and failed/missing evidence at integrated entrypoints, and explicit continuation states and private evidence templates. A route gate distinguishes existing-solution probes, constrained repair, research and consequential refinement. It is not a universal tool interceptor, sandbox, or guarantee of semantic truth. I am refining the policy so low-risk reversible internal actions do not automatically inherit whole-project review latency while existing hard guards and release conditions remain intact.

## Real observed failure examples (anonymized, selected for description)

- **Goal substitution / validation proxy:** an independent enterprise-research project (TSMC as a public-information case study) drifted toward forecasting scores. The correct question was tracing falsifiable mechanisms through operating results and financial feedback. A score is not proof of whole-company understanding.
- **Overcomplexity / misplaced premise:** a small mechanical motion problem in Desktop Dot (桌面点仔) was escalated into a much more complex protection mechanism. Restoring the original acceptable outcome enabled simpler alternatives. A subsequent offline interface diagnostic took 8.86 s; the enclosing observed work turn took about 201 s including execution, validation and reporting. This is a concrete reason to measure orchestration overhead; it is not evidence that review time equals the difference or that a new policy saves it.
- **Acceptance escape / fabrication parameter regression:** the Goggle Lite fabrication project loaded with 2 walls instead of the intended 5 and 15% rather than 35% infill. Comparing the actual sliced output with the reviewed settings caught the mismatch before submission. Correcting the project configuration restored the intended values. The digital check does not establish physical strength.
- **Progress proxy / repair:** a Virtual Lives (虚拟活人) character's walking trial reached 1.274 m at 0.788 m/s but failed naturalness because of visible clothing/pose defects. A targeted follow-up preserved speed and distance and reduced final knee flexion from approximately 44°/38° to 25°/29° and removed visible sleeve exposure, while a stop-motion issue worsened. Overall acceptance remained HOLD. This illustrates local improvement without falsely promoting the full result.
- **Handoff and continuation:** project workers repeatedly stopped after a failed notification path or after a review-ready artifact, although another authorized action existed. The supervising process independently inspected recorded results and dispatched work. This establishes an observed failure and recovery, not a rates estimate.

## Evidence status

An internal frozen source-routing inventory contains 1,008 work-event rows, 1,731 chat-index rows, and 134 reachable commits in a bounded observation interval. These are source counts, not independent issues, tasks, or successful deliveries. Coverage is partial, source overlap and leakage are possible, and known examples are calibration-only. Independent original-intent/exposure labels are pending; per-task token attribution is unavailable. No rate, speedup, return on investment, or comparison against a baseline is inferred from these figures. Private sources, identifiers, project details and raw conversations are not published. The numerical case summaries are descriptive, not a repeatable population-level dataset.

## Proposed assessment

Freeze task-level acceptance and comparable cohorts before looking at held-out outcomes. Compare prior guidance and proportionate control under matching scope, risk and models. Record goal fulfillment, pre-delivery detection/escaped failures, false holds, rework, user corrections/chases versus actual material decisions, actual elapsed and tool/review time separately, token usage only when attributable, and completed useful outputs. Evaluate whether a management intervention reduces total delegation cost rather than merely producing another compliance artifact. Keep known failures separate from held-out evaluations and report incomplete work/abstention. No effectiveness claim until this test is completed.

## Research context

- [Recovery blocks, Randell (1975)](https://ieeexplore.ieee.org/document/6312842/): partial recovery and acceptance.
- [Why Do Multi-Agent LLM Systems Fail? (NeurIPS 2025)](https://arxiv.org/abs/2503.13657): specification, coordination and verification failures.
- [AI Control (ICML 2024)](https://proceedings.mlr.press/v235/greenblatt24a.html): controls with an untrusted model.
- [Agent Workflow Memory (ICML 2025)](https://proceedings.mlr.press/v267/wang25bx.html): learning reusable routines without weight updates.
- [Auditable Agents (2026 preprint)](https://arxiv.org/abs/2604.05485): evidence and detect/enforce/recover.
- [Soteria (2026 preprint)](https://arxiv.org/abs/2611.17880): verified plans with runtime enforcement.
- [Agentic Business Process Management: A research manifesto (2026)](https://doi.org/10.1016/j.is.2026.102738): governance of autonomous process-aware agents.

Related mechanisms have substantial prior art. The value of this study will depend on its actual findings and whether independent practitioners can reuse the workflow at reasonable cost, not on claiming first discovery.
