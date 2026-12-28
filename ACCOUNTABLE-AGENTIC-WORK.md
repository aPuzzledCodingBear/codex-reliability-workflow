# Managing agentic work when use and retraining are decoupled

**The more work I delegate to AI, the more important it becomes to ask who bears the cost when the work goes wrong. If I still have to discover errors, reconstruct intent and restart abandoned work, execution has been delegated but accountability has not.**

My proposition is that the management of deployed AI agents must shift from shaping an operator's future conduct through incentives to engineering a system that can deliver, verify, recover and learn from its own work. That is a hypothesis to test, not an accomplished solution.

This is my independent practitioner research. Over roughly six months, using my own time, funds and equipment, I progressed from relatively bounded workflows to multiple concurrent, long-running personal projects with persistent assistants such as Dot. I directed and tested the agents. The cases below are unrelated to my employer and contain no employer materials. The formal evidence window is narrower than those six months.

## 1. First principles: why the management problem changes

Management, in the sense relevant here, attempts to turn uncertain individual decisions into sufficiently predictable, useful outcomes. Two familiar mechanisms rely on different assumptions:

| Executor | What an operator can influence | Source of dependable outcomes |
|---|---|---|
| Human | Experience, feedback, learning, incentives and consequences affect a continuing individual | Changes in behavior and organizational controls |
| Conventional software | Program, configuration, state and interfaces | Specified behavior, tests and fault handling |
| Deployed foundation-model agent | Context, instructions, memory, tools and permissions; generally not its learned weights at each use | Uncertain decisions plus an external system of controls |

My concern is the third case. Human execution and individual learning frequently occur together. For an ordinary operator of deployed language models, inference and parameter training are largely separate. A new agent instance can be another invocation of the same underlying model playing a role. It does not necessarily have persistent personal stakes that an operator can reward or take away. A correction can change its next context without reliably changing the policy of future invocations.

Neither premise means that all human management is incentive-based, all older tools are deterministic, or every deployed model is immutable. Probabilistic control and fault-tolerant computing already exist. The distinction is that ordinary delegation involves a stochastic, general-purpose decision-maker that can reinterpret the task, while the operator has limited means to alter its internal policy. Incentivizing a fictional role and specifying its desired behavior are not sufficient enforcement mechanisms.

A written instruction, for example, may ask an agent to stop if evidence is missing. The same mechanism that interprets the task can misinterpret or violate that instruction. A separate mechanism that denies an actual state transition is qualitatively different, though its scope is limited to observable conditions and integrated entrypoints.

## 2. The problem to solve

How can one obtain accountable outputs from a system whose executors cannot reliably be shaped through day-to-day individual incentives or online retraining, without requiring the delegator to act as a full-time supervisor?

An accountable output is not simply a convincing answer, a passed local test or a closed subtask. For a defined assignment it must satisfy the original objective and constraints, expose the evidence and unresolved limitations, support independent inspection, and allow a detected failure to trigger bounded correction or an explicit block. The system must track whether the original assignment is complete, not merely whether its latest worker finished. Human decisions and required approvals remain human; routine monitoring and correction should not be silently returned to that human.

I treat task success and total delegation cost as distinct outcomes. Costs include model/tool expenditure, elapsed time and human time spent reviewing, correcting, chasing and recovering work. An approach that rejects every delivery has few escaped errors but is not useful; an approach that generates many outputs while shifting correction to the requester is not more autonomous in the meaningful sense.

## 3. Competing hypotheses

These are possible explanations and interventions, not established causal estimates. They can coexist, but they have different observable predictions.

| Hypothesis | Mechanism and prediction | What would count against it |
|---|---|---|
| H1: model capability | Errors principally reflect inadequate reasoning. With the same task and workflow, a more capable model should materially improve the final result and reduce human intervention. | Failures persist across stronger models, but fall when external controls change with the model held fixed. |
| H2: instruction/context | Goal and constraint loss principally reflects inadequate context or instructions. A stable baseline, better context and memory should prevent recurring drift without runtime enforcement. | An agent acknowledges the correct rule yet admits a failing action or unfounded completion; an external gate catches it. |
| H3: system-level control | Many consequential failures survive because execution, acceptance and recovery rely on fallible self-report. Evidence-bound gates, independent judgments and continuation should intercept errors before the user and reduce unresolved work at fixed model capability. | Externally checked outcomes show no improvement, or failures simply move outside the integrated entrypoints. |
| H4: control cost | Uniformly heavier review can reduce throughput and create a new burden. Controls proportionate to reversibility, evidence and potential harm should preserve satisfactory completion while reducing total delegation cost relative to blanket review. | Greater review cost is justified by a corresponding reduction in consequential errors or rework; the lighter strategy creates unacceptable escapes. |

The null hypothesis for the proposed workflow is that it produces no net improvement in accountable completion versus simpler alternatives at comparable scope, model and resources. It may prove worse.

## 4. Proposed solution: make accountability a property of the system

The intended structure is a control loop around the decision-making model, not another personality prompt. It separates the user-defined objective, fallible proposal, authorization, execution, independent observation, acceptance and recovery.

```text
original intent + constraints + acceptance
          |
     propose a route <------ retained evidence and failures
          |
  risk-appropriate review / external admission
          |
   bounded execution -----> observed state / original evidence
          |                           |
          +------------------> acceptance and comparison
                                    |
                       deliver / locally repair / explicitly block
                                    |
                           continue remaining goal
```

### 4.1 The first-principles check

Before a consequential design, establish a versioned record separate from the proposed implementation:

1. **Purpose:** What did the requester actually want? What observable outcome would meet that need?
2. **Boundary:** Which constraints are hard, and what decisions have actually been authorized?
3. **Assumptions:** Which propositions make the proposed route plausible, and what evidence could refute them?
4. **Alternatives:** Is a mature existing solution, narrower repair or cheaper reversible experiment sufficient? What does each cost and what remains uncertain?
5. **Acceptance:** What original evidence is required, what will be tested, and what must be marked FAIL or UNVERIFIED rather than accepted?

Revisit the record when the original objective changes, a premise is contradicted, an intermediate proxy is promoted to final acceptance, or a costly expansion lacks evidence. A routine factual correction or reversible implementation change should not trigger an entire design review.

### 4.2 Enforcement, judgment and recovery

| Mechanism | Intended failure it addresses | Implementation or boundary in this repository |
|---|---|---|
| Durable intent and risk classification | Goal drift and unnecessary complexity | [POLICY](POLICY.md) and [WORKFLOW](WORKFLOW.md) classify work as L0/L1/L2. Use direct execution for simple reversible tasks; require stronger review at consequential decisions and final delivery. |
| Evidence-bound route admission | Proceeding without the simplest justified option; promoting failed or untested trials | The [guarded CLI](GATE.md) checks bound authority, route and evidence where integrated. Missing or failed evidence blocks promotion. |
| Separate measurable facts from semantic judgment | A test or reviewer confuses a proxy with real acceptance | Deterministic tests establish only specified observable facts; independent reviewers inspect original objectives and evidence for scope and feasibility. Agreement does not establish truth. |
| Local recovery and stateful continuation | Rebuilding valid work or stopping after a subtask | Preserve valid artifacts, invalidate affected claims, repair the relevant branch and resume toward the entrusted goal. Explicit WAIT/DECISION/NO-GO states separate genuine blockers from forgotten work. |
| Accumulate verifiable lessons | The same error reappears in a new invocation | Store narrowly scoped failure examples, tests and evidence-linked constraints. Test their value on new tasks; do not add rules indefinitely or claim the model was retrained. |

The executable gate is not a universal sandbox or a semantic oracle. It only enforces transitions that actually pass through it. Proposed continuation records are not themselves a scheduler. Independent agents can share blind spots. These limits are part of the design to test, not reasons to remove accountability from the objective.

## 5. What the personal experiments currently support

The following cases motivated the design and supply examples for calibration. They are selected descriptive cases, not a random sample or an independent evaluation.

| Observed failure | Evidence and response | What it does not establish |
|---|---|---|
| Enterprise research (TSMC) | The goal of understanding commercial mechanisms drifted toward forecast scoring. A first-principles review restored competing causal hypotheses and multidimensional outputs. | That the restored method identifies a true causal function or predicts better. |
| Desktop Dot | A small mechanical motion problem became a much more complex protection design. Restoring the actual acceptable outcome enabled simpler approaches. One later diagnostic ran for 8.86 s; its enclosing observed work turn lasted roughly 201 s. | The difference is not a measured review duration or a quantified saving. |
| Goggle Lite | Actual slicing showed 2 walls instead of 5 and 15% rather than 35% infill. Checking actual tool output against approved settings exposed and corrected the mismatch before submission. | Digital compliance does not prove material strength, usability or safety. |
| Virtual Lives | A walking test covered 1.274 m at 0.788 m/s but failed visible naturalness. A repair improved knee angles and sleeve coverage while worsening stopping motion. Overall delivery remained on hold. | Walking speed or reduced mesh intersections is not proof of convincing behavior. |
| Project continuation | Workers stopped after a review-ready result or a failed notification despite an authorized next action. The supervisor inspected actual receipts and dispatched continuation. | The frequency or net effectiveness of automatic recovery is unknown. |

The frozen internal inventory contains 1,008 work-event rows, 1,731 chat-index rows and 134 reachable commits. These are counts of sources, not independent tasks, defects or delivered outputs. Coverage and overlaps remain unresolved; independent task-level labels are incomplete; per-task token attribution is unavailable. Private records and identifiers are not published. These limitations preclude an empirical reliability rate or savings claim.

## 6. How I intend to test the hypotheses

1. Define comparable task classes, original acceptance conditions and allowable actions in advance. Separate known failure examples used for calibration from held-out tasks. Freeze relevant version, model, available tools, starting state and resource limits.
2. Compare at least the prior workflow, an improved instruction/context-only workflow, and the proposed external control workflow. Where feasible compare stronger models under the same workflow and blanket versus risk-proportionate review. Randomize task assignments or run matched independent cases; record exposure, shared biases and carryover limitations.
3. Score actual end-to-end outputs against the frozen goal, not the agent's report. Record escaped material errors, pre-user interception and detection delay, false holds, rework and incomplete tasks. Observe human corrections/chases separately from genuinely necessary decisions and approvals.
4. Record elapsed time, agent/tool expenditure, review time and human time separately where observable. Compare completed useful outputs and the cost of producing them; don't infer token consumption from message counts. Set acceptable error and completion boundaries before comparison.
5. Retain or simplify controls only where independent results justify them. If low-cost alternatives match results, or additional controls merely shift supervision/rework, reject or revise the hypothesis. A system that cannot verify its own behavior should say so rather than create a favorable metric.

The repository is an experimental implementation of parts of this design. It provides neither a validated general solution nor a claim that these mechanisms are novel. The study's question is whether accountability can scale with delegation complexity without transferring its cost to the person who delegated the work.

### Related reading

These works supply relevant mechanisms and failure analysis, not proof of the hypothesis above.

- [Why Do Multi-Agent LLM Systems Fail? (2025)](https://arxiv.org/abs/2503.13657)
- [AI Control (ICML 2024)](https://proceedings.mlr.press/v235/greenblatt24a.html)
- [Agent Workflow Memory (ICML 2025)](https://proceedings.mlr.press/v267/wang25bx.html)
