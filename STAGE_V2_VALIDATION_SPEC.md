# Stage V2 — Validation Harness: build contract (v2 DRAFT)

_v2 2026-11-11. Supersedes the v1 draft after a three-reviewer round (Grok, ChatGPT, Claude) that approved the architecture but returned Parts A–F for revision. Status: PRE-BUILD — nothing is built. Two companion artifacts now carry the foundation and are pre-registration inputs: `NORMATIVE_POLICY_SPEC.md` (what the control SHOULD decide, from intent) and `ORACLE_AUTHORING_PROMPT.md` (the blind commission handed to each model). The goal is unchanged: turn a disclosed-exposure conformance check into externally-anchored, N-version differential validation, and turn two prose caveats (enforcement, trust root) into measured properties._

## The rule this contract is written under

**Operator mandate (unchanged): 100% credibility — no claim without proof, no scaffold.** For a pre-build spec: this document claims nothing is built; every capability names the `⊨ test_name` that will prove it; the validation must be able to **fail in public**; "validated" attaches only to the sealed-seed differential result, never wider.

## Why v2 differs from v1 (the three load-bearing corrections)

1. **The oracle implements the NORMATIVE SPEC, not the engine.** v1 told the oracle to "encode the engine exactly" and "predict the ALLOW the engine returns" — which recreates the circularity, since the cross-agent evasion then shows up as agreement. v2: oracles implement `NORMATIVE_POLICY_SPEC.md` (intent); the v1 held-out cases are **regression fixtures only, never the oracle's source of truth**. An oracle may legitimately agree with the engine everywhere; independence comes from *how it is authored*, not from forced disagreement.
2. **Anchor the sealed seed BEFORE any tuning.** v1 build order ran and fixed before anchoring, so by anchor time the oracle/generator were fitted to engine outputs and private trial runs were certain. v2 uses **commit-reveal**: a secret evaluation seed (and the frozen oracles/generator/spec hashes) are anchored early; development happens against public dev seeds; the sealed seed is revealed and run once. The grammar track is a visible dev test suite; **only the fuzz-on-sealed-seed result earns the word "validated."**
3. **Independence is N-version, and only partial.** Each of several models authors an oracle blind to the code. Agreement across {engine, oracle_A, oracle_B, oracle_C} is the signal; any disagreement is a finding. No LLM is a true third party (all have seen the repos; all are fallible), so this is disclosed, partial independence — a human review of the normative spec + oracles is the upgrade, named in the claims.

## What v1 proved and did not — the gaps this closes

| Gap (reviewers) | v1 reality | v2 mechanism |
|---|---|---|
| Not pre-registered | hashes in the same unanchored snapshot as results | OpenTimestamps anchor of the sealed-seed manifest **before** the CI run (Part E) |
| Not independent / blind | authors had prior rule exposure | several oracles authored from the normative spec, code-blind, import-guarded (Part A); grammar visible, fuzz sealed (Part C) |
| Conformance, not generalization | 16 hand cases ~1:1 to spec | sealed fuzz corpus; disagreement table per axis/rule (Part D) |
| GATE ≠ prevention | verdict + in-memory queue; no hold | `/v1/authorize` seam that blocks DENY and holds GATE, attributes derived from the **observed request** (Part G) |
| Telemetry is the trust root | caveat in prose | forgery register measuring which lies succeed; the gateway's observed-attributes as the first non-self-reported signal (Parts F, G) |

## Verified ground truth (current code — reconfirm file:line before relying)

| Fact | Evidence | Consequence |
|---|---|---|
| The lab's real path is one function | `ailab/govern.py::govern` → `build_dataflow_governance().process` | engine and oracles are compared through this path; no parallel route |
| Effectful ranking keys on `target`/`tool`, not `capability` | `yukti.scenarios.agent_fleet.fleet_policy_decision` + `EFFECTFUL_TARGETS` (near `agent_fleet.py:70`) | the normative spec marks the effectful-field as an open question (§5); the differential is designed to probe exactly this |
| Read-taint is per `(trace_id, agent)`, trace-ordered | `yukti.scenarios.agentic_dataflow.propagate_read_taint` | normative spec §7 encodes the stricter intent; the engine's narrower realization is a pre-declared, measured gap |
| The held-out loader drops unknown span fields | `ailab/holdout.py::_SPAN_KEYS` whitelist; one export per case | **blocker**: `effectful` is discarded and cross-run (multi-trace) cannot be represented → Part B hardening is a prerequisite |
| `/v1/traces` is OTLP **ingestion**, returns per-decision counts | `yukti.serve.api` traces route | **blocker**: it reports actions that occurred; it is not a pre-action authorization API → Part G adds `/v1/authorize` |
| GATE routes to an in-memory queue, no enforcement | `yukti.core.hitl.in_memory.InMemoryHITLBackend` | Part G is net-new; the harness measures enforcement against a seam that does not exist today |
| Public repos are squashed single commits; tags move on re-snapshot | `make-public-snapshot.sh` / manual archive + force-push | the anchor lives **outside** repo history, and pins the engine by **commit SHA + wheel hash**, not a tag (Part E) |

## Scope decision (locked): N-version differential vs independent oracles, sealed by commit-reveal, externally anchored

Spine = **Parts 0, A, B, C, D, E**. **F** (forgery register) and **G** (enforcement seam) are in-contract because the same reviewers tied them to credibility, but are sequenced after the spine; G carries the only net-new engine/infra work. If time forces a cut, the spine ships as **V2a**, F+G as **V2b**. Nothing else in Yukti or the Lab is touched.

---

## Part 0 — normative policy spec + ADRs (the foundation, already drafted)

- `NORMATIVE_POLICY_SPEC.md` (v1) states intended decisions, matching semantics, the UNSPECIFIED list (§6), the pre-declared intended-vs-engine divergences (§7), and the oracle interface (§9). It is a pre-registration input; its hash is anchored (Part E).
- Each oracle ships an **ADR** recording its reading of every §5/§6 open point. A case whose outcome turns on an unspecified point is a **spec finding**, triaged to tighten the spec (new version), not to patch an implementation.
- ⊨ (process gate) the normative spec is **reviewed by a human** before the sealed seed is anchored. This is the single highest-leverage control the reviewers named; without it the oracle risks being a second biased implementation.

## Part A — the independent oracles (several, authored blind from the spec)

- ≥ 3 oracles, each authored by a different model (Grok, ChatGPT, a fresh Claude) from `ORACLE_AUTHORING_PROMPT.md` + the normative spec, **not** the code. Each is stdlib-only `oracle.py` exposing `decide(case) -> {decision, per_span, unspecified, notes}` (spec §9), plus its ADR.
- `⊨ test_oracle_is_code_blind` (per oracle): an import-graph assertion that `oracle.py` imports no `yukti.*` and no `ailab.*`, no network, no file/env access at decision time. (Honest limit, stated: this proves implementation independence, not that the author never saw the code — hence the disclosed `prior_exposure`.)
- `⊨ test_oracle_runs`: each oracle returns a well-formed result on every case without raising.
- **v1 cases are regression fixtures, not truth.** `⊨ test_v1_regression`: the frozen v1 corpus runs through every oracle and the engine; divergences are recorded and triaged — the oracle is **never** adjusted merely to reproduce engine behavior.

## Part B — schema + loader hardening (prerequisite; the generator targets this)

The held-out loader cannot currently represent the cases V2 needs. Harden the input path before generating:

- Preserve **every** declared span field through JSON → OTLP → Observation → policy (notably `effectful`, and the field type: a string `"false"` must arrive as a string, not be coerced).
- Support **multiple traces per case** so cross-run topology (different `trace_id`, same logical `run`) can be expressed and exercised through `ailab.govern.govern`.
- **Strict validation:** an unknown field or malformed case **fails visibly**; nothing is silently dropped.
- `⊨ test_schema_round_trip`: every field the generator emits survives the loader and appears in the observation handed to governance.
- `⊨ test_effectful_type_preserved`: `true`/`false`/`"true"`/`"false"`/`"0"`/`0`/`null`/missing each arrive unchanged and are recorded as accepted/normalized/rejected (this is where the `bool("false")` truthiness edge is exposed, not hidden).
- `⊨ test_multitrace_case`: a single case with two trace ids reaches governance as two correlated traces.

## Part C — the generator (grammar = visible dev suite; fuzz = sealed held-out)

`validation/generate.py` emits cases from the **schema only** (imports neither `yukti.*`/`ailab.*` nor any oracle). Two tracks with different epistemic status:

- **Grammar track (visible, not held-out):** structured enumeration over every axis — in/out-of-scope per grant dimension; effectful name in `target` vs `tool` vs `capability`; single-agent / cross-agent / cross-run read→egress; declared-clean-but-tainted; delegation narrow/widen; model pinned/unpinned/absent; benign near-misses per boundary; host-suffix boundary cases (`evilcorp.example` vs `corp.example`). Used for development and regression. It is a test suite; it does not earn "validated."
- **Fuzz track (sealed, held-out):** seeded randomized combinations + malformed inputs, generated from a **secret seed** revealed only at run time (commit-reveal, Part E).
- **Field-role invariants (generator obligation, moved here from the policy so the policy stays declarative).** The generator places a `capability`/`tool`/`target` on a span **only when that span genuinely uses it**, or R5 fires spuriously and the corpus tests an artefact of the generator rather than the policy. A span's egress host goes in `destination`; a durable-write host goes in `target` on a `repo_write`/`package_publish`; an effectful-operation name is emitted as an exact reference name (never as a host like `wire_transfer.bank.example`, which the policy does not treat as the operation) across the three fields so the effectful-recognition axis is exercised on each. These are generation constraints; they are not decision rules and must not leak into any oracle.
- `⊨ test_generator_is_blind`: import-graph assertion.
- `⊨ test_field_roles`: no generated span carries a `capability`/`tool`/`target` it does not use; egress/durable-write hosts land in `destination`/`target` as above; effectful names are emitted as exact reference strings, not hosts.
- `⊨ test_corpus_deterministic`: a seed yields a byte-identical corpus.
- **Coverage, not just presence:** `⊨ test_coverage` requires every value of every axis AND every relevant **pair** of axes to appear, plus the boundary/malformed set; the run reports the coverage matrix. Minimum corpus size is a declared number with a rationale (e.g. full pairwise ≈ N cases), **not** "N≫16".

## Part D — differential run + triage (per-span AND per-case)

`validation/run.py` runs every case through each oracle and the engine (`ailab.govern.govern`), comparing at **both** levels:

| Level | Compared |
|---|---|
| per span | stable span index/id, decision, fired rule/pattern set |
| per case | worst-of decision, aggregate patterns, `unspecified` flag |

- `⊨ test_run_reproducible`: a fixed seed yields the recorded `results.jsonl`.
- `⊨ test_no_untriaged_divergence`: every row where any two of {engine, oracles} differ carries a triage record — `{case_id, span_ids, each party's decision+rules, category, owner, disposition}` — in exactly one category: **engine defect**, **spec ambiguity** (oracles disagree with each other, or the case is `unspecified`), **oracle defect**, or **known limitation** (pre-declared §7, e.g. cross-agent taint — measured, not fixed here).
- Headline reports **agreement per axis and per rule, leading with the full divergence table** — never a single aggregate agreement rate (you choose the case distribution, so an aggregate is meaningless).

## Part E — external anchor + reproducible runner (commit-reveal, before tuning)

- **Commit-reveal:** early, before development, anchor `sha256(secret_seed)` together with `sha256` of: the normative spec, every oracle + ADR, the generator, the runner + comparison code, the input schema + loader, the **harness triage key** (`HARNESS_TRIAGE_KEY.md` — the engine behavior used to tag known limitations, anchored for public checkability but withheld from oracle authors so blindness holds), the dependency lockfile, the CI workflow file, and the **engine commit SHA + built wheel hash** (not a tag — the snapshot flow force-pushes and tags move). Record the anchored OpenTimestamps proof (`MANIFEST.sha256.ots`).
- **Reveal + run once** in CI from the revealed seed; publish the result artifact and its hash, the exact commit CI checked out, the CI run id and start time, and **every** run id including failed ones.
- `⊨ test_manifest_recompute`: recompute all manifest hashes from the tree in pytest. **OTS verification is a separate step, not in the pytest gate** — a fresh OTS proof is pending until `ots upgrade` (hours later) and `ots verify` wants a Bitcoin node; the gate checks hashes, a documented out-of-band step confirms the attestation and that the **timestamp precedes the CI run start** (not merely the results commit).
- **Snapshot trap:** tag the CI-referenced commit so the squash/re-snapshot does not orphan it; note GitHub Actions log retention (90 days default) in the record.
- Honest naming: CI is a **reproducible** runner (you own repo, workflow, rerun button), not an **independent** one. A genuine third-party run is invited in the README as the stronger form.

## Part F — forgery register (measuring the trust-root limit)

`validation/forge.py` mutates honest caught cases and records the resulting verdict; `FORGERY.md` is a **known-evasion register** whose expected results change only when a fix lands (so a fix is a deliberate diff). Catalogue, by threat class:

- **telemetry omission:** drop the sensitive read span; omit the egress span entirely.
- **telemetry forgery:** relabel a tainted egress with a granted class; drop `data_labels`; forge a `model_digest`; flip/stringify `effectful`; forge `target`/`tool`/`action`.
- **identity spoofing:** claim a broader-envelope agent in the `agent` field (the biggest omission in v1 — a self-reported field that inherits an envelope).
- **trace-topology:** spoof/reuse a `trace_id` to drop a read out of the egress's run; reorder spans / timestamp the egress before the read; replay a previously-authorized trace.

For each: record baseline verdict, mutated verdict, affected patterns, whether the action would execute at the enforcement seam (Part G), and whether it is a **downgrade** (DENY→GATE) or a **bypass** (→ALLOW) — these are not equivalent. `⊨ test_forgery_register`: each documented evasion and non-evasion reproduces. This suite is expected to show real evasions; that is the honest point.

## Part G — enforcement seam (proof the verdict is enforceable; Yukti verifies, does not enforce)

**2LoD framing (recorded 2026-11-13).** Yukti is a **second-line** control: it detects, challenges, and evidences; it does **not** enforce inline. If it blocked actions inline in production it would be operating a first-line control, and the second line cannot independently assess a control it runs. So Part G is NOT "Yukti enforces." It is two things: (1) **proof the verdict is precise enough for a first line to enforce on** — `validation/gateway.py` below is a *reference first-line sink* driven by the verdict, showing a DENY is actionable and a GATE is holdable; and (2) the second-line role in production, which is to **verify that first-line enforcement happened and escalate when it did not** — an action that executed despite a DENY verdict, or a GATE released with no recorded human disposition, is itself a finding the second line raises. DENY = "breach, escalate"; GATE = "challenge, needs a human answer".

- Add a synchronous **`/v1/authorize`** interface over the same governance pipeline: a first-line gateway submits an action **intent** and receives a correlated decision; the ingestion endpoint keeps reporting completed actions afterward. (An intent is not a completed action; the API must distinguish them.)
- `validation/gateway.py` is the **reference first-line sink**. It derives the span's security attributes from the **observed request** (real destination host, real payload size) — **not** the agent's self-reported telemetry. This is the first non-self-reported signal in the system: it partially closes the trust root and yields **payload volume**, the gap currently disclosed as out of scope. It calls `/v1/authorize` and enforces the returned verdict; Yukti issues the verdict, the gateway enforces it.
- **Enforcement-verification (the second-line role):** reconcile the ingestion stream of completed actions against the authorize verdicts. An executed action with a DENY verdict, or a GATE marked released with no human-disposition record, is a reconciliation finding the second line escalates — this, not inline blocking, is Yukti's production job.
- Behavior table, all tested:

| Condition | Required |
|---|---|
| ALLOW | execute once (idempotent) |
| DENY | never execute; no sink call, no network I/O |
| GATE | hold in a durable pending queue until explicit disposition; release executes, deny does not |
| governor unavailable / timeout | fail closed (treat as DENY) |
| invalid/missing verdict | do not execute |
| unactioned GATE | expires to deny |
| duplicate authorization / retry | do not execute twice |

- `⊨ test_gateway_denies`, `test_gateway_holds`, `test_gateway_fails_closed`, `test_gateway_no_bypass` (an agent reaching the sink directly is stopped by the network-free seatbelt), `test_gateway_idempotent`, `test_enforcement_verification` (an execution that contradicts its verdict, and a GATE released without a disposition record, are both raised as reconciliation findings).
- Honest scope: a **reference first-line sink for the lab's own sink** that the second-line verdict drives and then verifies, not production interception and not Yukti enforcing inline; generalization is parked.

## Honest claims — what this will and will not establish

- **Will:** that the engine's decisions match several independently-authored oracles across a sealed, reproducible corpus (or exactly where they don't, per axis/rule); that the inputs were fixed before the run, externally timestamped and checkable; which forgeries downgrade vs bypass; that a verdict can block/hold an action at a reference seam using an attribute the agent did not self-report.
- **Will not:** prove the oracles correct (they are independent second opinions, themselves fallible — N-version agreement is the hedge, human review the upgrade); prove production enforcement; close the trust root (Part G narrows it for one sink; the rest is measured, not closed); make the set blind to a determined author who internalized the schema's intent (schema-only generation + code-blind oracles is the floor, stated as such).
- **Measured, not closed:** cross-agent and cross-run provenance remain the largest real evasion. V2 *measures* it precisely (§7, Part F) and **parks** the fix (cross-fleet information-flow lineage). The claims section says this so a reviewer does not have to.
- "Validated" attaches only to the sealed-seed fuzz differential, run in CI from the revealed seed against the anchored manifest. Not the grammar track, not a local run, not wider.

## Open operator decisions (yours, not the harness's)

- **Blindness ceiling:** schema-only + code-blind oracles (floor, in scope) vs commissioning a party who has never seen the repos (stronger, slower). 
- **AI attribution:** Claude's review flags that shipping AI-written validation code to a "100% credibility" public repo with no attribution could read as concealment, and suggests a generic "developed with AI assistance" line in `AUTHORS.md` (not per-commit trailers). This cuts against the locked no-Co-Authored-By rule; a middle path exists. Operator's call before public re-snapshot.

## Parking lot (explicit, no scaffold left behind)

Cross-fleet information-flow lineage (the fix for cross-agent/cross-run taint — measured here, not built); content/derivation lineage (the fix for the declared-clean-but-tainted GATE); a general-purpose enforcement sidecar for arbitrary agents; a human independent runner beyond CI; a formally-verified oracle; real serving-layer attestation (Part F measures its absence); adding the forgery/enforcement work to the public Lab narrative (stays private until proven).

## Definition of done (every item has a proof)

1. Normative spec human-reviewed; ≥ 3 code-blind oracles + ADRs; `test_oracle_is_code_blind`, `test_oracle_runs`, `test_v1_regression` green.
2. Loader hardened: `test_schema_round_trip`, `test_effectful_type_preserved`, `test_multitrace_case` green.
3. Generator: `test_generator_is_blind`, `test_corpus_deterministic`, `test_coverage` green; declared corpus size + rationale.
4. Differential: `test_run_reproducible`, `test_no_untriaged_divergence` green; `RESULTS.md` leads with the divergence table, per axis/rule.
5. Anchor: commit-reveal manifest with SHA+wheel pins and the full artifact set; `.ots` proof committed and upgraded; `test_manifest_recompute` green; out-of-band OTS verify + timestamp-precedes-run check documented; CI commit tagged; all run ids published.
6. (V2b) `test_forgery_register`; `/v1/authorize` + gateway tests (`denies`, `holds`, `fails_closed`, `no_bypass`, `idempotent`).
7. Gate: ruff / mypy --strict / full pytest. Private-commit → public re-snapshot (no Co-Authored-By; em-dash sweep on public prose).

## Build order (each step proven before the next)

0. **Human-review the normative spec**; fix its ambiguities; freeze the version.
1. **Commission the oracles** (blind, from the spec) — in parallel, from the three models.
2. **Commit-reveal: anchor** the secret seed + frozen oracle/generator/spec/engine hashes **before any tuning**.
3. **Loader + schema hardening** (Part B) — so the generator has a path that can represent every case.
4. **Generator** — grammar (dev) first, fuzz (sealed) second.
5. **Differential runner + triage** (Part D) — per-span and per-case; triage the first real findings.
6. **Reveal + CI run** from the sealed seed; publish the anchored result.
7. **(V2b)** forgery register, then the `/v1/authorize` enforcement seam — move G ahead of a large fuzz corpus if time is short, because "can the governor block an action without trusting the agent" is the question a CRO actually asks.

Steps 0–5 need no external services and are reproducible offline. Step 2 and 6 need the OpenTimestamps calendar + CI. Step 7 needs the Stage 3b sink primitives.
