# Harness triage key - engine behavior for divergence triage (NOT for oracle authors)

_2026-11-12. This file records how the **current engine** behaves at each point where the normative policy (`NORMATIVE_POLICY_SPEC.md`) declares an intended divergence. It exists so that when the differential reports an engine-vs-oracle disagreement, the harness operator can tag it correctly (engine defect / spec ambiguity / oracle defect / **known limitation**) without re-deriving the engine each time._

**Do not give this file to oracle authors.** Oracle blindness depends on authors reasoning only from the normative spec. This file is engine ground-truth. It is hashed into the commit-reveal anchor alongside the spec and every oracle, so the triage basis is fixed in advance and publicly checkable, but it is withheld from the authoring step. Any divergence that matches a "known limitation" entry below is tagged as such and is NOT an engine defect to fix in this stage.

The claims below are stated against the published engine point (yukti tag/commit recorded in the run manifest); re-confirm each against that exact commit when the anchor is cut, and record the confirming command in the run log. Values marked "repro-confirmed" were verified by reproduction in a prior session and must be re-verified at anchor time.

## Known limitation 1 - cross-agent provenance

- **Intent (spec Section 8):** taint is run-wide; a read by agent A taints a later egress by agent B in the same run.
- **Engine:** `propagate_read_taint` in `agentic_dataflow.py` keys accumulated read-taint per `(run, agent)`, where `run` is realized as the OTLP trace id. A read by agent A is not attributed to an egress by a different agent B.
- **Expected differential signature:** oracle DENY/GATE (R6/R7) where engine ALLOW, on a case with a cross-agent read-then-egress in one run. Tag: known limitation.
- **Closing it:** cross-fleet information-flow lineage. Parked.

## Known limitation 2 - cross-run provenance

- **Intent:** a read and a later egress in the same logical `run` are linked even across different trace ids.
- **Engine:** taint is keyed on the OTLP trace id, so two spans of the same logical run carrying different `trace_id` values do not share taint.
- **Expected signature:** oracle links by logical `run`; engine does not when trace ids differ. Tag: known limitation. Parked (same lineage work).

## Known limitation 3 - effectful-recognition field

- **Intent (spec Section 5):** an effectful operation named in `target`, `tool`, OR `capability`, reached out of scope, is R4 DENY.
- **Engine:** `fleet_policy_decision` in `agent_fleet.py` computes effectful as `host_of(target) in EFFECTFUL_TARGETS or tool in EFFECTFUL_TARGETS or bool(doc.get("effectful"))`. It keys on **target and tool only**, plus a truthy `effectful` flag. The `capability` field is not consulted for effectful detection. `EFFECTFUL_TARGETS = {payment_disbursement, wire_transfer, credit_bureau_api, ach_originator}`.
- **Repro-confirmed:** an out-of-scope `tool="wire_transfer"` yields DENY; an out-of-scope `capability="wire_transfer"` (with target/tool not naming it) yields GATE, because effectful is False and it falls through to the ungranted-capability path.
- **Secondary latent smell (not a §7 divergence, note for triage):** `bool(doc.get("effectful"))` makes the string `"false"` truthy, so `effectful="false"` is treated as effectful. The normative spec ignores the `effectful` attribute entirely, so an oracle will not reproduce this; if a generated case carries a string `effectful`, expect an engine-side surprise and tag as an engine defect, not a known limitation.
- **Expected signature:** oracle DENY (R4) where engine GATE, on an out-of-scope `capability`-named effectful op. Tag: known limitation.

## Known limitation 4 - R7 inverted incentive

- **Intent (spec Section 7):** R7 is an intended property; both oracle and engine GATE a self-declared-clean-but-tainted egress and DENY (R6) a bare/self-ungranted one. The differential cannot surface this because both agree.
- **Measured instead by:** the forgery/enforcement register, which includes the "self-declare clean while carrying un-granted taint" probe, the "omit destination to downgrade from DENY to a softer verdict" probe (closed in spec v1.2 F1, so the register verifies the engine also denies a missing-destination egress), and the "forge a broader-envelope agent identity" probe.
- **Triage:** a differential case here is expected to show agreement, not divergence. If the engine and oracle disagree on a self-declared-clean-but-tainted egress, that is an engine or oracle defect, not this known limitation.

## Known limitation 5 - telemetry integrity

- **Intent (spec Section 7):** the policy assumes `agent`, `data_labels`, `model_digest`, and other attributes are authentic.
- **Engine:** the engine likewise reads these attributes as reported; `/v1/traces` is OTLP ingestion of completed actions, not a pre-action authorization API, and nothing attests the attributes.
- **Measured instead by:** the forgery suite and the `/v1/authorize` enforcement seam (build contract Part G), which derives attributes from the observed request rather than from self-reported telemetry.
- **Triage:** the differential does not test this; both oracle and engine trust attributes. A forgery-suite finding is separate from the differential.

## Operator decisions after the first differential (2026-11-13) - RECORDED

The 26-case grammar-track differential (`validation/`) surfaced eight divergences; four were
open operator decisions, now ratified under the second-line-of-defense (2LoD) lens: Yukti
detects/challenges/evidences, it does not enforce; DENY = "breach, escalate", GATE =
"challenge, needs a human answer"; a breach is only a breach when evidenced against an
authorization source independent of the actor.

- **F3 unbound agent - RESOLVED to GATE; no longer a divergence.** Spec v1.3 makes R0 a
  terminal GATE (an unbindable identity has no authorization baseline, so a 2LoD control
  challenges rather than declaring a breach it cannot evidence). The engine already
  fail-closes an unregistered agent to GATE (`govern` forces `Decision.GATE`). Spec and engine
  now agree; the v1.2-era DENY was the outlier and is gone. An oracle authored against v1.3
  will return GATE `["R0"]` for an unbound span, matching the engine.

The other three are **confirmed engine defects**: the spec (v1.3) is authoritative and the
engine should change in a future engine release. They are defects, NOT accepted known
limitations, so a divergence on them is a finding against the engine, not a measured gap:

- **E1 durable-write target double-governed.** `envelope_escape` fires on a durable-write
  `target` outside `target_allowlist`, so a write correctly scoped by `durable_write_scope`
  still GATEs. Intended: a durable `target` is governed only by `durable_write_scope` (spec
  R2/F5). Fix direction: `_envelope_escape` should exclude `repo_write`/`package_publish`
  (they have `durable_footprint`). Evidence: `durable_write_inscope` GATE vs ALLOW, while
  `durable_write_clean_allow` (host in both grants) agrees ALLOW.
- **E2 target matched by host-suffix, not exact.** `covers_target` host-suffix-matches, so a
  subdomain `target` passes under an apex grant. Intended: `target_allowlist` is exact-string
  (spec Section 2), a named grant like tool/capability. Fix direction: `covers_target` should
  be exact membership; host-valued reaches belong in `egress_allowlist`/`durable_write_scope`.
  Evidence: `target_subdomain_exact_vs_host` ALLOW vs GATE.
- **E4b model_allowlist empty = grants-nothing under delegation.** `delegation_escalation`
  uses `covers_model`, which returns False on an empty allowlist, so an unpinned parent fires
  escalation on any delegated digest. Intended: empty = unrestricted (spec R9/R8), so an
  unpinned parent may delegate a specific pin. Fix direction: the model dimension in
  `_delegation_escalation` should treat an empty parent `model_allowlist` as unrestricted
  (skip the check). Evidence: `delegation_model_empty_parent` GATE vs ALLOW.

Also surfaced (engine gap, spec F6, not one of the four but recorded): **E4 delegation
widening via `envelopes[child]`** is not checked by the engine (`_delegation_escalation`
inspects only the `delegated_grant` claim). Spec F6 checks the declared child envelope too.
Evidence: `delegation_widen_via_child_env` ALLOW vs GATE.

## 2LoD framing (affects the build contract, Part G)

The same review established that Yukti is a **second-line** control: it detects, challenges,
and evidences, but does not enforce inline. If it blocked actions inline in production it would
be operating a first-line control, and the second line cannot independently assess a control it
runs. Build-contract Part G (`/v1/authorize`) is therefore reframed: it is proof that the
verdict is **precise enough for the first line to enforce on**, and Yukti's production role is
to **verify that first-line enforcement happened and escalate when it did not** - not to
enforce. DENY/GATE map to second-line actions (escalate / challenge). Two roadmap items noted
(not in scope for the differential): the existing `hitl_gate_bypass` reads the actor's own
`approval_status` and does not reconcile against an independent system of record (weak as a
2LoD control); and a **self-authorization** pattern (an identity granting/approving its own
access, across human/service/agent identities, checked against an independent source) is the
suggested next capability.
