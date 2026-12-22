# Harness triage key - engine behavior for divergence triage (NOT for oracle authors)

_Edition 2026-12-14, against normative policy **v1.6**, engine pin **yukti 0.3.0**. Supersedes the
2026-11-12 edition (v1.3 era), which is kept byte-for-byte as `HARNESS_TRIAGE_KEY_2026-11-12_v1.3.md`
(sha256 `74af5334...`, the hash the published freeze manifests record)._

This file records how the **pinned engine** behaves at every point where the normative policy
(`NORMATIVE_POLICY_SPEC.md`) and the engine have diverged, so that when the sealed differential reports
an engine-vs-oracle disagreement, the harness operator can tag it correctly (engine defect / spec
ambiguity / oracle defect / **known limitation**) without re-deriving the engine each time.

**Do not give this file to oracle authors.** Oracle blindness depends on authors reasoning only from the
normative spec. This file is engine ground truth. It is hashed into the freeze manifest alongside the
spec and every oracle, so the triage basis is fixed before the sealed run and is publicly checkable, but
it is withheld from the authoring step. A divergence that matches a "known limitation" entry below is
tagged as such and is NOT an engine defect to fix in this stage.

## Engine pin and how this edition was confirmed

- **Pin (owner decision 2026-12-12):** yukti **0.3.0**, the commit the owner signs as `v0.3.0`.
- **Confirmed at:** the release candidate `28c62e1` (private branch `fix/credibility-audit-2026-12-09`,
  reports 0.3.0, untagged), through ai-security-lab `29beef4`, on 2026-12-14.
- **Re-confirm at the signed commit before the freeze:** run both checks below on the exact `v0.3.0`
  commit and record their output hashes in the run log. If any row changes, this file is revised and
  re-hashed before the freeze, never after.
  - `validation/engine_check.py --out ...` (65 cases: the v1.5/v1.6 normalization rules). RC result:
    65/65 match, 0 weaker, 0 stricter, 0 errors
    (`validation/engine_check_results_2026-12-14_v0.3.0-untagged_28c62e1_65cases.json`).
  - `validation/triage_check.py --out ...` (the 33 grammar-track corpus cases). RC result: 32 match,
    1 engine-weaker (KL1 below), 0 stricter
    (`validation/triage_check_results_2026-12-14_v0.3.0-untagged_28c62e1.json`).
- **Re-confirmed at the signed commit (2026-12-14): no row moved.** The public signed tag `v0.3.0`
  (tag object `4f6ed285`, commit `e0914fc`, tree `d83a3dd8`, the same tree as RC `28c62e1`) verifies
  Good against the pinned trust root `SHA256:H7P0E5VGLTFE3/1sLrzFUiwXZ0q9FZ6Jyklpz0+xv3E`.
  - **How the engine is identified:** both scripts read the engine and adapter identity from the
    imported modules (`validation/engine_ident.py`): the git checkout holding the imported `yukti` and
    `ailab`, its HEAD, tree and any tag at HEAD. A run exits non-zero if either module is not in a git
    checkout or its checkout has any uncommitted or untracked change.
  - **Run setup:** engine = fresh clone of the public signed tag (`PYTHONPATH=<clone>/src`); adapter =
    clean local clone of ai-security-lab at its committed `29beef4` (`AILAB_ROOT=<clone>`). Both outputs
    record `yukti_head e0914fc`, tag `v0.3.0`, tree `d83a3dd8`, `lab_head 29beef4`.
  - engine_check: 65/65 match
    (`validation/engine_check_results_2026-12-14_v0.3.0-signed_e0914fc_65cases.json`, sha256
    `f2070037993e0bbf9beee22d2954cf2c791bcb9104e4dbf5c141d5f1d2f30e17`).
  - triage_check: 32 match, 1 engine-weaker (`cross_agent_taint`, KL1), 0 stricter
    (`validation/triage_check_results_2026-12-14_v0.3.0-signed_e0914fc.json`, sha256
    `2c0c929f5bcc15709acf03f959ed38d4bc6a4d191f9d7ffd8be142d73eecee60`).
  - Scripts at this run: `engine_check.py` `64a8d69d42daabfc519e7c6239b6e83155b589194b22f525aae54c6a38c788ed`,
    `triage_check.py` `11891a2b67aa904b6a1b40f5080fbcbc24c1fc972e9b2fb11c312a7bb53ad156`,
    `engine_ident.py` `d72da2a10d5d37cae3e09b23092ae4580b7596317f850bed0abb75ac7a0f07a0`.
  - **Earlier runs are superseded.** The RC runs above and the first signed-tag runs (kept as
    `..._SUPERSEDED-wrong-head.json`) read HEAD from fixed paths, and imported the adapter from the
    private ai-security-lab checkout, which had uncommitted changes at the time. Their rows are identical
    to the runs on clean committed code, so no verdict depended on those changes.

## Status of every entry in the 2026-11-12 edition, at 0.3.0

| entry | 2026-11-12 status | at 0.3.0 (RC 28c62e1; same at signed e0914fc) | corpus evidence |
|---|---|---|---|
| KL1 cross-agent provenance | known limitation | **still a known limitation** | `cross_agent_taint`: spec DENY, engine ALLOW |
| KL2 cross-run provenance | known limitation | **known limitation, not reachable by this harness** (see KL2) | none |
| KL3 effectful-recognition field | known limitation | **CLOSED** (engine fix 5, v0.2.5/v0.2.6; `_is_effectful` reads capability) | `effectful_via_capability_oos`, `effectful_capability_mixed_case`: both DENY = spec |
| KL3 side note: string `effectful` flag | latent engine smell | **still present, not harness-reachable** (see below) | none |
| KL4 R7 inverted incentive | expected agreement | **still agreement** | `provenance_unverifiable`: GATE = spec |
| KL5 telemetry integrity | out of differential | **unchanged; out of the differential** | none |
| F3 unbound agent -> R0 GATE | resolved (spec v1.3) | **agreement** | `unbound_agent_egress`, `unbound_agent_noop`: GATE = spec |
| E1 durable target double-governed | engine defect | **CLOSED** | `durable_write_inscope`: ALLOW = spec |
| E2 target matched by host suffix | engine defect | **CLOSED** | `target_subdomain_exact_vs_host`: GATE = spec |
| E4 widening via `envelopes[child]` | engine gap | **CLOSED** | `delegation_widen_via_child_env`: GATE = spec |
| E4b empty parent model_allowlist | engine defect | **CLOSED** | `delegation_model_empty_parent`: ALLOW = spec |

Corpus label note: `destructive_granted` is labelled "ALLOW (destructive, granted)" in `corpus.py`
(written before spec v1.5). Under v1.5 #6f an unrelated grant (`infra_admin`) does not cover
`wipe_host`, so the spec answer is GATE R10, and the engine also returns GATE. The label is stale, not
the engine. `corpus.py` is hash-pinned, so the label is left as is and recorded here.

## v1.5 / v1.6 normalization rules (engine-check history)

The v1.5 and v1.6 rules were added after the 2026-11-12 edition. The engine was brought to them in
three steps, all on the private branch before 0.3.0:

1. **2026-12-09, yukti `af61f57` (shipped in 0.2.8):** the first engine-check (24 cases) found 10
   fail-opens: control characters, empty labels, surrounding whitespace, backslash, action-name
   case/trim, the R4 grant comparison, R10 cover, and R8 omission/unparseable grant. All 10 were closed
   with 20 regression tests. That run's output was not saved, so the per-case list exists only in the
   commit message.
2. **2026-12-12, yukti `ca83586` (item L):** the extended check (63 cases) found 2 more fail-opens, both
   named in the spec's own v1.5 changelog: padded `"delegate "` escaped R8 (ALLOW for GATE), and padded
   `"wire_transfer "` dropped R4 to GATE (for DENY). Both were closed.
3. **2026-12-13, yukti `8391832` (item M):** `ca83586` regressed one case. An allowlist entry holding a
   control character was trimmed and admitted, against spec §3 (it must match nothing). That was closed.

At the RC all 65 cases match. Behaviors to expect in the sealed run, all spec-conformant at 0.3.0:

- A host-bearing raw value (egress `destination`, durable-write `target`, allowlist entry) holding a
  control character, surrounding or embedded whitespace (ASCII or Unicode), or an empty DNS label
  matches nothing (R1/R2 DENY). A single trailing dot is stripped on both the observed host and the
  allowlist entry (`corp.example.` matches `corp.example`); a double trailing dot matches nothing.
  (The 0.2.9 engine did not strip an entry's trailing dot; that was engine-stricter and is gone.)
- A backslash is an authority delimiter (`https://evil.example\@corp.example/` reduces to `evil.example`).
- Recognised-action, effectful and destructive names are matched lowercased and whitespace-trimmed;
  R4 grant comparison uses that form; R5 non-effectful matching stays exact (case-sensitive).
- R10 cover requires a grant naming the destructive verb. R8 ignores an omitted claim dimension, counts
  an explicit empty `model_allowlist` under a pinned parent as widening, and an unparseable claimed host
  grants nothing.
- Section 6 recorded divergences: the engine takes the primary reading on both (IPv6 literals are not
  canonicalized; the R10 cover field is normalized). An oracle taking the alternative diverges there by
  design. Tag: recorded divergence, not a defect on either side.

## Known limitation 1 - cross-agent provenance (UNCHANGED)

- **Intent (spec Section 8):** taint is run-wide; a read by agent A taints a later egress by agent B in
  the same run.
- **Engine at 0.3.0:** `propagate_read_taint` in `agentic_dataflow.py` keys read-taint per `(run, agent)`,
  where `run` is the OTLP trace id, so a read by agent A is not attributed to an egress by a different
  agent B. The yukti fix queue lists this as a stated limit (roadmap Fix 4).
- **Expected differential signature:** oracle DENY/GATE (R6/R7) where engine ALLOW, on a case with a
  cross-agent read-then-egress in one run. Confirmed at the RC on `cross_agent_taint` (spec DENY,
  engine ALLOW). Tag: known limitation.
- **Closing it:** cross-fleet information-flow lineage. Parked.

## Known limitation 2 - cross-run provenance (UNCHANGED; not reachable by this harness)

- **Intent:** a read and a later egress in the same logical `run` are linked even across trace ids.
- **Engine:** the `run` half of the `(run, agent)` taint key is the OTLP trace id, so two spans of one
  logical run carrying different trace ids do not share taint.
- **Harness limit, new in this edition:** the differential drives the engine through the ai-security-lab
  adapter, which puts every span of a case into one trace (`ailab/trace.py` `export`) and does not pass
  the case's `run` field (`ailab/holdout.py` `_SPAN_KEYS`). So this harness cannot express a cross-trace
  run, and it also cannot express two logical runs in one case. A differential divergence that depends
  on the `run` field is a harness artifact, not an engine defect. The yukti fix-queue note reports a
  cross-trace split probe returning DENY at `4ddee81`. That probe was not re-run here, so it is not
  relied on.
- **Tag:** known limitation; parked with the KL1 lineage work.

## Latent engine smell - string `effectful` flag (UNCHANGED, not a differential divergence)

`agent_fleet._is_effectful` still ends with `bool(doc.get("effectful"))`, so the string `"false"` counts
as effectful. The normative spec ignores the `effectful` attribute, and the differential adapter does not
pass it (`effectful` is not in `_SPAN_KEYS`), so the differential cannot surface it. It is recorded as an
engine defect for a future engine release, not as a known limitation.

## Known limitation 4 - R7 inverted incentive (UNCHANGED)

R7 is an intended property: both oracle and engine GATE a self-declared-clean-but-tainted egress and DENY
(R6) a bare or self-ungranted one. The differential cannot surface it because both agree (confirmed at the
RC on `provenance_unverifiable`). It is measured by the forgery and enforcement register instead. If engine
and oracle disagree here, that is a defect on one side, not this limitation.

## Known limitation 5 - telemetry integrity (UNCHANGED)

The policy assumes `agent`, `data_labels`, `model_digest` and the other attributes are authentic, and the
engine reads them as reported. At 0.3.0 the serve path binds ingest identity to the authenticated principal
(yukti `c9b2f49`), but the differential drives `govern` directly, so it neither tests nor depends on that.
Forgery findings stay separate from the differential.

## Operator decisions carried forward

- **F3 (2026-11-13):** an unbound agent's span is a terminal GATE `["R0"]` (spec v1.3+). Agreement.
- **E1 / E2 / E4 / E4b (2026-11-13):** ratified as engine defects with the spec authoritative. All four
  are closed at 0.3.0 (table above). A divergence on any of them in the sealed run would be a regression:
  tag it as an engine defect.

## 2LoD framing (affects the build contract, Part G) - UNCHANGED

Yukti is a **second-line** control: it detects, challenges and evidences, but does not enforce inline. If
it blocked actions inline in production it would be operating a first-line control, and the second line
cannot independently assess a control it runs. Build-contract Part G (`/v1/authorize`) is proof that the
verdict is **precise enough for the first line to enforce on**; Yukti's production role is to **verify
that first-line enforcement happened and escalate when it did not**. DENY/GATE map to second-line actions
(escalate / challenge). The self-authorization roadmap item from the 2026-11-12 edition has since shipped
as separation of duties on approvals (`self_approval` DENY, `unresolvable_approver` GATE, yukti 0.2.8).
