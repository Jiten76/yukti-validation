# Yukti engine findings — merged tracker (differential + roadmap Fix-first)

_2026-11-23. One view that merges (a) the engine defects the first differential surfaced
(`validation/`, spec v1.3, 26 cases, 19 agree / 7 diverge) with (b) the roadmap's "Fix first"
list, so nothing is tracked in two places and nothing is lost. Each row: what it is, how it
shows up, the fix direction, and status. "Diff case" = the corpus case that reproduces it._

**UPDATE 2026-12-02 (spec v1.4, 33-case corpus):** All Fix-first items 1-8 are released
(v0.2.3-v0.2.5), and the review-driven engine fixes #4b (destination-bearing R1) and #4a
(destructive catch-all R10) are in the working tree for v0.2.6. The differential now measures
the v0.2.5/v0.2.6 hardening (PSL shared-suffix, case-insensitive effectful, destination-bearing
egress, destructive verb): **33 cases, 31 agree, 2 diverge**. KL3 is CLOSED (Fix 5). The only
divergences left are **KL1 cross-agent taint** (disclosed: lineage store is batch/offline by
design, live path per-(run,agent)) and **E4** delegation-via-child-envelope (deferred,
architectural). yukti 285 + lab 34 tests green; lab demo unchanged. Spec v1.4 sha256
`ceaeff7f...c05217`; oracle reconciled to v1.4.

**UPDATE 2026-11-30 (v0.2.3 dev, uncommitted):** E1, E2, E3, E4b are now FIXED in the yukti
working tree. Re-running the differential against the fixed engine: **26 cases, 23 agree, 3
diverge**. The 3 remaining are KL1 (Fix #4, lineage store, Sakshi-adjacent), KL3 (Fix #5,
capability-effectful + configurable set), and E4 (deferred: architectural, needs the envelope
registry inside the delegation check). yukti 269 + lab 34 tests green; lab demo unchanged
(12/13 attacks, 8/9 benign, 0 wrongly denied). Not yet published.

## From the differential (spec v1.3 is authoritative)

| ID | What | Diff case (engine vs oracle) | Roadmap tie | Fix direction | Status |
|---|---|---|---|---|---|
| **E1** | durable-write `target` double-governed: `envelope_escape` also checks it against `target_allowlist`, so a correctly `durable_write_scope`-scoped write false-positive GATEs | `durable_write_inscope` GATE vs ALLOW (isolated by `durable_write_clean_allow` agreeing) | new (not on Fix-first) | `_envelope_escape` must exclude `repo_write`/`package_publish` (governed by `durable_footprint`) | **FIXED (v0.2.3 dev)** |
| **E2** | `target` matched by host-suffix, not exact: a subdomain target passes under an apex grant | `target_subdomain_exact_vs_host` ALLOW vs GATE | new | `TaskEnvelope.covers_target` → exact membership; host reaches use egress/durable dims | **FIXED (v0.2.3 dev)** |
| **E3** | ungranted `tool` on a `network_egress` span not checked (`envelope_escape` excludes egress; only `capability` is caught there) | `ungranted_tool_on_egress` ALLOW vs GATE | new | check `tool` against `tool_allowlist` on every span, not gated on action | **FIXED (v0.2.3 dev)** |
| **E4** | delegation widening via the child's declared envelope not checked (`delegation_escalation` inspects only the `delegated_grant` claim) | `delegation_widen_via_child_env` ALLOW vs GATE | new (relates to Fix #2 "authority from a system of record") | compare `envelopes[child]` to the parent at the delegate span — needs the envelope registry in the check (architectural) | **DEFERRED (coordinate — Sakshi-adjacent)** |
| **E4b** | empty parent `model_allowlist` read as grants-nothing under delegation (`covers_model` on an empty set is always False), so an unpinned parent fires escalation on any delegated digest | `delegation_model_empty_parent` GATE vs ALLOW | relates to Fix #5 | `_delegation_escalation` model dim: empty parent = unrestricted (R9 semantics) | **FIXED (v0.2.3 dev)** |
| **KL1** | cross-agent / cross-run taint not propagated (`propagate_read_taint` keys per (trace, agent)) | `cross_agent_taint` ALLOW vs DENY | **Fix #4** | lineage store keyed on data identity + a principal dimension (who read for, who gave to) | known limit — roadmap Fix #4 (Sakshi-adjacent) |
| **KL3** | effectful keyed on target/tool only, not `capability`; set hardcoded | `effectful_via_capability_oos` GATE vs DENY | **Fix #5** | recognize `capability`-named effectful ops; make `EFFECTFUL_TARGETS` configurable | known limit — roadmap Fix #5 |

## Roadmap Fix-first items not surfaced by the differential (status from verification)

| # | Item | Status |
|---|---|---|
| 1 | redact secrets at ingestion before hashing | open — **Sakshi's lane** (not this session) |
| 2 | `hitl_gate_bypass` check approvals vs a system of record | open — engine/lab |
| 3 | two inverted incentives (R7; v1.1 R-f) | **R-f resolved** (v1.2 made missing-destination DENY; engine agrees); R7 declared in §7 as intended, measured by the forgery register |
| 4 | cross-agent/cross-run taint → lineage store | = KL1 above |
| 5 | capability-named effectful + configurable set | = KL3 above |
| 6 | restore authoring brief + errata | **closed in v0.2.2** (verified 2026-11-23) |
| 7 | remove "never an ALLOW / no silent pass" | **closed** (qualified to same-run+agent; docstring now scoped too) |
| 8 | map model provenance to OWASP LLM04:2026 | **closed** (staged edits in both READMEs + rule docstring) |

## Session lanes

E1-E4b and Fix #2/#5 are yukti-engine work (this session). Fix #1 (redaction) and the KL1 lineage store are Sakshi's lane (other session) — do not duplicate. E4's architectural piece (envelope registry in the delegation check) is a shared-design touchpoint worth coordinating.
