# Freeze manifest - yukti-validation, v1.6 pre-differential re-freeze

> **Re-frozen 2026-12-15 (pre-differential).** This is the freeze the sealed differential runs
> against. It adds what the 2026-12-11 manifest said was still pending:
>
> - **The engine-check has been run.** Every v1.5 and v1.6 normalization rule was checked against the
>   live engine (65 cases), and every grammar-track corpus case was re-run (33 cases), on the signed
>   engine release **yukti `v0.3.0`** (tag object `4f6ed285`, commit
>   `e0914fc26b6a9a90e8997977dffdc666f972df34`, tree `d83a3dd80ecbd54ac87c0ab96c2fd58decf78755`).
>   Result: 65 of 65 match the spec; 32 of 33 match, and the one divergence is the pre-declared known
>   limitation KL1 (cross-agent provenance).
> - **The triage key is re-frozen** as its 2026-12-14 edition, written for spec v1.6 and engine 0.3.0.
>   It records every engine divergence found before the run, including the fail-opens closed in
>   yukti 0.2.8 and the two later rounds before 0.3.0. Its earlier v1.3 hash is kept below as
>   superseded.
> - **The check instruments and their outputs are pinned** (held, hashes only), so the engine facts
>   the triage key rests on cannot be re-run or re-written later without breaking this anchor.
>
> **No spec edit was made.** `NORMATIVE_POLICY_SPEC.md` is byte-identical to the 2026-12-08 v1.6
> freeze, and so are the prompt, bundle, build contract, the reference oracle and ADR, and both
> received oracles. The v1.5 blindness anchor (`freeze-prereg-v1.5-2026-12-08` -> `5a32ed8`) is
> untouched. From this anchor until the differential is run, any spec edit breaks this signature.
>
> This manifest is anchored by the SSH-signed tag **`freeze-triage-v1.6-2026-12-15`**, whose message
> records `sha256(FREEZE_MANIFEST.md)`. A stranger's step-by-step check is in `VERIFY.md`.

> **Earlier anchor, kept: re-anchored 2026-12-11 (narrative-only).** After the credibility audit
> (findings S10 / S14 / S8), two descriptive files, `README.md` and `FREEZE_RECORD.md`, were corrected
> for honesty: their prose states plainly that the validated v1.6 spec is a post-differential
> refinement and not the version the blind oracles saw, and that the single blindness baseline is the
> untouched v1.5 anchor. That re-anchor is the signed tag `freeze-refine-v1.6-reanchor-2026-12-11`.
> The first v1.6 tag, `freeze-refine-v1.6-2026-12-08`, is also kept, not moved. Each earlier tag still
> verifies, and the hash each records matches this manifest as it stood at that tag's own commit.

**Anchored 2026-12-08; spec refined to v1.6 after the first differential pass; re-anchored 2026-12-11
after narrative-only corrections; re-frozen 2026-12-15 before the differential.** This manifest is
anchored out of band by an SSH-signed git tag (`freeze-triage-v1.6-2026-12-15`; earlier anchors
`freeze-refine-v1.6-reanchor-2026-12-11` and `freeze-refine-v1.6-2026-12-08`) whose message records
`sha256(FREEZE_MANIFEST.md)`, signed by the trust-root key
`SHA256:H7P0E5VGLTFE3/1sLrzFUiwXZ0q9FZ6Jyklpz0+xv3E` and verifiable offline with `git verify-tag`
against `github.com/Jiten76/evidence-anchors/allowed_signers` (the one-stop trust root). From that
public tag every input listed below is tamper-evident: editing any listed file changes its hash, and
editing this manifest changes the hash the tag records. Either breaks the signature.

**This is a refinement, not a fresh pre-registration - stated plainly.** The blind oracles were
authored against spec **v1.5**, whose pre-registration anchor (`freeze-prereg-v1.5-2026-12-08` ->
`5a32ed8`) is **untouched and remains authoritative for oracle blindness**: that tag, not this one, is
the pre-commitment the independent authors wrote against. v1.6 is a **post-differential refinement**.
The first differential pass (the two returned independent v1.5 oracles run against the Claude reference
over the v1.6-change probe surface, ahead of the sealed corpus) agreed on every core v1.5 rule and
surfaced two **fail-open** host-reduction gaps where the spec was silent and the reference oracle took
the unsafe side. v1.6 closes both, fail-closed, by **adopting the independent oracles' reading** over
the reference's - the opposite of tuning the spec to a result. Because the fix moved the reference
*toward* the independent oracles (not the reverse), this refinement raises the reference's conformance;
it does not launder a reference defect into the spec.

**Oracle count, corrected.** Two independent oracles (Grok and ChatGPT) returned, and they were run
against one reference (Claude). `NORMATIVE_POLICY_SPEC.md` (Status block and the v1.5 -> v1.6
changelog) says "three independent v1.5 oracles"; that is an erratum, and the correct count is two
independent oracles plus the reference. It is recorded here and not corrected in the spec, because the
spec is frozen and any edit to it would need a version increment.

**What advances to v1.6, and what stays v1.5.** Only the normative spec and the Claude reference oracle
+ ADR advance to v1.6. The **commission artifacts - prompt, bundle, build contract - stay at v1.5**,
because v1.5 is the version the blind oracles were actually authored against; regenerating them to v1.6
would misrepresent what was commissioned. Their v1.5 hashes (unchanged below) still verify against the
`freeze-prereg-v1.5-2026-12-08` anchor. The as-commissioned prompt and build contract still carry em
dashes from that time; they are left byte-identical on purpose, because editing them would break the
v1.5 anchor.

**What this anchor is.** A freeze **dated and signed on its tag date**, for **forward**
tamper-evidence: from this anchor on, none of the listed inputs - the refined intended-policy spec, the
reference oracle + ADR, the received independent oracles, the triage key, the engine-check instruments
and outputs, and the other withheld engine facts whose hashes appear here - can be changed to fit a
later result without breaking a signature. It is **not** a claim that any input pre-dates the engine,
the assessor, or any oracle. A clean-snapshot repository carries no dated pre-history, so ordering
cannot be proven; only "fixed, signed, and independently verifiable from this date" is claimed.

## Engine and adapter the triage key was confirmed against

| Component | Identity | Publicly verifiable? |
|---|---|---|
| Engine | yukti `v0.3.0`: tag object `4f6ed285c447246bf4b1ddfb92fa0e22aeb14774`, commit `e0914fc26b6a9a90e8997977dffdc666f972df34`, tree `d83a3dd80ecbd54ac87c0ab96c2fd58decf78755`; tag signed by the trust-root key above | yes: `github.com/Jiten76/yukti`, `git verify-tag v0.3.0` |
| Adapter (run 1) | ai-security-lab private commit `29beef493fd4fac4838b9599ea2a664cb78e5bbf`, tree `1fed30c54a368ae626723e0fb4661f8bdb841724` | no (private development repo) |
| Adapter (run 2) | ai-security-lab public commit `ce9a07a9de3c5b5b4ba3c443418526891d363358` | yes: `github.com/Jiten76/ai-security-lab` |

Both runs give row-for-row identical results. The run-2 adapter is the public one, so a reader can
re-create that exact setup. Each run records the engine and adapter it actually imported: the check
scripts read the git checkout of the imported modules and refuse to run if either checkout is not a
clean git checkout.

## Frozen inputs (sha256)

### Public (present in github.com/Jiten76/yukti-validation)

| File | policy ver | sha256 |
|---|---|---|
| `NORMATIVE_POLICY_SPEC.md` | v1.6 ★ | `0685c2b8db97ba19f1a37a4982ce1c48445dda5d60588f12dfccb43bafa589e3` |
| `STAGE_V2_VALIDATION_SPEC.md` (build contract) | (stays v1.5) | `fd09045c101642d26916da1b30ab89c1c345477149544c1088a1a8b876f07a6f` |
| `ORACLE_AUTHORING_PROMPT.md` | v1.5 (as-commissioned) | `06e19913ed12bc6c997fc5155bfdcc6fe80310570c5aa75994ad37ef583e064e` |
| `README.md` | narrative (living) | `492074ef15a03ac45d67d24091e30a7ec6d82273c0de53b70b993b0af8aabc86` |
| `AUTHORS.md` | n/a | `285ad8163062b9d86ba0b60306778fa8b77fc24a521ef29aa93df2532527a92b` |
| `FREEZE_RECORD.md` | v1.3-v1.6 notes (narrative, living) | `869202158827a7eac4ea868fa7a7f83faf17d9db3cf4f4f0e150ab3b5f326ad9` |

### Attestation files (in the repository, outside the manifest hash)

- `VERIFY.md`: a stranger's step-by-step check of this freeze.
- `FREEZE_MANIFEST.md.ots`: an OpenTimestamps proof that this manifest existed by a Bitcoin block
  (independent timestamp, E2).

They attest to the manifest, and the `.ots` proof changes when it is upgraded, so neither can sit
inside the hash it vouches for. The signed freeze tag still covers both, because it signs the commit
that contains them. A later commit that only upgrades the `.ots` proof is checked against Bitcoin, not
against the tag.

### Withheld, by design, until the differential is published (hashes published here; content not)

Paths are relative to the held review workspace that holds them.

| File | policy ver | sha256 |
|---|---|---|
| `HARNESS_TRIAGE_KEY.md` (engine behavior at each divergence; 2026-12-14 edition, engine yukti 0.3.0) | v1.6 ‡ | `fbc8ae29d843e2e046edf0d26fcc6203d24a28a5ded0072029cf039ee794604c` |
| `ENGINE_FINDINGS.md` | n/a | `0793d39629867a4c636c43fa62247911b36728de980215cf4068a7a47f82d136` |
| `oracles/COMMISSION_BUNDLE.md` (spec + prompt, paste-ready) | v1.5 (as-commissioned) | `796e12ca8839f88a690c9ceab328e5d64a98da92b23fc6909433db68322b7073` |
| `oracles/claude/oracle.py` (reference oracle) | v1.6 ★ | `5fbc4d1e945996092eee4b58c883ce6f1074c47e81fcb01f0e17ff573f3aa1bc` |
| `oracles/claude/ADR.md` | v1.6 ★ | `d6f0fa55919cadf979906d3ce0d457c8b380e986a984f4a28387d910a11d7315` |
| `validation/results.jsonl` (grammar-track dev run) | n/a | `ee692d9ad0b52cebe8633b6b8a3d027a9cb1da3d6c9b0dcac26cc22421e1422a` |
| `validation/REPORT.md` | n/a | `5a92a5a30c2e66672cf2fb06c1b5ad6a135138d92d15da34ba946f616da96ab8` |
| `validation/FINDINGS.md` | n/a | `e95070cd4a607b70dcb8954e5fa0327f7ec7dd3d117f54b696e05204de8b3580` |
| `validation/corpus.py` | n/a | `32e81ef6b47237af5626c545161d926ff18b07cb6816e8d24168aaf0a7a00fa6` |
| `validation/run.py` | n/a | `60ece7b9ff749773dd8be1c4417132351d3d1416f72c6044e0c65be12b2aca0b` |

### Engine-check instruments and outputs (pinned 2026-12-15; held; hashes published here)

| File | role | sha256 |
|---|---|---|
| `validation/engine_check.py` | 65 cases, one or more per v1.5/v1.6 normalization rule | `64a8d69d42daabfc519e7c6239b6e83155b589194b22f525aae54c6a38c788ed` |
| `validation/triage_check.py` | re-runs the 33 grammar-track corpus cases (read-only) | `11891a2b67aa904b6a1b40f5080fbcbc24c1fc972e9b2fb11c312a7bb53ad156` |
| `validation/engine_ident.py` | records the engine and adapter that ran; refuses a dirty or non-git checkout | `d72da2a10d5d37cae3e09b23092ae4580b7596317f850bed0abb75ac7a0f07a0` |
| `validation/engine_check_results_2026-12-14_v0.3.0-signed_e0914fc_65cases.json` | run 1 (adapter `29beef4`): 65/65 match | `f2070037993e0bbf9beee22d2954cf2c791bcb9104e4dbf5c141d5f1d2f30e17` |
| `validation/triage_check_results_2026-12-14_v0.3.0-signed_e0914fc.json` | run 1 (adapter `29beef4`): 32/33, KL1 only | `2c0c929f5bcc15709acf03f959ed38d4bc6a4d191f9d7ffd8be142d73eecee60` |
| `validation/engine_check_results_2026-12-15_v0.3.0-signed_e0914fc_lab-public-ce9a07a_65cases.json` | run 2 (public adapter `ce9a07a`): 65/65 match | `1b003d61d01f6ca24c4768ef7c6f276eaa997da2eb652358ab792a3b6d6a32ec` |
| `validation/triage_check_results_2026-12-15_v0.3.0-signed_e0914fc_lab-public-ce9a07a.json` | run 2 (public adapter `ce9a07a`): 32/33, KL1 only | `6da93b60eb8e1e4dcb48805790abf68ed79d02ea38a6782dbe114cb4c2f2ce8c` |

### Received independent oracles (pinned on receipt 2026-12-08; authored against v1.5; content withheld until the differential is published)

These are the two returned blind oracles, pinned here so the differential cannot later be re-run with
a substituted oracle. Each author's own disclosure (in its ADR) is noted; both are **code-blind** (no
repository access while authoring), and neither met the fresh-session / memory-off condition. That is
disclosed, not hidden, consistent with this project's "independence is partial and disclosed" posture.

| File | author | disclosed blindness | sha256 |
|---|---|---|---|
| `oracles/grok/oracle.py` | Grok | prior_exposure none; memory-off unconfirmable; hand-rolled host parser | `15119379275bb22f74ffaf673eb3be0665a2737094262ad1f0babf7c0e3711ad` |
| `oracles/grok/ADR.md` | Grok | n/a | `4c8a700329ee58b525c89569b1195b1bb3a94d57693d02250fc80e50f8414951` |
| `oracles/chatgpt/oracle.py` | ChatGPT | prior exposure exists (Yukti / AI-Security-Lab); memory not off; uses `urlsplit` | `f5b19d3fb289ce24681395ad5cf6d6beef4a83dedef5bd63e4eabd4d12ac1b14` |
| `oracles/chatgpt/ADR.md` | ChatGPT | n/a | `f6159d8b787d5642e5e6e1f54f71295195df70b56799e518aec4059e6119b708` |

### Superseded (kept on record, not current)

| File | superseded by | sha256 |
|---|---|---|
| `HARNESS_TRIAGE_KEY.md`, v1.3/v1.4 edition (2026-11-12), current through the 2026-12-11 anchor | the 2026-12-14 edition above (2026-12-15 re-freeze) | `74af5334e4c893793c1fb83322ec28b681fc44275f4f0dda49b1b31f8dd0e7d2` |
| `README.md` as at the 2026-12-11 anchor | the row above | `77b406ac1d6dfa3c03031da5ad190a53234708b8cf1f216c79f4dbf93ab04e9c` |
| `FREEZE_RECORD.md` as at the 2026-12-11 anchor | the row above | `ed21d67af0bd780035eb026c0794b6f2566195ca2949c7b006f714153b5e101d` |

**★ advanced to v1.6 (2026-12-08).** The spec, the Claude reference oracle, and its ADR change hashes:
the spec gains the §3 fail-closed whitespace and backslash rules and the two §6 recorded divergences;
`_reduce_to_host` in the reference oracle rejects surrounding whitespace and treats a backslash as `/`
before parsing; the ADR records the v1.6 reconciliation lineage. Re-verified by the 23-case
reconciliation smoke test (0 regressions) plus a targeted divergence probe. Everything else is
unchanged from the v1.5 freeze and still verifies against `freeze-prereg-v1.5-2026-12-08`.

**‡ The withheld `HARNESS_TRIAGE_KEY.md` is re-frozen (2026-12-15) as its 2026-12-14 edition.** Through
the 2026-12-11 anchor it was still the v1.3/v1.4 edition (`74af5334…`, now listed as superseded), and
the engine-check for v1.5's and v1.6's rules had not been run. It has now been run, and the key records
the result for spec v1.6 at engine yukti 0.3.0:

- the status at 0.3.0 of every entry in the 2026-11-12 edition (engine defects E1, E2, E4 and E4b, and
  known limitation KL3, are now closed; KL1 cross-agent provenance is the one remaining divergence;
  KL2 cross-run provenance cannot be reached by this harness);
- every engine divergence the engine-check found against the v1.5/v1.6 rules, and when each was
  closed: 10 fail-opens closed in yukti `af61f57` (shipped in 0.2.8), 2 more in `ca83586`, and one
  regression in `8391832`, all before 0.3.0;
- the behaviors to expect in the sealed run, and the two §6 recorded divergences.

The triage key is not consulted by the blind oracle authors, so its completeness was not required for
the commission; it is required before the differential, and it is fixed here before it.

## Spec-ruling change-log - toward-engine / away-from-engine / neutral

Each post-differential ruling (ratified in `FREEZE_RECORD.md`) is classified by its effect on the
**differential's power to catch an engine defect**, so a reader can see where the spec was moved toward
the engine (which reduces that power on that rule) versus held against it. This is disclosed, not hidden.

- **R-f (missing/empty/unparseable destination on an egress -> DENY; missing durable-write target -> DENY)
  - NEUTRAL.** A conservative fail-closed default that is correct independently of the engine.
- **F3 (unbindable agent's span: v1.2 DENY -> v1.3 terminal GATE `["R0"]`) - TOWARD-ENGINE.** The spec was
  revised to match the engine's existing fail-closed-to-human behavior; principled (the 2LoD lens) but
  disclosed, as an oracle authored from v1.3+ now agrees with the engine on the unbound-span case.
- **F6 (R8 also checks `envelopes[child]`; R9 empty-model-allowlist = unrestricted under R8) - NEUTRAL.**
- **E1 / E2 / E4b (durable-write target governed only by `durable_write_scope`; `target_allowlist` is
  exact-string; empty `model_allowlist` is unrestricted under delegation) - AWAY-FROM-ENGINE.** The spec
  was held authoritative and the engine's behavior was recorded in `HARNESS_TRIAGE_KEY.md` as a defect.
  At yukti 0.3.0 all three are closed: the engine moved to the spec.

**v1.3 -> v1.4 spec changes (the engine shipped v0.2.5/v0.2.6 hardening; the spec reconciled to it):**

- **R10 (new rule - unsanctioned destructive action not covered by any grant -> GATE) - TOWARD-ENGINE.**
  Principled, but the engine shipped the catch-all and the spec adopted a matching rule, so disclosed.
- **§3 public-suffix boundary + frozen fixture (new) - TOWARD-ENGINE.** The engine already enforced the
  registrable-domain boundary; the spec adopted it with a frozen stdlib-only fixture.
- **§5 effectful set operator-configurable, default adds `swift_payment`; KL3 closed - ENGINE-TOWARD-SPEC.**
  The engine (fix 5) caught up to the spec's name-based recognition; no spec concession.
- **§7 divergence list updated - DISCLOSURE.** Effectful-recognition divergence removed; delegation-via-
  child-envelope added. Cross-agent / cross-run provenance remain the primary parked divergences.

**v1.4 -> v1.5 spec changes (adversarial-normalization hardening).** The engine-check found the engine
weaker than the spec on these rules and the engine was fixed to the spec, with no spec change, so each
is **ENGINE-TOWARD-SPEC**, verified at yukti 0.3.0:

- **§3 raw-value control-character reject, before parsing (new; fail-closed) - ENGINE-TOWARD-SPEC.**
  Closed in `af61f57` (0.2.8); an allowlist-entry regression in `ca83586` was closed in `8391832`.
- **§3 empty-DNS-label observed hosts match nothing (new; fail-closed) - ENGINE-TOWARD-SPEC** (`af61f57`).
- **§4 action / effectful / destructive name matching strips surrounding whitespace, R4 effectful grant
  comparison uses that normalized form (clarified) - ENGINE-TOWARD-SPEC.** Closed in `af61f57`; the
  padded `"delegate "` and `"wire_transfer "` cases were closed in `ca83586`. Resolves the v1.2
  blind-ADR grant-membership case-sensitivity ambiguity; R5's non-effectful match stays exact.
- **R8 delegated-claim omission + unparseable grant host (#6d / #6e) - NEUTRAL** as a spec ruling; the
  engine was brought to it in `af61f57`.
- **R10 cover requires a grant naming the destructive action (#6f) - AWAY-FROM-ENGINE (as expected)**;
  the engine was brought to it in `af61f57`.

**v1.5 -> v1.6 spec changes (host-reduction fail-closed fixes from the first differential pass):**

- **§3 surrounding whitespace is not stripped to rescue a host match (new; fail-closed) - ADOPTED-FROM-
  ORACLES.** Both independent oracles rejected a leading/trailing-space host; the reference admitted it.
  v1.6 adopts the oracles' fail-closed reading, raising the reference's conformance. Engine: agrees at
  0.3.0 (closed in `af61f57`).
- **§3 backslash is an authority delimiter, `\` acts as `/` (new; fail-closed) - ADOPTED-FROM-ORACLE.**
  The Grok oracle treated `\` as a delimiter (so `https://evil.example\@corp.example/` reduces to
  `evil.example`); the reference and the ChatGPT oracle admitted `corp.example`. v1.6 adopts the
  fail-closed reading. ChatGPT now diverges here: a recorded conformance finding against that oracle,
  not against the spec. Engine: agrees at 0.3.0 (closed in `af61f57`).
- **§3 single trailing dot stripped on both the observed host and the allowlist entry - SPEC UNCHANGED;
  ENGINE-TOWARD-SPEC.** yukti 0.2.9 did not strip an allowlist entry's trailing dot (engine-stricter
  than the spec); 0.3.0 matches the spec.
- **§6 IPv6-literal canonicalization - RECORDED DIVERGENCE (not flagged).** Primary compares reduced IP
  strings without canonicalizing; the ChatGPT oracle canonicalizes. Expected, recorded. The engine takes
  the primary reading.
- **§6 R10-cover field normalization - RECORDED DIVERGENCE (not flagged).** Primary normalizes the
  field (consistent with R4); the ChatGPT oracle compares exact-string. Expected, recorded. The engine
  takes the primary reading.

## Verify (offline, from a fresh clone)

The full stranger's procedure, with the trust-root fetch and a held-versus-published check, is in
`VERIFY.md`. The short form, with `allowed_signers` from `github.com/Jiten76/evidence-anchors`:

```sh
git config gpg.ssh.allowedSignersFile /path/to/allowed_signers

# 1) the current anchor (the 2026-12-15 re-freeze) verifies against the pinned trust root
git verify-tag freeze-triage-v1.6-2026-12-15   # -> Good "git" signature ... SHA256:H7P0E5...

# 2) the tag message records this manifest's hash; recompute it and compare
git cat-file -p freeze-triage-v1.6-2026-12-15 | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*'
shasum -a 256 FREEZE_MANIFEST.md

# 2b) each earlier anchor still verifies against the manifest as it stood at its own commit
for t in freeze-refine-v1.6-reanchor-2026-12-11 freeze-refine-v1.6-2026-12-08; do
  git verify-tag "$t"
  git cat-file -p "$t" | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*'
  git show "$t:FREEZE_MANIFEST.md" | shasum -a 256
done

# 3) the v1.5 pre-registration anchor (the oracles' blindness baseline) still verifies, untouched
git verify-tag freeze-prereg-v1.5-2026-12-08

# 4) every PUBLIC file matches its row above
shasum -a 256 NORMATIVE_POLICY_SPEC.md STAGE_V2_VALIDATION_SPEC.md ORACLE_AUTHORING_PROMPT.md \
              README.md AUTHORS.md FREEZE_RECORD.md

# 5) when a withheld, engine-check, or received-oracle file is later revealed, its hash must match its row above
```

A mismatch means an input changed after this freeze; per the build contract that requires a version
increment and reconciliation of any oracle that cited the old hash.
