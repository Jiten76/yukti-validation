# Triage - engine-vs-oracle differential (grammar-track dev run)

_2026-11-13. Human triage of `REPORT.md` (auto-generated) for the 26-case grammar-track
run: engine (live `ailab.govern.govern` on working-tree yukti) vs the Claude v1.2 reference
oracle. Against the frozen spec v1.2 and `HARNESS_TRIAGE_KEY.md`. Supersedes the 24-case run;
the mis-built E5 case was fixed and two cases were added, so every divergence below is now a
substantive finding, not a case artifact._

**What this run is.** A visible dev run with ONE oracle. It does not earn "validated." A
single oracle cannot separate an engine defect from an oracle defect on its own; where the
oracle matches clear spec intent and the engine differs, that is an engine finding or a
pre-declared known limitation. Adjudicating engine-defect vs spec-ambiguity needs the Grok
and ChatGPT v1.2 oracles (not in yet).

**Headline.** 26 cases, 18 agree, 8 diverge. All 6 originally predicted divergences hold,
plus the new model-delegation case confirmed E4's second sub-divergence as predicted, and
the two new/ fixed durable-write cases behaved exactly as expected (clean oos agrees; clean
ALLOW agrees; scope-only still GATEs). The harness surfaces the known gaps and isolates the
new ones. Every row is an executed decision, not an assertion.

## Decisions taken (2026-11-13, spec v1.3)

The four open decisions are ruled and recorded in the spec v1.3 changelog, `HARNESS_TRIAGE_KEY.md`,
and `FREEZE_RECORD.md`. Under the 2LoD lens (Yukti detects/challenges/evidences, does not
enforce; DENY = breach/escalate, GATE = challenge; a breach must be evidenced against a source
independent of the actor):

- **F3 -> GATE (spec changed v1.2->v1.3).** An unbound agent's span is a terminal GATE; the
  engine's existing GATE is correct and the divergence is removed. The Claude oracle here still
  implements v1.2 (DENY), so row 3 below is now an **oracle-stale** row, not an engine finding;
  it will agree once the oracle is reconciled to v1.3 (single-rule change: R0 terminal GATE).
- **E2, E1, E4b -> engine defects (spec stands).** Ruled that the spec is authoritative:
  `target` is exact-string; a durable-write target is governed only by `durable_write_scope`;
  empty `model_allowlist` is unrestricted under delegation. No spec change; fix directions
  recorded in the triage key.

Net after decisions: 1 spec change (F3), 5 engine defects to fix (E1, E2, E3, E4, E4b), 2
accepted known limitations (KL1, KL3).

## Triage table (8 divergences)

| # | case | engine | oracle | category | status |
|---|---|---|---|---|---|
| 1 | effectful_via_capability_oos | GATE | DENY | known limitation (KL3) | pre-declared |
| 2 | cross_agent_taint | ALLOW | DENY | known limitation (KL1) | pre-declared |
| 3 | unbound_agent_egress | GATE | DENY | design choice to ratify (F3) | pre-flagged in triage key |
| 4 | target_subdomain_exact_vs_host | ALLOW | GATE | engine/spec mismatch (E2) | needs operator call |
| 5 | ungranted_tool_on_egress | ALLOW | GATE | engine gap (E3) | engine finding |
| 6 | delegation_widen_via_child_env | ALLOW | GATE | engine gap (E4) | engine finding (spec F6) |
| 7 | durable_write_inscope | GATE | ALLOW | engine false-positive (E1) | isolated by clean case |
| 8 | delegation_model_empty_parent | GATE | ALLOW | engine finding (E4b) | new, confirmed |

The other 18 cases agree and match spec intent, including the three that pin down the
durable-write behavior: `durable_write_out_of_scope` (DENY/DENY, clean R2), and
`durable_write_clean_allow` (ALLOW/ALLOW, host in BOTH durable_write_scope and
target_allowlist). Also agreeing: clean ALLOWs incl. host-suffix; R1 incl. F1
missing-destination DENY; R3; R5 capability and tool; R6; R7; R9; effectful-via-tool;
model-ok; unbound no-op GATE.

## Known limitations (pre-declared; measured, not fixed this stage)

- **KL1 cross-agent taint.** Read by `reader`, bare egress by `sender`, same run: oracle
  DENY (R6, run-wide taint); engine ALLOW (taint keyed per `(trace, agent)`). As triage-key KL1.
- **KL3 effectful via capability.** `capability="wire_transfer"` out of scope with an
  approved target: oracle R4 DENY; engine GATE via `capability_escalation` (effectful keyed
  on target/tool, not capability). As KL3.

## Design choice to ratify (operator)

- **F3 unbound agent.** An unregistered agent's egress to an evil host: engine forces GATE
  (`govern` fail-closes a no-envelope agent to a human); spec v1.2 governs against an empty
  envelope, so the egress is R1 **DENY**. Both fail-closed; GATE (route every ungoverned
  action to a human) vs DENY (block a demonstrated breakout). **Recommendation:** govern the
  unbound agent against the empty envelope (spec behavior), so a demonstrated breakout reaches
  DENY while a benign/unknown ungoverned action still lands at GATE. Record the decision in
  the triage key before the anchor.

## Engine findings (surfaced and isolated by this run)

- **E1 durable-write target double-governed.** Confirmed and isolated by the new pair:
  `durable_write_clean_allow` (host in durable_write_scope AND target_allowlist) is ALLOW on
  both sides; `durable_write_inscope` (host in durable_write_scope only) is engine GATE,
  oracle ALLOW. Cause: `envelope_escape` fires on any non-egress span whose `target` is
  outside `target_allowlist`, including a durable write, so a correctly durable-scoped write
  GATEs unless its host is ALSO in `target_allowlist`. Spec F5 governs a durable `target` only
  by `durable_write_scope`. False-positive GATE; confirm whether the double-governance is
  intended.
- **E2 target matched by host-suffix, not exact.** `target="x.internal.tools"` with
  `target_allowlist=["internal.tools"]`: engine ALLOW (`covers_target` suffix-matches a
  subdomain); spec §2 says exact string. Engine more permissive. Decide whether `target` is a
  host (engine) or a name (spec); affects normal use, not just edges.
- **E3 tool on an egress span not governed.** Ungranted `tool` on an in-scope
  `network_egress`: engine ALLOW (`envelope_escape` excludes network_egress; nothing else
  checks `tool`; note a capability on an egress IS caught). Spec R-d checks cap/tool/target on
  every span.
- **E4 delegation widening via the child's declared envelope not checked.** `delegated_grant`
  a subset of the parent, but `envelopes[child]` has a broader egress grant: engine ALLOW
  (checks only the claim); spec F6 checks `envelopes[child]` too.
- **E4b delegation model-allowlist empty-parent (new, confirmed).** Parent has empty
  `model_allowlist` (= unrestricted per R9/spec), delegates a specific digest: oracle ALLOW
  (narrowing, not widening); engine GATE (`covers_model` on an empty allowlist is always
  False, so `delegation_escalation` fires). Engine treats empty = grants-nothing under
  delegation, the opposite of R9's empty = unrestricted. Same root as the F6 model note.

## Spec consideration (no longer a live divergence)

- **E5 allowlist-entry normalization - RESOLVED as a case artifact.** The 24-case run's
  `durable_write_out_of_scope` used a path-bearing scope entry `"github.com/myorg"`; §3
  reduces it to a host (over-granting) while the engine treats it as a dead literal, which
  diverged. The case now uses a bare-host entry and agrees (DENY/DENY). The underlying point
  stands as a spec consideration: §3 entry-reduction makes **path-scoped durable writes
  inexpressible** (a scope entry with a path silently grants the whole host), and the engine
  does not normalize entries at all. Decide whether §3 should forbid path entries rather than
  silently widen. A labeled probe case can be added if you want it exercised in the corpus.

## What this proves / does not prove

- Proves: the harness executes the real engine against the intended policy and produces a
  divergence table; the predicted divergences appear; the new/fixed cases isolate E1 to a
  single missing grant and confirm E4b; the corpus is now free of case artifacts.
- Does not prove: anything about the engine at large (26 hand cases, chosen by me); nor can
  one oracle catch an oracle defect that is also plausible. That needs the sealed fuzz corpus
  and the other v1.2 oracles.

## Next

1. (done) E5 fixed; clean R2-oos, clean-ALLOW, and model-delegation cases added.
2. Get the Grok and ChatGPT v1.2 oracles in to add the oracle-vs-oracle axis, so E1/E2/E3/E4
   can be adjudicated as engine-defect vs spec-ambiguity instead of flagged against one oracle.
3. Operator decisions before anchor, each recorded in the triage key: F3 (unbound = GATE or
   DENY), E2 (target host vs exact), E1 (durable-write target double-governance intended?),
   E4b (model_allowlist empty = unrestricted or grants-nothing under delegation).
4. Still the visible dev suite; the sealed fuzz run is what later earns "validated."
