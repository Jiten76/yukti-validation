# Success criteria, v1.2 (2026-12-12)

Published 2026-12-19. The criteria and thresholds are v1.2 as approved, with the owner's 2026-12-19 change to SC10. Status lines and measured figures are updated to the 2026-12-19 run; the 2026-12-12 figures are kept, dated, as the baseline.

The portfolio is done when every criterion below passes. After that, building stops. New work needs a new dated version of this file, approved by the owner, saying which criterion it adds and why.

Each criterion is a check: a command or a published artifact, with a pass condition. A criterion is met only when the check passes from a fresh clone. A criterion an agent cannot check is not met.

Run them all from a virtual environment: `python3 -m venv .venv && .venv/bin/python criteria/criteria.py`. It clones the five repos, prints PASS, FAIL or MANUAL by ID, writes JSON, and exits with the number of failures so CI can gate on it.

## Invariants: must never regress, enforced in CI from now on

| ID | Invariant | Check |
| --- | --- | --- |
| I1 | No LLM call in any decision path | CI fails if a model client is imported under the decision modules |
| I2 | No actor-emitted field can move a verdict toward ALLOW by being changed, re-cased, padded or omitted | Property test: for every rule, mutate or drop each payload field the actor controls; the verdict never loosens. This catches the whole class C6 belongs to, not one case |
| I3 | Redaction never changes action, target, host or destination, and never wipes non-secret values | Property test over the decision fields plus a non-secret corpus |
| I4 | No secret in the leak corpus reaches the ledger through the OTLP path | End-to-end test greps the ledger file; the corpus grows with every leak found and never shrinks |
| I5 | Every release is a signed tag reachable from main, with version, tag and changelog in agreement | CI on tag push; no squash that orphans a released tag |
| I6 | Downstream repos pin the current Yukti release by commit hash | CI in Sakshi and Pramana fails if the pin is behind Yukti's newest release |
| I7 | Every number and claim in a README has a test or a check that produces it | README number gate, extended from test counts to every stated count |
| I8 | Frozen instruments never change after freeze | Hash check against the signed manifest |
| I9 | Unanchored or unverifiable evidence never passes a barrier control | Existing Pramana PRA.LOG.CN02 test, kept |

## Exit criteria by repo

### Yukti

| ID | Criterion | Pass condition |
| --- | --- | --- |
| Y1 | Conformance proven independently | Sealed differential against at least two independent oracles has run on the frozen corpus; every divergence is classified and published |
| Y2 | No known fail-open | Every finding from the Dec 9 and Dec 12 passes has a regression test, and I2 to I4 pass |
| Y3 | Judges evidence the actor did not write | At least one platform log source (gateway, IdP or Agent Mesh receipts) is ingested, and at least one rule decides from it rather than from agent telemetry |
| Y4 | Self-authorization holds against the actor's own reporting | Requester identity comes from the platform or operator record; an unresolvable requester on a gated action is GATE |

### Sakshi

| ID | Criterion | Pass condition |
| --- | --- | --- |
| S1 | One real supervised run on real enforcement | A run on Agent Mesh (or equivalent) where every listed failure scenario is caught, reconciled against logs the agent did not write, and anchored |
| S2 | Replay uses the engine's decisions | Replay recomputes verdicts with the pinned Yukti, not a stand-in |
| S3 | Current redactor | I6 passes |

### Pramana

| ID | Criterion | Pass condition |
| --- | --- | --- |
| P1 | Two assessments of systems we did not build | Agent Mesh and AWS SA3 assessments published, each finding with evidence and a barrier or friction tag |
| P2 | Verified crosswalks | Every framework mapping records a named human verifier and a date |
| P3 | Machine-check coverage | Owner sets the target number of the 43 controls; the stated number matches the code (I7) |

### Evidence and validation

| ID | Criterion | Pass condition |
| --- | --- | --- |
| E1 | Every published evidence pack verifies in one command | `verify-anchor` passes on each shipped pack as cloned, with no manual copying or renaming |
| E2 | Freeze dates independently timestamped | OpenTimestamps (or Rekor) proof published for the sealed-run manifest |
| V1 | Sealed run completed honestly | Triage key records every engine divergence found before the run, including the 0.2.8 fixes, and is re-frozen before the differential; no spec edits between re-freeze and run |

### Portfolio

| ID | Criterion | Pass condition |
| --- | --- | --- |
| F1 | A stranger can verify each repo | `VERIFY.md` in every repo; a person who has not seen the repo completes it in 15 minutes or less |
| F2 | Cross-model review converged | Claude, Grok and ChatGPT runs of the verification kit, compared against the sealed baseline; every disagreement resolved in writing |
| F3 | One human cold read | A security or risk practitioner runs F1 and writes down what confused them; each item fixed or answered |
| F4 | Readable proof | Three short write-ups: Agent Mesh assessment, the sealed-run result, and the failures found and fixed |

## Scale line

The design target is a regulated fintech: 1M containers with 80% recreated daily, 1,000 namespaces across 12 regions on 3 continents, 1M policy-as-code changes a day, 10 PB of logs a day, 100 third parties, more than 10,000 AI tools, 5,000 users each running several AI tools, and sessions that are never terminated.

The portfolio will not run 10 PB a day, and it must not claim to. It proves scale three ways: a per-core benchmark, tests that state stays bounded, and the arithmetic below, published so anyone can redo it.

**The second line never reads raw logs.** 10 PB a day is about 116 GB/s, roughly 116M events a second at 1 KB each. At the per-core rate SC1 measures (7,144 events/s on one process in the 2026-12-19 run), that would take about 16,000 cores. The first-line pipeline selects governance events (effectful actions, identity and permission changes, egress, approvals, deploys, policy changes), and Yukti judges only those, plus statistical samples for reliance testing.

**Governance event budget.** These are assumptions to be replaced with real counts:

| Source | Daily volume | Peak rate |
| --- | --- | --- |
| Policy-as-code changes | 1M | 12/s average |
| Container recreations (workload identity issuance) | 800K | 9/s average |
| Autonomous AI tools: 10,000, with 30% active at one effectful call a second | | 3,000/s |
| People using AI tools: 5,000, at 0.2 effectful calls a second at peak | | 1,000/s |
| Third parties: 100, at 10 governed calls a second each | | 1,000/s |
| Total | | about 5,000/s |

The design point is 10x that: 50,000 events a second globally. The largest region carries about 30%, so 15,000 a second per region.

**What the measurements said on 2026-12-12** (yukti `ad1590f`, before the fixes these criteria drove; the table below gives the 2026-12-19 result for each). CPU is not the constraint: at the rate SC1 measures (7,144 events/s on one process, 2026-12-19), about three cores, sharded by principal, cover the largest region. State, identity and evidence are the constraints.

- The engine retained 3.1 KB per event and never freed it. At 15,000 events/s that is 47 MB/s, so a 16 GB pod runs out of memory in about six minutes. (2026-12-19: 0.01 KB per event, SC2.)
- The ledger was one global hash chain, and one global chain cannot honor data residency across three continents. (2026-12-19: chains partition by region and shard, SC7.)
- Evidence volume at the design point was 508 bytes x 50,000/s, about 2.2 TB a day, or about 4.8 PB over a six-year books-and-records retention period. That is fine on WORM object storage, and impossible in process memory, which is where every record lived then. (2026-12-19: each decision now keeps its input, the payload as judged and the decision, 3,054 bytes per decision under SC10, so the same arithmetic gives about 13 TB a day, or about 29 PB over six years, on a file ledger.)
- With 1M policy changes a day, a decision that does not record which envelope version it used cannot be replayed for an examiner a week later. (2026-12-19: decisions record it, SC5.)
- With sessions that never end, "taint for the life of the run" was either unbounded or, as it was then, silently lost between export batches. (2026-12-19: same verdict however spans are batched, SC3; session age tracked, SC8.)

| ID | Criterion | Pass condition | 2026-12-12 | 2026-12-19 |
| --- | --- | --- | --- | --- |
| SC1 | Throughput | At least 5,000 governance events/s per core through the full serve path, redaction on | PASS | PASS (7,144/s on one process) |
| SC2 | Bounded memory in a session that never ends | Under 0.05 KB retained per event: 1M events in one session add under 50 MB | FAIL (3.1 KB, about 3 GB per 1M) | PASS (0.01 KB) |
| SC3 | Same verdict however spans are batched | A read and a later egress give the same verdict in one export or in separate exports | FAIL (DENY in one, ALLOW split) | PASS (DENY both ways) |
| SC4 | Idempotent ingest | A resent span (exporter retry) returns the same verdict and opens no new human work item | FAIL (second send is ERROR plus an intervention) | PASS |
| SC5 | Replayable under policy churn | Each decision records the envelope version hash, engine version and input digest; replay under those reproduces the verdict | FAIL (nothing recorded) | PASS |
| SC6 | Identity survives container churn | Envelopes bind to platform-attested workload identity (workload ID or service account plus image digest), never to a container ID or a span-reported name | FAIL (bound to the agent's reported name; see I2) | PASS |
| SC7 | Regional evidence | One chain per region, each anchored at least hourly, plus a daily cross-region root; no record leaves its region | FAIL (one global chain) | PASS |
| SC8 | Sessions that never end | Session age is tracked; a session past the owner-set maximum is a finding and a KRI; taint uses a bounded window, not end of run | FAIL | PASS |
| SC9 | Human queue that holds at 10,000 tools | GATEs coalesce per identity, pattern and window, so one misconfigured tool is one work item, not thousands | FAIL (one item per span) | PASS |
| SC10 | Small evidence | The ledger holds decisions, digests and pointers to the first-line WORM store, under 3.5 KB per decision (owner, 2026-12-19: was 1 KB; each decision keeps its input, the payload as judged and the decision, with their hashes, so replay and identity evidence stay on the ledger); raw logs are never copied in | MANUAL | PASS (3,054 bytes per decision, 0 raw log lines) |

The scale line also sets three Pramana controls, to be added under P1: maximum session age for human and agent sessions; every AI tool registered to a platform identity and an owner; and third-party credentials scoped, location-bound and expiring.

## Key custody

From the October 2026 incidents Wiz Research called ["Black October"](https://www.wiz.io/blog/black-october-for-ai-developer-platforms): at least nine AI developer platforms, among them Fireworks AI, Railway, Lightning AI and Northflank, disclosed incidents in which attackers went after stored credentials, above all provider keys held for many customers. At 10,000 AI tools and 100 third parties, the second line measures whether key controls hold; it does not run them.

| ID | Criterion | Pass condition |
| --- | --- | --- |
| KC1 | Our own evidence never becomes a key store | I4 leak corpus covers every major provider key format (OpenAI, Anthropic, AWS, Google, Azure, xAI, Groq, Fireworks, OpenRouter, Hugging Face, GitHub, Stripe) and none reaches the ledger |
| KC2 | No live secret anywhere in our history | A full-history scan of all five repos, force-pushed commits included, finds only marked fixtures; runs in CI |
| KC3 | Revoked means dead | Sakshi reconciles a revoke claim against the provider's own answer: the old key must fail. A revoke with no failed-call evidence is "unreported", never "corroborated" |
| KC4 | Key sharing and theft are detected | Yukti flags one provider key used by more than one workload identity, outside its scoped region, or first used from a new network within minutes of a change, judged from gateway or provider logs the agent did not write |
| KC5 | Custodian practices are scored | Pramana carries the eight custodian practices as controls, each tagged barrier or friction, with evidence; key scope and spend caps are barriers |
| KC6 | Gateways that hold keys are pinned | Every key-holding gateway in a Pramana assessment is pinned by digest; `latest` is a finding |

Status 2027-01-01: the KC6 probe is repaired; the criterion is unchanged. Against Pramana 0.2.0 the run on GitHub reported KC6 FAIL. Pramana was not at fault: the probe's manifest left out the MCP servers the bundle allows, and 0.2.0 fails such a manifest before it looks at the gateways, so its one finding did not name the gateway. The probe now plants a complete manifest, and also checks that the same gateway pinned by digest is not a finding. It passes on Pramana 0.1.0 and 0.2.0, and fails on a copy of 0.2.0 that no longer reads the gateway entries.

Status 2026-12-19: KC2 and KC6 PASS; the I4 leak corpus reports 0 of 16 key shapes reaching the ledger (KC1 has no runner row of its own); KC3 to KC5 are MANUAL.

Baseline 2026-12-12: KC2 PASS (only fixtures and AWS's published example key found). KC1 FAIL: of 16 shapes, 12 reach the ledger, including OpenAI project, Groq, xAI, OpenRouter, Hugging Face, Fireworks, Stripe and Google keys; only Anthropic, AWS, Basic auth and GitHub are caught (see I4). KC3 to KC6 not started.

## Out of scope until v1 is met

Inline enforcement in production. LLM judgment of any kind in verdicts. New domains or new repos. Dashboards and UI polish. New roadmap items beyond those named above. House-style passes that change no criterion.

## Rules for any agent working on these repos

Copy this block into each repo's `AGENTS.md` and `CLAUDE.md`.

```
Before making a change, name the criterion ID from SUCCESS_CRITERIA.md that it advances.
If no criterion fits, stop and ask the owner. Do not build it.
While any invariant (I1 to I9) fails, fix that before anything else.
Never edit a frozen instrument, a spec under freeze, or a pinned hash.
Never loosen a verdict, widen a match, or remove a test to make a check pass.
A claim is done when its check passes from a fresh clone, not when the code is written.
End every session with: criteria advanced, checks run with output, anything left failing.
```

## Status at 2026-12-25: Y1 closed by the owner (manual criterion)

Y1's three clauses are met on the public record, and the owner signed the anchor:

- **Ran on the frozen corpus:** all 33 cases of the pinned corpus ran through the pinned
  engine (yukti v0.3.0, commit `e0914fc26b6a9a90e8997977dffdc666f972df34`, public adapter
  `ce9a07a9de3c5b5b4ba3c443418526891d363358`) and three oracles: the two received independent
  oracles (Grok, ChatGPT; authored blind against spec v1.5, pinned on receipt 2026-12-08) and
  the Claude reference. Every pinned input was verified against its signed FREEZE_MANIFEST.md
  row before the run; a rerun is row-identical.
- **Every divergence classified and published:** 32 of 33 cases agree across all four
  parties; the 1 divergence (cross_agent_taint: engine ALLOW, all three oracles DENY, R6) is classified
  as the pre-declared known limitation KL1 in `validation/TRIAGE_2026-12-25.md`, exactly as the
  triage key signed 2026-12-15 predicted. The independent oracles agree with the reference on
  every case. Full tables: `validation/RESULTS.md`; raw rows: the results JSON beside it.
- **Anchored:** commit `63ab66dc89fec887ce80a866d97c8054228aa5e4`, signed tag
  `differential-2026-12-25` (verifies against the pinned trust root; its message records
  sha256(FREEZE_MANIFEST.md)).

Scope, stated plainly: the corpus is the frozen grammar track. The build contract's sealed-fuzz
track (Part C/E: secret-seed corpus under a commit-reveal anchor) was never built, and the word
"validated" stays unclaimed per that contract; `REVEAL.md` records both. Y1 as written
("sealed differential against at least two independent oracles has run on the frozen corpus;
every divergence is classified and published") is met by the run above, and the owner marks it
satisfied with this entry. This entry changes no machine-checked row: criteria.py keeps Y1 as a
MANUAL item, now answered by this dated record.

## Status at 2026-12-19 (criteria.py on yukti db0f68b, sakshi aabeabf, pramana fb35077, evidence-anchors 8890f3c, yukti-validation 2395264)

PASS (27): I1, I2, I3, I4, I5, I6, I7 (test counts only; other README numbers not yet gated), I8, I9, KC2, KC6, Y4, E1, E2, V1, S2, P2, SC1, SC2, SC3, SC4, SC5, SC6, SC7, SC8, SC9, SC10.
FAIL (0). ERROR (0).
MANUAL (11): F1, Y1, Y3, S1, P1, F2, F3, F4, KC3, KC4, KC5.

## Baseline: status at v1.2 (2026-12-12, criteria.py on yukti ad1590f)

PASS (5): I7 (test counts only), I8, I9, KC2, SC1.
FAIL (19): I1 (true today, not gated in CI), I2, I3, I4, I5, I6, Y4, E1, E2, V1, F1, SC2, SC3, SC4, SC5, SC6, SC7, SC8, SC9.
MANUAL (14): Y1, Y3, S1, S2, P1, P2, F2, F3, F4, SC10, KC3, KC4, KC5, KC6.

Fix order set then: I2, Y4 and SC6 together (identity from the platform, not the payload), then I4 and KC1 (provider key shapes; a published evidence pack must never carry a key), then SC2 and SC3 (bounded, persistent per-principal state), then I3, then I5 and I6, then SC5. Everything else waits.
