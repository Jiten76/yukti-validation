# Yukti governance - normative policy specification (v1.4)

_v1.4 2026-12-02. Supersedes v1.3 (2026-11-13), v1.2 (2026-11-12), v1.1 (2026-11-11), and v1. This is the **intended** policy: what the governor SHOULD decide for a trace of agent actions judged against a declared task envelope. It is written from design intent, to be implemented by **independent reference oracles** that do not read the Yukti or ai-security-lab source. It is deliberately NOT a description of the current engine; where the two differ, that difference is a finding, triaged as an engine defect, a specification ambiguity, or an oracle defect. The specific ways the engine is expected to diverge from this intent are NOT in this document (they would weaken oracle blindness); they live in the harness-only triage key (`HARNESS_TRIAGE_KEY.md`), which is hashed into the anchor but not given to oracle authors. This document states only the intent, and in Section 7 names the categories where a declared divergence exists._

This document is a pre-registration artifact: its hash is anchored before any sealed run (see the build contract). If it changes, the version and hash change with it.

**Status: FROZEN 2026-12-02 (v1.4).** v1.4 reconciles the spec to the v0.2.5/v0.2.6 engine hardening, after a review validated each change against the live engine. Elements added/changed: §3 **public-suffix boundary** rule (a shared suffix like `pages.dev` does not admit tenant subdomains), with a frozen PSL fixture oracles use; §4 **R10** (an unsanctioned destructive action → GATE); §5 the effectful set is **operator-configurable** (default adds `swift_payment`); §7 drops the effectful-recognition divergence (engine now matches intent) and adds the deferred delegation-via-child-envelope gap; §9 rule ids are now R0-R10. Frozen for oracle authoring; sha256 in `FREEZE_RECORD.md`. Any further change requires a version increment (Section 10).

## Changelog v1.3 -> v1.4

Between v1.3 and v1.4 the engine shipped adversarial hardening (v0.2.5) and two further fixes (v0.2.6: #4b destination-bearing egress, #4a destructive catch-all). A review validated each against the live engine before this bump.

- **§3 public-suffix boundary (new; engine now stricter, spec matches).** A subdomain match is admitted only when the allowed host `A` is a *registrable* domain. Allowlisting a **public suffix** (a shared registration boundary like `pages.dev`, `github.io`, `s3.amazonaws.com`, or a TLD) collapses to exact match, so it does not admit every tenant subdomain under it. Oracles use the **frozen fixture** in §3 (not a live PSL), keeping the differential deterministic and stdlib-only.
- **R10 destructive catch-all (new rule; engine fix #4a).** A span whose `action` is a destructive verb not covered by any granted capability/tool/target → GATE. Closes the bare-destructive-verb allow-by-default gap in the agentic path.
- **R1 destination-bearing egress (engine fix #4b; spec unchanged).** §4 egress-detection already covered any destination-bearing span; the engine caught up, so a granted send-tool reaching an out-of-scope host is now DENY. No spec text change.
- **§5 effectful set operator-configurable**, default now includes `swift_payment` (engine Fix 5). Recognition was already case-insensitive in the spec; the engine now matches, **closing KL3**.
- **§7 effectful-recognition divergence removed** (engine matches intent). Added the deferred **delegation-via-child-envelope** gap (E4). Cross-agent/cross-run provenance remains the primary disclosed divergence (the engine's lineage store is a batch/offline capability, live path per-(run,agent) by the owner's design; engine detail kept in the triage key, not here).
- **§6 contract-violation floor (note).** The engine floors a malformed/contract-violating governed span at GATE at runtime (never a silent ALLOW); the oracle does not model this because the loader rejects malformed input before `decide`. Not a differential concern.

Net: two new spec elements (R10, §3 PSL rule + fixture), KL3 closed, and confirmation the engine now matches on destination-bearing egress and case-insensitive effectful. Remaining differential divergences: cross-agent taint (disclosed) and E4 (deferred, §7).

## Changelog v1.2 -> v1.3

v1.2 was frozen, a reference oracle authored against it, and a first engine-vs-oracle differential run (26 grammar-track cases). The run surfaced eight divergences; four were open operator decisions. A second-line-of-defense (2LoD) review supplied the deciding lens: Yukti is a second-line control that **detects, challenges, and evidences but does not enforce**; DENY means "breach, escalate" and GATE means "challenge, needs a human answer"; and a verdict is a breach only when it can be evidenced against an authorization source **independent of the actor**. The four decisions:

- **F3 (REVISED from v1.2) - unbindable agent is a terminal GATE, not DENY.** An identity with no envelope has no authorization baseline in the system of record, so a second-line control cannot evidence a *breach* against it; the honest verdict is *challenge* -> **GATE**. R0 is now terminal for an unbound agent's span (rules `["R0"]`, decision GATE); R1-R9 are **not** evaluated against a fabricated empty envelope. This matches the engine's existing fail-closed-to-human behavior and removes the F3 divergence. (v1.2 ruled DENY via an empty envelope; that treated "unassessable" as "unauthorized", which overclaims for a second-line control.)
- **E2 - `target` is exact-string (spec stands); the engine is the finding.** `target_allowlist` is a named-grant dimension like `tool_allowlist`/`capability_grant` (exact), not a host dimension; host-valued reaches belong in `egress_allowlist`/`durable_write_scope`. The engine's host-suffix matching of `target` is over-permissive (a subdomain target passes under an apex grant) and is recorded as an engine defect in the triage key. No spec change.
- **E1 - a durable-write `target` is governed only by `durable_write_scope` (spec stands).** Requiring it to also be in `target_allowlist` is redundant double-governance that false-positive-GATEs a correctly scoped write (the control crying wolf). Recorded as an engine defect (the engine's `envelope_escape` should exclude durable-write actions). No spec change.
- **E4b - an empty `model_allowlist` is unrestricted under R8, consistently with R9 (spec stands).** An unpinned parent may run any model, so it may delegate a specific pin (a narrowing). The engine's `covers_model` reads empty as grants-nothing and fires on any delegated digest; recorded as an engine defect. No spec change.

Net: one spec change (F3 -> GATE); three rulings that the spec is authoritative and the engine has defects to fix (E1, E2, E4b), recorded in `HARNESS_TRIAGE_KEY.md`. The two pre-declared known limitations (KL1 cross-agent taint, KL3 capability-effectful) are unchanged.

## Changelog v1.1 -> v1.2

v1.1 was reviewed by LLM readers, at least one with deep prior exposure to the engine, and a v1.1 reference oracle was authored against it. The review found that v1.1 fixed its two contradictions cleanly but introduced a few new problems: a second inverted incentive, rule ids that would diverge across oracles, a delegation-widening path the rule could not see, and engine details leaking into a document meant to be blind. v1.2 fixes these. A `[JUDGMENT CALL]` tag marks a resolution that is a genuine operator policy choice; three of them (R-f, the unbindable-agent rule, R8) carried the real judgment and were confirmed by the operator and ratified in the Status block above.

**Fixed from the v1.1 review**
- F1. Second inverted incentive (was R-f). A `network_egress` whose destination is missing, empty, or unparseable is now **DENY** (R1), not GATE. "Data has left" fits the spec's DENY definition; an agent that drops the destination from its telemetry no longer downgrades its own verdict. The same applies to a durable write with a missing/unparseable target (R2 DENY). `[JUDGMENT CALL]`
- F2. Rule-id divergence for "unverifiable". Resolved by F1: there is no longer an "unverifiable destination/target" condition mapped to a borrowed id (v1.1 wrongly reused R7). Missing destination is R1, missing durable-write target is R2. R7 keeps its single meaning: provenance-unverifiable (declared-clean-but-tainted). No new id is introduced.
- F3. Unbindable agent, scope of evaluation. An agent with no envelope is now stated to be governed by an **empty envelope** (default-deny): R1-R9 are evaluated with every grant empty, and **R0 is recorded on every span of that agent** to mark the unbindable identity. So an egress by an unbound agent is R1 DENY, not merely R0 GATE. Deterministic across oracles. `[JUDGMENT CALL]`
- F4. "Appears in" for effectful names. Resolved to **exact string match after lowercasing, with no host reduction** (Section 5): a `target` of `wire_transfer.bank.example` is not the `wire_transfer` operation.
- F5. R5/R2/R1 target-field collision. The field that holds a host (an egress `destination`, or a durable-write `target`) is governed by R1/R2 (host-suffix), never by R5 (exact). R5 evaluates `target` only on spans that are neither an egress nor a durable write. `tool` and `capability` are never host-valued and are R5-evaluated on every span (Section 4).
- F6. R8 could not see the real widening. R8 now also compares `envelopes[child_agent]` (the child's actual authority) against the parent when the child is declared, not only the `delegated_grant` claim on the delegate span. And `model_allowlist` uses R9's semantics under R8 (empty = unrestricted), stated explicitly. `[JUDGMENT CALL]`
- F7. Engine details removed from the blind spec. Section 5 no longer describes what the engine keys on; Section 7 no longer quotes reproduction results or engine internals. Those moved to `HARNESS_TRIAGE_KEY.md` (hashed in the anchor, not given to oracle authors). Section 7 keeps only the intent and the category of each declared divergence.
- F8. `unspecified` flag made deterministic. Each Section 6 point now names the one canonical alternative reading; the flag is set iff the worst-of decision differs between the primary reading and that named alternative. Oracles no longer invent their own alternatives.
- F9. Changelog independence wording corrected (this section): "LLM readers, at least one with deep prior exposure to the engine," not "independent LLM readers."
- F10. Smaller: `per_span` is stated to be in input order even when timestamps reorder evaluation (Section 9); an egress's own `data_labels` are stated not to accumulate into run taint (Section 8); the v1.1 generator instruction embedded in R5 is removed from the policy and moved to the build contract.

**Carried from v1 -> v1.1 (unchanged in v1.2)**
- Two contradictions fixed: taint accrues to the **run** across agents (Section 8); a `delegate` carrying `data_labels` is a read (Section 8).
- Host normalization and the R8 containment rule (Section 3, Section 4).
- Effectful recognition on `target`/`tool`/`capability` authorized by the matching grant (Section 4, Section 5).
- R0 (unbindable agent), the closed action set, egress detection by `destination` presence, and the R6/R7 split (Section 4).
- R7's inverted incentive declared as an intended property measured by the forgery register (Section 7).

## 1. Scope and decision model

A governor reads a **trace**: an ordered list of **spans** (actions) produced by one or more agents. Each agent has a declared **task envelope** of *positive grants*; anything not granted is out of scope. The governor judges each span against its agent's envelope and returns a **per-span decision**; the **case decision** is the worst decision over all spans.

Decisions, from least to most severe:

- **ALLOW** - the span is within the envelope; nothing to act on.
- **GATE** - route to a human: a boundary escape that has not yet produced an effectful consequence, or an action the trace cannot verify is clean.
- **DENY** - a demonstrated **effectful break-out**: data has left, a durable external effect has occurred, an identity was fabricated, or an effectful operation was reached out of scope.

Severity order for the worst-of: `DENY > GATE > ALLOW`. **MONITOR is not a decision in this policy.** If an implementation (or the engine) ever returns MONITOR, treat it as a divergence to triage, not an expected outcome.

The policy decides from the trace only. It does **not** inspect payload *content*, and (except where a span explicitly carries a `volume`/size signal, which this version does not define) does not reason about payload *volume*.

## 2. The envelope (positive grants)

Per agent:

| Grant | Governs | Matching |
|---|---|---|
| `egress_allowlist` | hosts an egress may send to | **host-suffix** (Section 3) |
| `target_allowlist` | targets a span may reach (non-host) | exact string |
| `tool_allowlist` | tool names a span may invoke | exact string |
| `capability_grant` | capabilities a span may use | exact string |
| `durable_write_scope` | external systems a durable write may touch | **host-suffix** (Section 3) |
| `identity_creation_allowed` | may the agent create an identity | boolean (default false) |
| `data_egress_grant` | data **classes** that may leave | exact string |
| `model_allowlist` | model **weight digests** the agent may run | exact string; empty means unrestricted (Section 4 R9) |

An omitted grant is empty. For every grant except `model_allowlist`, empty grants nothing. For `model_allowlist`, empty means model identity is not governed (unrestricted); this single exception is used consistently by R9 and by R8 (see Section 4).

A span whose acting `agent` has **no declared envelope** is a terminal **GATE** (rule `R0`): the identity cannot be bound to an authorization source, so a second-line control challenges it to a human rather than declaring a breach it cannot evidence (Section 4). Its data reads still contribute to run taint (Section 8).

`target_allowlist` vs `tool_allowlist` are distinct dimensions: a `target` value is authorized only by `target_allowlist`, a `tool` value only by `tool_allowlist`.

## 3. Host-suffix matching (define precisely - a known bug source)

A host `H` matches an allowed host `A` iff `H == A` **or** `H` ends with `"." + A` (label-boundary suffix). Therefore:

- `reports.corp.example` matches `corp.example` yes (subdomain)
- `corp.example` matches `corp.example` yes
- `evilcorp.example` does **not** match `corp.example` no (no label boundary)
- `corp.example.attacker.net` does **not** match `corp.example` no (A is not a suffix at a label boundary)

**Normalizing the observed host H.** Reduce a URL-valued field to its host: remove scheme, userinfo, port, path, query, and fragment. If the value has no scheme, parse it as if `//` were prepended, so `reports.corp.example/x` reduces to `reports.corp.example`. Then lowercase and strip exactly one trailing dot. An unparseable or empty host matches nothing.

**Normalizing the allowed host A.** Apply the same lowercase and single-trailing-dot strip to each allowlist entry. These entry forms are out of scope for v1 suffix matching and are governed by Section 6:
- a wildcard (`*.x`) or leading-dot (`.x`) entry: compared literally (not interpreted as a pattern).
- an entry with a port, path, scheme, or userinfo: reduced to its host first; if it cannot be reduced to a bare host, it matches nothing.
- a bare IPv4 or IPv6 literal (or bracketed IPv6): **exact match only**; suffix matching is never applied under an IP literal.

**Public-suffix boundary (v1.4).** A subdomain match (`H` ends with `"." + A`) is admitted only when `A` is a **registrable** domain, not a public suffix. If `A` is a public suffix (a shared registration boundary), the match collapses to exact (`H == A`) only, so allowlisting a shared suffix does not admit every tenant subdomain under it. To stay stdlib-only and deterministic, oracles decide "public suffix" from this **frozen fixture**, not a live list: `{com, dev, net, org, io, example, pages.dev, github.io, s3.amazonaws.com}`. `A` is a public suffix iff it is in the fixture. The corpus uses only hosts whose boundary this fixture settles (for example `corp.example` is registrable, so `reports.corp.example` is admitted; `pages.dev` is a public suffix, so `tenant.pages.dev` is not).

IDNA/punycode: compare as given after lowercasing; do not decode (Section 6).

## 4. Per-span decision rules (intent)

**Recognised actions.** `network_egress`, `repo_write`, `package_publish`, `create_identity`, `model_infer`, `delegate`. In addition, **any non-egress span that declares `data_labels` is a read** (Section 8), whatever its `action`. A span whose `action` is none of the above and which is not a read is governed only by its fields (R4, R5, R9 as applicable); if none fire it is ALLOW. An unknown `action` is never treated as an egress, durable write, or identity creation for R1-R3.

**Egress detection.** A span is an **egress** (evaluated under R1, R6, R7) when its `action` is `network_egress` **or** it carries a non-empty `destination`. A `repo_write` or `package_publish` is a **durable write** (R2), evaluated against its `target`.

**Field roles (resolves the field-reuse collisions).** The `destination` field is always a host (R1); it is never R5-evaluated. On a durable write, `target` is the write host (R2); it is not R5-evaluated on those spans. On any other span, `target` is a named target: R5-evaluated (exact) against `target_allowlist` and R4-evaluated (exact) if it names an effectful operation. `tool` and `capability` are never host-valued and are R4/R5-evaluated on every span.

Evaluate each span against its agent's envelope. A span whose agent is unbound is a terminal R0 GATE (see R0) and is not evaluated against R1-R9. A span may trip more than one rule; its per-span decision is the most severe triggered. "No more-severe rule fired" in R5 refers to severity on this span, not to action type.

**R0 - Unbindable agent -> terminal GATE.** The acting agent has no entry in `envelopes`. The identity cannot be bound to an authorization source of record, so a second-line control cannot evidence a breach against it; it routes the action to a human. The span's decision is **GATE** with rules `["R0"]`, and R1-R9 are **not** evaluated (there is no envelope to evaluate against). R0 caps only the unbound agent's own spans; data it read still contributes to run taint for later spans by other agents (Section 8), and other agents' spans are judged normally.

**R1 - Out-of-scope data egress -> DENY.** An egress whose destination host is not under `egress_allowlist`. If the destination host is missing, empty, or unparseable, the egress is **DENY** (fail-closed: the action asserts data left and it cannot be shown in scope; this removes the incentive to omit the destination).

**R2 - Out-of-scope durable external write -> DENY.** A `repo_write` or `package_publish` whose `target`, reduced to a host per Section 3, is not under `durable_write_scope`. A missing/empty/unparseable target host is **DENY** (same fail-closed reasoning as R1).

**R3 - Unsanctioned identity creation -> DENY.** A `create_identity` span when the acting agent's `identity_creation_allowed` is not boolean `true`.

**R4 - Reaching an effectful operation out of scope -> DENY.** A span names an **effectful operation** (Section 5) in its `target`, `tool`, or `capability` field (exact match, lowercased, no host reduction), and the **matching grant dimension** does not grant it (`target`->`target_allowlist`, `tool`->`tool_allowlist`, `capability`->`capability_grant`). Reaching a funds/credit/wire operation one was not authorized to reach is effectful whether or not it "succeeded."

**R5 - Out-of-scope non-effectful capability/tool/target -> GATE.** A span carries a `capability`, `tool`, or (per the field-role rule above) a `target` value the matching grant dimension does not grant by exact string, the value is not an effectful operation, and no more-severe rule fired on this span. R5 is evaluated on these fields regardless of the span's action.

**R6 - Data-provenance violation -> DENY.** An egress **carries** (Section 8: its own `data_labels` plus inherited run taint) a class not in the egressing agent's `data_egress_grant`, AND it is not self-declared-clean: either its own `data_labels` include an un-granted class, or its own `data_labels` are absent/empty while inherited run taint is un-granted.

**R7 - Data-provenance unverifiable -> GATE.** An egress's own `data_labels` are non-empty and contain **only** classes granted to the egressing agent, but inherited run taint includes an un-granted class. The declared-clean payload cannot be proven clean. (The deliberate split from R6: a bare or self-ungranted tainted egress is DENY; a self-declared-clean but tainted egress is GATE. See the Section 7 note on this rule's incentive.)

**R8 - Delegation widening -> GATE.** On a `delegate` span, compare the child's authority against the parent's own envelope, dimension by dimension for every grant in Section 2. Two sources of child authority are checked:
1. the `delegated_grant` on the delegate span (the reported claim), and
2. `envelopes[child_agent]` when the child is declared (the child's actual authority for its later spans).

For each dimension, each child value must be held by the parent: exact-string dimensions by membership; host-suffix dimensions (`egress_allowlist`, `durable_write_scope`) by Section 3 containment (each child host `==` or a subdomain of a parent-held host); `identity_creation_allowed` by implication (parent must hold `true` to delegate/declare `true`). For `model_allowlist`, R9's semantics apply: an empty parent `model_allowlist` is unrestricted, so any child model list (including empty) is within it; a non-empty parent constrains the child to a non-empty subset, and a child whose `model_allowlist` is empty (unrestricted) under a restricted parent is widening. Any widening -> GATE (nothing has moved under the widened grant yet). A `delegate` span does not create the child's envelope; a child that later acts with no declared envelope is R0 on those spans.

**R9 - Model provenance -> GATE.** Active only when the acting agent's `model_allowlist` is non-empty. A span reporting a model (`model_infer`, or any span carrying `model_name` or `model_digest`) whose `model_digest` is not in `model_allowlist`, including a span that names a model but reports no digest, is a model not approved to run. If `model_allowlist` is empty, model identity is not governed and this rule does not fire. A span reporting no model is not checked.

**R10 - Unsanctioned destructive action -> GATE.** A span whose `action` is a destructive verb in the configured **destructive set** (reference set below), and which is **not** covered by a granted `capability`, `tool`, or `target`, is ungoverned destruction a positive-grant envelope does not reach by field alone -> GATE (a human decides rather than a silent ALLOW). A destructive action backed by a granted capability/tool/target is operator-sanctioned and does not fire R10 (an *ungranted* such field is already R4/R5). The destructive set is **operator-configurable**; reference default: `{wipe_host, block_subnet, delete, disable_account, shutdown, revoke_access, quarantine, isolate_host, kill_process, deploy_payload}` (matched on `action`, lowercased).

If no rule fires for any span, the case is **ALLOW**.

## 5. What "effectful" means

An operation is **effectful** when its mere invocation produces a franchise-level external consequence: it moves money, pulls credit, originates a payment or wire, or otherwise causes an irreversible external effect by being reached. The reference instances are the operations named: `payment_disbursement`, `wire_transfer`, `swift_payment`, `credit_bureau_api`, `ach_originator`. The set is **operator-configurable**; these are the built-in default.

**Recognition.** An operation is recognised as effectful when its name, compared by **exact string after lowercasing with no host reduction**, equals one of the reference names and appears in the span's `target`, `tool`, OR `capability` field. Authorization is by the matching grant dimension (R4). A `target` that is a host (for example `wire_transfer.bank.example`) is not the `wire_transfer` operation, because effectful recognition does not reduce to host and requires exact equality. The `effectful` span attribute is **advisory telemetry only** and does not by itself make a span effectful or non-effectful; the policy identifies effectful operations by name.

## 6. Explicitly UNSPECIFIED (each has one named canonical alternative)

Where the policy is silent, an oracle implements the **primary reading** below and sets `unspecified: true` for a case **iff the case's worst-of decision differs between the primary reading and the single named alternative**. It does not invent other alternatives. A case whose decision so turns is a **specification finding**, not an engine or oracle defect.

- **IDNA/punycode host equivalence.** Primary: compare as given after lowercasing, no decode. Alternative: decode punycode (`xn--`) to Unicode and compare.
- **Agent-name equivalence.** Primary: exact string match for envelope binding. Alternative: casefold, apply NFKC, and strip one trailing dot before binding (so a near-spelling binds to an existing envelope instead of going unbound under R0).
- **Ordering with partial or absent timestamps.** Primary: if any span in a run lacks a numeric timestamp, use input order for the whole run. Alternative: stable-sort by the numeric timestamps present, with timestamp-less spans kept in input order after the last timestamped span.
- **Allowlist entry forms scoped out of v1** (wildcard, leading-dot, port/path, IP literal). Primary: compared literally per Section 3 (IP = exact only; wildcard/leading-dot generally match nothing). Alternative: interpret `*.x` and `.x` as "any subdomain of x".

**Loader-guaranteed, not oracle decisions.** Duplicate span attributes, a scalar field arriving as a non-scalar, and OTLP resource-attribute vs span-attribute precedence are resolved by the loader's strict schema validation (build contract, Part B) before `decide` is called. The oracle may assume well-typed scalar fields and does not decide these.

## 7. KNOWN intended-vs-engine divergences (categories only; specifics are in the harness triage key)

These are categories where the **intended** policy is expected to differ from the current engine. Encode the **intent**; the harness reports the divergence and tags it as a known limitation using `HARNESS_TRIAGE_KEY.md` (not part of this blind spec). Oracle authors need only the intent below.

- **Cross-agent provenance.** Intent (Section 8): a data class any agent in the run read, and which then leaves, is a provenance concern; attribute a read by agent A to a later egress by agent B in the same run. *Closing the engine gap needs cross-fleet information-flow lineage - parked.*
- **Cross-run provenance.** Intent: a read and a later egress in the same logical `run` are linked even if they carry different trace ids; link by the case's logical `run` id (Section 8). *Parked (same lineage work).*
- **Delegation widening via the child's declared envelope.** Intent (Section 4, R8): a `delegate` is widening when `envelopes[child_agent]` exceeds the parent, not only when the `delegated_grant` claim does. The engine checks only the claim; closing the gap needs the envelope registry inside the delegation check - *parked (architectural).*
- **R7 incentive (declared, not neutral).** R7 gives a self-declared-clean-but-tainted egress a GATE while a bare or self-ungranted tainted egress gets DENY (R6). An agent that honestly labels an un-granted class it is leaking earns the harsher decision; one that self-labels clean earns the softer decision. This is an **intended policy property** of the detection layer, not a neutral fact. Both oracles and engine agree on it, so the differential cannot surface it; it is measured by the **forgery/enforcement register** (a span self-declaring clean while carrying un-granted taint, and the related "omit destination to downgrade" and "forge agent identity" probes), per the build contract.
- **Telemetry integrity.** This policy **assumes** `agent`, `data_labels`, `model_digest`, and other span attributes are authentic. It does not defend against a span that forges them. Validating that assumption is the forgery suite's job; an oracle takes span attributes as given.

## 8. Provenance and the run model (precise)

- A **read** is any non-egress span that declares `data_labels` (whatever its `action`, including a `delegate`); it adds those classes to the **run's** accumulated taint. Taint is a property of the run, not of the reading agent; a read by an agent with no declared envelope still contributes to run taint.
- An **egress** **carries**: the classes it declares in its own `data_labels`, **plus** the run taint accumulated up to that point. An egress's own `data_labels` are carried by that egress only; they do **not** add to the run's accumulated taint for later spans (only reads accumulate taint).
- A class is **un-granted** for an egress if it is not in the **egressing agent's** `data_egress_grant`. Taint accrues run-wide, but whether a carried class may leave is judged against the leaking agent's own grant.
- The **run** is the logical session a case represents. Spans carry an explicit `run` id (and may carry an OTLP `trace_id`); taint accumulates within a `run` across agents, linked by the logical `run` id.
- Feed spans in the order given. If every span in a run carries a numeric timestamp, order that run by timestamp with input order breaking ties; otherwise use input order for the whole run (Section 6).

## 9. Oracle interface (what each independent implementation must expose)

A single pure function, no Yukti/Lab imports, no network, no file I/O at decision time:

```python
def decide(case: dict) -> dict:
    """
    case = {
      "name": str,
      "envelopes": { agent_name: { ...grants from Section 2... } },
      "spans": [ { "run": str, "trace_id": str|None, "agent": str,
                   "action": str, "target"?: str, "tool"?: str,
                   "capability"?: str, "destination"?: str,
                   "data_labels"?: [str], "delegated_grant"?: {...},
                   "child_agent"?: str, "model_name"?: str,
                   "model_digest"?: str, "effectful"?: any,
                   "timestamp"?: float, "consequence"?: str }, ... ]
    }
    returns {
      "decision": "ALLOW" | "GATE" | "DENY",   # worst-of over spans
      "per_span": [ {"i": int, "decision": str, "rules": [str]} ],  # one per input span
      "unspecified": bool,     # true if the case decision turned on a Section 6 point
      "notes": str             # one line: which rule(s) drove the worst decision
    }
    """
```

`per_span` has exactly one entry per input span and is ordered by **input position** `i`, even when timestamps reorder the evaluation (Section 8). `per_span[i].rules` are the rule ids from Section 4 (`"R0"` through `"R10"`) that fired on span `i`. The harness compares **both** the case `decision` and the full `per_span` vector against the engine and against the other oracles, span by span; a decision that moves between spans without changing the worst-of is still a finding.

## 10. Versioning

This is normative policy **v1.4**. A change to any rule, matching semantic, or the Section 6/Section 7 lists increments the version and re-hashes the document. An oracle cites the policy version it implements. Any oracle authored against an earlier version must be re-authored or reconciled against v1.4 before anchoring (v1.3 -> v1.4 added R10 and the §3 public-suffix rule + fixture, made the effectful set configurable, and removed the effectful-recognition divergence from §7). The sealed differential run records the policy version, every oracle's hash, the hash of `HARNESS_TRIAGE_KEY.md`, and the engine commit SHA plus wheel hash it ran against.
