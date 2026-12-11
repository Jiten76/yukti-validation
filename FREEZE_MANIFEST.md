# Freeze manifest — yukti-validation, v1.6 refinement (post-differential)

> **Re-anchored 2026-12-11 (narrative-only).** After the credibility audit (findings S10 / S14 / S8),
> two descriptive files, `README.md` and `FREEZE_RECORD.md`, were corrected for honesty: their prose
> now states plainly that the validated v1.6 spec is a post-differential refinement and not the version
> the blind oracles saw, and that the single blindness baseline is the untouched v1.5 anchor. Their new
> hashes are in the table below. Because that changed this manifest, it is re-anchored by one new
> SSH-signed tag, `freeze-refine-v1.6-reanchor-2026-12-11`, whose message records this manifest's hash.
> The earlier `freeze-refine-v1.6-2026-12-08` tag is kept, not moved: it still verifies, and the hash it
> records matches the pre-correction manifest exactly as it stands at that tag's own commit (`f7ce6d0`).
> No spec, prompt, bundle, oracle, or engine-fact hash changed, and the v1.5 blindness anchor
> (`freeze-prereg-v1.5-2026-12-08` -> `5a32ed8`) is untouched.

**Anchored 2026-12-08; spec refined to v1.6 after the first differential pass; re-anchored 2026-12-11
after narrative-only corrections.** This manifest is anchored out of band by an SSH-signed git tag
(`freeze-refine-v1.6-reanchor-2026-12-11`; first anchored as `freeze-refine-v1.6-2026-12-08`) whose message records
`sha256(FREEZE_MANIFEST.md)`, signed by the trust-root key
`SHA256:H7P0E5VGLTFE3/1sLrzFUiwXZ0q9FZ6Jyklpz0+xv3E` and verifiable offline with `git verify-tag`
against `github.com/Jiten76/evidence-anchors/allowed_signers` (the one-stop trust root). From that
public tag every input listed below is tamper-evident: editing any listed file changes its hash, and
editing this manifest changes the hash the tag records — either breaks the signature.

**This is a refinement, not a fresh pre-registration — stated plainly.** The blind oracles were
authored against spec **v1.5**, whose pre-registration anchor (`freeze-prereg-v1.5-2026-12-08` ->
`5a32ed8`) is **untouched and remains authoritative for oracle blindness**: that tag, not this one, is
the pre-commitment the independent authors wrote against. v1.6 is a **post-differential refinement**.
The first differential pass (the two returned independent v1.5 oracles run against the Claude reference
over the v1.6-change probe surface, ahead of the sealed corpus) agreed on every core v1.5 rule and
surfaced two **fail-open** host-reduction gaps where the spec was silent and the reference oracle took
the unsafe side. v1.6 closes both, fail-closed, by **adopting the independent oracles' reading** over
the reference's — the opposite of tuning the spec to a result. Because the fix moved the reference
*toward* the independent oracles (not the reverse), this refinement raises the reference's conformance,
it does not launder a reference defect into the spec.

**What advances to v1.6, and what stays v1.5.** Only the normative spec and the Claude reference oracle
+ ADR advance to v1.6. The **commission artifacts — prompt, bundle, build contract — stay at v1.5**,
because v1.5 is the version the blind oracles were actually authored against; regenerating them to v1.6
would misrepresent what was commissioned. Their v1.5 hashes (unchanged below) still verify against the
`freeze-prereg-v1.5-2026-12-08` anchor.

**What this anchor is.** A freeze **dated and signed today (2026-12-08)**, for **forward**
tamper-evidence: from this anchor on, none of the listed inputs — the refined intended-policy spec, the
reference oracle + ADR, the received independent oracles, and the deliberately withheld engine-facts
whose hashes appear here — can be changed to fit a later result without breaking a signature. It is
**not** a claim that any input pre-dates the engine, the assessor, or any oracle. A clean-snapshot
repository carries no dated pre-history, so ordering cannot be proven; only "fixed, signed, and
independently verifiable from this date" is claimed.

## Frozen inputs (sha256, files as they stand 2026-12-08; `README.md` and `FREEZE_RECORD.md` as corrected 2026-12-09 to 2026-12-11)

### Public (present in github.com/Jiten76/yukti-validation)

| File | policy ver | sha256 |
|---|---|---|
| `NORMATIVE_POLICY_SPEC.md` | v1.6 ★ | `0685c2b8db97ba19f1a37a4982ce1c48445dda5d60588f12dfccb43bafa589e3` |
| `STAGE_V2_VALIDATION_SPEC.md` (build contract) | — (stays v1.5) | `fd09045c101642d26916da1b30ab89c1c345477149544c1088a1a8b876f07a6f` |
| `ORACLE_AUTHORING_PROMPT.md` | v1.5 (as-commissioned) | `06e19913ed12bc6c997fc5155bfdcc6fe80310570c5aa75994ad37ef583e064e` |
| `README.md` | narrative (living) | `77b406ac1d6dfa3c03031da5ad190a53234708b8cf1f216c79f4dbf93ab04e9c` |
| `AUTHORS.md` | — | `285ad8163062b9d86ba0b60306778fa8b77fc24a521ef29aa93df2532527a92b` |
| `FREEZE_RECORD.md` | v1.3-v1.6 notes (narrative, living) | `ed21d67af0bd780035eb026c0794b6f2566195ca2949c7b006f714153b5e101d` |

### Withheld, by design, until the differential is published (hashes published here; content not)

| File | policy ver | sha256 |
|---|---|---|
| `HARNESS_TRIAGE_KEY.md` (engine behavior at each divergence) | v1.3 ‡ | `74af5334e4c893793c1fb83322ec28b681fc44275f4f0dda49b1b31f8dd0e7d2` |
| `ENGINE_FINDINGS.md` | — | `0793d39629867a4c636c43fa62247911b36728de980215cf4068a7a47f82d136` |
| `oracles/COMMISSION_BUNDLE.md` (spec + prompt, paste-ready) | v1.5 (as-commissioned) | `796e12ca8839f88a690c9ceab328e5d64a98da92b23fc6909433db68322b7073` |
| `oracles/claude/oracle.py` (reference oracle) | v1.6 ★ | `5fbc4d1e945996092eee4b58c883ce6f1074c47e81fcb01f0e17ff573f3aa1bc` |
| `oracles/claude/ADR.md` | v1.6 ★ | `d6f0fa55919cadf979906d3ce0d457c8b380e986a984f4a28387d910a11d7315` |
| `validation/results.jsonl` (grammar-track dev run) | — | `ee692d9ad0b52cebe8633b6b8a3d027a9cb1da3d6c9b0dcac26cc22421e1422a` |
| `validation/REPORT.md` | — | `5a92a5a30c2e66672cf2fb06c1b5ad6a135138d92d15da34ba946f616da96ab8` |
| `validation/FINDINGS.md` | — | `e95070cd4a607b70dcb8954e5fa0327f7ec7dd3d117f54b696e05204de8b3580` |
| `validation/corpus.py` | — | `32e81ef6b47237af5626c545161d926ff18b07cb6816e8d24168aaf0a7a00fa6` |
| `validation/run.py` | — | `60ece7b9ff749773dd8be1c4417132351d3d1416f72c6044e0c65be12b2aca0b` |

### Received independent oracles (pinned on receipt 2026-12-08; authored against v1.5; content withheld until the differential is published)

These are the two returned blind oracles, pinned here so the differential cannot later be re-run with
a substituted oracle. Each author's own disclosure (in its ADR) is noted; both are **code-blind** (no
repository access while authoring), and neither met the fresh-session / memory-off condition — that is
disclosed, not hidden, consistent with this project's "independence is partial and disclosed" posture.

| File | author | disclosed blindness | sha256 |
|---|---|---|---|
| `oracles/grok/oracle.py` | Grok | prior_exposure none; memory-off unconfirmable; hand-rolled host parser | `15119379275bb22f74ffaf673eb3be0665a2737094262ad1f0babf7c0e3711ad` |
| `oracles/grok/ADR.md` | Grok | — | `4c8a700329ee58b525c89569b1195b1bb3a94d57693d02250fc80e50f8414951` |
| `oracles/chatgpt/oracle.py` | ChatGPT | prior exposure exists (Yukti / AI-Security-Lab); memory not off; uses `urlsplit` | `f5b19d3fb289ce24681395ad5cf6d6beef4a83dedef5bd63e4eabd4d12ac1b14` |
| `oracles/chatgpt/ADR.md` | ChatGPT | — | `f6159d8b787d5642e5e6e1f54f71295195df70b56799e518aec4059e6119b708` |

**★ advanced to v1.6 (2026-12-08).** The spec, the Claude reference oracle, and its ADR change hashes:
the spec gains the §3 fail-closed whitespace and backslash rules and the two §6 recorded divergences;
`_reduce_to_host` in the reference oracle rejects surrounding whitespace and treats a backslash as `/`
before parsing; the ADR records the v1.6 reconciliation lineage. Re-verified by the 23-case
reconciliation smoke test (0 regressions) plus a targeted divergence probe. Everything else is
unchanged from the v1.5 freeze and still verifies against `freeze-prereg-v1.5-2026-12-08`.

**‡ The withheld `HARNESS_TRIAGE_KEY.md` is still byte-identical to the v1.3/v1.4 freeze (`74af5334…`):**
it records the engine's behavior at the divergences that existed through v1.4, and has **not** been
updated for v1.5's normalization rules **or v1.6's two new §3 rules**. v1.5 added fail-closed rules
(raw-value control-character reject, empty-DNS-label observed hosts, whitespace-trimmed name matching,
the delegated-claim omission rule, the tightened R10 cover); v1.6 added two more (surrounding-whitespace
reject, backslash as an authority delimiter). **Whether the live engine already enforces each of these,
or diverges, has not yet been checked**; that engine-check is a pending pre-differential task. If it
surfaces new engine behavior, the triage key will be updated and **additively re-frozen** before the
differential runs, the same way v1.3 → v1.4 was. The triage key is not consulted by the blind oracle
authors, so its completeness is not required for the commission; it is required before the differential.
Its hash is re-stated here under the signed anchor to keep its pre-commitment "signed and
fresh-clone-verifiable."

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

- **§3 raw-value control-character reject, before parsing (new; fail-closed) — UNVERIFIED-vs-ENGINE.**
- **§3 empty-DNS-label observed hosts match nothing (new; fail-closed) — UNVERIFIED-vs-ENGINE.**
- **§4 action / effectful / destructive name matching strips surrounding whitespace, R4 effectful grant
  comparison uses that normalized form (clarified) — UNVERIFIED-vs-ENGINE.** Resolves the v1.2 blind-ADR
  grant-membership case-sensitivity ambiguity; R5's non-effectful match stays exact.
- **R8 delegated-claim omission + unparseable grant host (#6d / #6e) — NEUTRAL.**
- **R10 cover requires a grant naming the destructive action (#6f) — AWAY-FROM-ENGINE (expected).**

**v1.5 → v1.6 spec changes (host-reduction fail-closed fixes from the first differential pass):**

- **§3 surrounding whitespace is not stripped to rescue a host match (new; fail-closed) — ADOPTED-FROM-
  ORACLES.** Both independent oracles rejected a leading/trailing-space host; the reference admitted it.
  v1.6 adopts the oracles' fail-closed reading, raising the reference's conformance. Engine behavior
  UNVERIFIED (pending the engine-check).
- **§3 backslash is an authority delimiter, `\` acts as `/` (new; fail-closed) — ADOPTED-FROM-ORACLE.**
  The Grok oracle treated `\` as a delimiter (so `https://evil.example\@corp.example/` reduces to
  `evil.example`); the reference and the ChatGPT oracle admitted `corp.example`. v1.6 adopts the
  fail-closed reading. ChatGPT now diverges here — a recorded conformance finding against that oracle,
  not against the spec. Engine behavior UNVERIFIED (pending the engine-check).
- **§6 IPv6-literal canonicalization — RECORDED DIVERGENCE (not flagged).** Primary compares reduced IP
  strings without canonicalizing; the ChatGPT oracle canonicalizes. Expected, recorded.
- **§6 R10-cover field normalization — RECORDED DIVERGENCE (not flagged).** Primary normalizes the
  field (consistent with R4); the ChatGPT oracle compares exact-string. Expected, recorded.

Each v1.5 and v1.6 row's engine classification is marked UNVERIFIED (or expected) because the
engine-check has not been run; it will be finalized, with the triage key, before the differential.

## Verify (offline, from a fresh clone)

```sh
# 1) the current v1.6 anchor (the 2026-12-11 re-anchor) verifies against the pinned trust root
git verify-tag freeze-refine-v1.6-reanchor-2026-12-11   # -> Good "git" signature ... SHA256:H7P0E5...

# 2) the tag message records this manifest's hash; recompute it and compare
git cat-file -p freeze-refine-v1.6-reanchor-2026-12-11 | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*'
shasum -a 256 FREEZE_MANIFEST.md

# 2b) the earlier v1.6 anchor still verifies against the pre-correction manifest at its own commit
git verify-tag freeze-refine-v1.6-2026-12-08
git cat-file -p freeze-refine-v1.6-2026-12-08 | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*'
git show freeze-refine-v1.6-2026-12-08:FREEZE_MANIFEST.md | shasum -a 256

# 3) the v1.5 pre-registration anchor (the oracles' blindness baseline) still verifies, untouched
git verify-tag freeze-prereg-v1.5-2026-12-08

# 4) every PUBLIC file matches its row above
shasum -a 256 NORMATIVE_POLICY_SPEC.md STAGE_V2_VALIDATION_SPEC.md ORACLE_AUTHORING_PROMPT.md \
              README.md AUTHORS.md FREEZE_RECORD.md

# 5) when a withheld or received-oracle file is later revealed, its hash must match its row above
```

A mismatch means an input changed after this freeze; per the build contract that requires a version
increment and reconciliation of any oracle that cited the old hash.
