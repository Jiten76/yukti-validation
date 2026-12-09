# Freeze manifest — yukti-validation pre-registration inputs (v1.5)

**Anchored 2026-12-08; commission package regenerated to v1.5.** This manifest is anchored out of
band by an SSH-signed git tag (`freeze-prereg-v1.5-2026-12-08`) whose message records
`sha256(FREEZE_MANIFEST.md)`, signed by the trust-root key
`SHA256:H7P0E5VGLTFE3/1sLrzFUiwXZ0q9FZ6Jyklpz0+xv3E` and verifiable offline with `git verify-tag`
against `github.com/Jiten76/evidence-anchors/allowed_signers` (the one-stop trust root). From that
public tag every input listed below is tamper-evident: editing any listed file changes its hash, and
editing this manifest changes the hash the tag records — either breaks the signature.

This manifest **supersedes the v1.4 commission freeze** (tag `freeze-prereg-v1.4-commission-2026-12-08`,
which anchored the spec, prompt, bundle, and reference oracle in their v1.4 text). The spec has been
hardened to v1.5, and the prompt, bundle, and Claude reference oracle + ADR have been regenerated or
reconciled to v1.5, changing their hashes (the rows marked ★ below, plus the spec and the oracle/ADR).
The earlier tags stay in history and still verify against the manifests they anchored; this is an
additive re-freeze, not a rewrite.

**What this is, stated plainly.** This is a freeze **dated and signed today (2026-12-08)**, for
**forward** tamper-evidence: from this anchor on, none of the pre-registration inputs — the
intended-policy spec and the deliberately withheld engine-facts whose hashes appear here — can be
changed to fit a later oracle result without breaking a signature. It is **not** a claim that any
input pre-dates the engine, the assessor, or any oracle. A clean-snapshot repository carries no
dated pre-history, so ordering cannot be proven; only "fixed, signed, and independently
verifiable from this date" is claimed. (This is the same honesty correction applied to the
Pramana demo-instruments freeze.)

## Frozen inputs (sha256, files as they stand 2026-12-08)

### Public (present in github.com/Jiten76/yukti-validation)

| File | policy ver | sha256 |
|---|---|---|
| `NORMATIVE_POLICY_SPEC.md` | v1.5 | `46e950a4125a2301cd17c0aecc4bbcd1605841100538d99baade073847f29d1d` |
| `STAGE_V2_VALIDATION_SPEC.md` (build contract) | — | `fd09045c101642d26916da1b30ab89c1c345477149544c1088a1a8b876f07a6f` |
| `ORACLE_AUTHORING_PROMPT.md` | v1.5 ★ | `06e19913ed12bc6c997fc5155bfdcc6fe80310570c5aa75994ad37ef583e064e` |
| `README.md` | — | `06da8c024622c0ffaaf2bb1e5024b991ea39d29ac224daa3d5c08c7ed1ad1942` |
| `AUTHORS.md` | — | `285ad8163062b9d86ba0b60306778fa8b77fc24a521ef29aa93df2532527a92b` |
| `FREEZE_RECORD.md` | v1.3/v1.4/v1.5 notes | `506cbffa375ad8df5ecad7896f95eeb3accb60e5d58b82fba095e08a29e9e712` |

### Withheld, by design, until the independent oracle round completes (hashes published here; content not)

| File | policy ver | sha256 |
|---|---|---|
| `HARNESS_TRIAGE_KEY.md` (engine behavior at each divergence) | v1.3 ‡ | `74af5334e4c893793c1fb83322ec28b681fc44275f4f0dda49b1b31f8dd0e7d2` |
| `ENGINE_FINDINGS.md` | — | `0793d39629867a4c636c43fa62247911b36728de980215cf4068a7a47f82d136` |
| `oracles/COMMISSION_BUNDLE.md` (spec + prompt, paste-ready) | v1.5 ★ | `796e12ca8839f88a690c9ceab328e5d64a98da92b23fc6909433db68322b7073` |
| `oracles/claude/oracle.py` (reference oracle) | v1.5 | `b8a0ad610cf2ee9f37a0d0554db3e84d75a47b5ba70a3c5925797f7346eed14b` |
| `oracles/claude/ADR.md` | v1.5 | `7437b46228680f8c2e132a34193d8a2191caea4e8b2f87bc176875d10fe9e044` |
| `validation/results.jsonl` (grammar-track dev run) | — | `ee692d9ad0b52cebe8633b6b8a3d027a9cb1da3d6c9b0dcac26cc22421e1422a` |
| `validation/REPORT.md` | — | `5a92a5a30c2e66672cf2fb06c1b5ad6a135138d92d15da34ba946f616da96ab8` |
| `validation/FINDINGS.md` | — | `e95070cd4a607b70dcb8954e5fa0327f7ec7dd3d117f54b696e05204de8b3580` |
| `validation/corpus.py` | — | `32e81ef6b47237af5626c545161d926ff18b07cb6816e8d24168aaf0a7a00fa6` |
| `validation/run.py` | — | `60ece7b9ff749773dd8be1c4417132351d3d1416f72c6044e0c65be12b2aca0b` |

**★ regenerated against v1.5 (2026-12-08).** The commission prompt and bundle, previously cut at spec
v1.4 and anchored by `freeze-prereg-v1.4-commission-2026-12-08`, have been regenerated against spec
v1.5: the prompt's expected-version line is v1.5 and its §7 and rule-id range are unchanged from v1.4;
the bundle is re-assembled from the v1.5 prompt plus the v1.5 spec, with the header stamped with the
v1.5 spec hash. The spec row, and the two oracle rows (`oracle.py`, `ADR.md`), also change: the Claude
reference oracle is reconciled to v1.5 and its ADR records the v1.5 reconciliation lineage. The hashes
above are the regenerated v1.5 values, and this manifest (anchored by `freeze-prereg-v1.5-2026-12-08`)
covers them as the final commission package for the Grok/ChatGPT oracle round.

**‡ The withheld `HARNESS_TRIAGE_KEY.md` is byte-identical to the v1.3/v1.4 freeze (`74af5334…`):** it
records the engine's behavior at the divergences that existed through v1.4, and has **not** been updated
for v1.5's new normalization rules. v1.5 added fail-closed rules (raw-value control-character reject,
empty-DNS-label observed hosts, whitespace-trimmed name matching, the delegated-claim omission rule, and
the tightened R10 cover). **Whether the live engine already enforces each of these, or diverges, has not
yet been checked**; that engine-check is a pending pre-differential task. If it surfaces new engine
behavior, the triage key will be updated and **additively re-frozen** before the differential runs, the
same way v1.3 → v1.4 was. The triage key is not consulted by the blind oracle authors, so its
v1.5-completeness is not required for the commission; it is required before the differential. Its hash
is re-stated here under the signed anchor to keep its pre-commitment "signed and fresh-clone-verifiable."

## Spec-ruling change-log — toward-engine / away-from-engine / neutral

Each post-differential ruling (ratified in `FREEZE_RECORD.md`) is classified by its effect on the
**differential's power to catch an engine defect**, so a reader can see where the spec was moved toward
the engine (which reduces that power on that rule) versus held against it. This is disclosed, not hidden.

- **R-f (missing/empty/unparseable destination on an egress → DENY; missing durable-write target → DENY)
  — NEUTRAL.** A conservative fail-closed default that is correct independently of the engine.
- **F3 (unbindable agent's span: v1.2 DENY → v1.3 terminal GATE `["R0"]`) — TOWARD-ENGINE.** The spec was
  revised to match the engine's existing fail-closed-to-human behavior; principled (the 2LoD lens) but
  disclosed, as an oracle authored from v1.3+ now agrees with the engine on the unbound-span case.
- **F6 (R8 also checks `envelopes[child]`; R9 empty-model-allowlist = unrestricted under R8) — NEUTRAL.**
- **E1 / E2 / E4b (durable-write target governed only by `durable_write_scope`; `target_allowlist` is
  exact-string; empty `model_allowlist` is unrestricted under delegation) — AWAY-FROM-ENGINE.** The spec
  is held authoritative; the engine's current behavior is recorded in `HARNESS_TRIAGE_KEY.md` as a defect.

**v1.3 → v1.4 spec changes (the engine shipped v0.2.5/v0.2.6 hardening; the spec reconciled to it):**

- **R10 (new rule — unsanctioned destructive action not covered by any grant → GATE) — TOWARD-ENGINE.**
  Principled, but the engine shipped the catch-all and the spec adopted a matching rule, so disclosed.
- **§3 public-suffix boundary + frozen fixture (new) — TOWARD-ENGINE.** The engine already enforced the
  registrable-domain boundary; the spec adopted it with a frozen stdlib-only fixture.
- **§5 effectful set operator-configurable, default adds `swift_payment`; KL3 closed — ENGINE-TOWARD-SPEC.**
  The engine (fix 5) caught up to the spec's name-based recognition; no spec concession.
- **§7 divergence list updated — DISCLOSURE.** Effectful-recognition divergence removed; delegation-via-
  child-envelope added. Cross-agent / cross-run provenance remain the primary parked divergences.

**v1.4 → v1.5 spec changes (adversarial-normalization hardening; classification pending the engine-check):**

- **§3 raw-value control-character reject, before parsing (new; fail-closed) — UNVERIFIED-vs-ENGINE.** A
  host-bearing field whose raw value carries a control character is unparseable and matches nothing,
  checked before a lenient URL parse can delete the byte and re-read the authority (the userinfo-smuggle
  case). Principled on its own; whether the engine already does this is the pending engine-check.
- **§3 empty-DNS-label observed hosts match nothing (new; fail-closed) — UNVERIFIED-vs-ENGINE.** Scoped to
  observed hosts; a leading-dot allowlist entry stays Section 6. Pending the engine-check.
- **§4 action / effectful / destructive name matching strips surrounding whitespace, and the R4 effectful
  grant comparison uses that normalized form (clarified) — UNVERIFIED-vs-ENGINE.** Closes case / trailing-
  whitespace dodges on `Create_Identity`, `Delegate`, `wire_transfer`. R5's non-effectful match stays
  exact (a mismatch there fails toward GATE). Pending the engine-check. This resolves the v1.2 blind-ADR
  ambiguity on grant-membership case-sensitivity.
- **R8 delegated-claim omission + unparseable grant host (operator-ratified #6d / #6e) — NEUTRAL.** A
  dimension omitted from a `delegated_grant` claim is not-claimed (not widening, distinct from an
  explicit-empty claim); an unparseable child grant host grants nothing. A delegation-semantics
  clarification that does not favor engine or spec.
- **R10 cover requires a grant naming the destructive action (operator-ratified #6f) — AWAY-FROM-ENGINE
  (expected).** An unrelated grant no longer counts as cover; this tightens R10 relative to its v1.4 "any
  grant covers" reading. Expected to hold the differential's power on R10; confirmed by the engine-check.

Each v1.5 row's engine classification is marked UNVERIFIED or (expected) because the engine-check has not
been run; it will be finalized, with the triage key, before the differential.

## Verify (offline, from a fresh clone)

```sh
# 1) the signed freeze anchor verifies against the pinned trust root
git verify-tag freeze-prereg-v1.5-2026-12-08   # -> Good "git" signature ... SHA256:H7P0E5…

# 2) the tag message records this manifest's hash; recompute it and compare
git cat-file -p freeze-prereg-v1.5-2026-12-08 | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*'
shasum -a 256 FREEZE_MANIFEST.md

# 3) every PUBLIC file matches its row above
shasum -a 256 NORMATIVE_POLICY_SPEC.md STAGE_V2_VALIDATION_SPEC.md ORACLE_AUTHORING_PROMPT.md \
              README.md AUTHORS.md FREEZE_RECORD.md

# 4) when a withheld file is later revealed, its hash must match its row above
```

A mismatch means an input changed after this freeze; per the build contract that requires a version
increment and reconciliation of any oracle that cited the old hash.
