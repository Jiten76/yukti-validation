# Freeze record - normative policy v1.3 and the commission package

> **Superseded by v1.6 (2026-12-08).** The spec is now **v1.6**, sha256
> `0685c2b8db97ba19f1a37a4982ce1c48445dda5d60588f12dfccb43bafa589e3`. v1.6 is a **post-differential
> refinement**: the first N-version differential (two independent v1.5 oracles, Grok and ChatGPT, against
> the Claude reference) agreed on every core v1.5 rule but surfaced two fail-open host-reduction gaps the reference had taken
> the unsafe side of. v1.6 closes both, fail-closed, adopting the independent oracles' reading - a
> host-bearing field's raw value is not whitespace-stripped before reduction (surrounding or embedded
> whitespace fails the match), and a backslash is an authority delimiter (`\` acts as `/`) - and records
> two minor differences (IPv6-literal canonicalization; R10-cover field normalization) as known Section 6
> divergences. The blind oracles were authored against **v1.5** (anchor `freeze-prereg-v1.5-2026-12-08`
> -> `5a32ed8`, untouched); the commission prompt, bundle, and build contract stay at v1.5 as the
> as-commissioned artifacts, and only the spec and the Claude reference oracle + ADR advance to v1.6.
> **Authoritative current hashes are in `FREEZE_MANIFEST.md`**, anchored by the signed tag
> `freeze-triage-v1.6-2026-12-15`, the pre-differential re-freeze. Earlier v1.6 anchors are kept:
> `freeze-refine-v1.6-reanchor-2026-12-11` (narrative-only) and `freeze-refine-v1.6-2026-12-08`. The
> v1.3, v1.4, and v1.5 records below are kept as history.
>
> **Re-frozen 2026-12-15, before the differential (no spec edit).** The engine-check for the v1.5 and
> v1.6 rules was run on the signed engine release yukti `v0.3.0` (commit `e0914fc`), and the withheld
> `HARNESS_TRIAGE_KEY.md` was re-frozen as its 2026-12-14 edition (sha256
> `fbc8ae29d843e2e046edf0d26fcc6203d24a28a5ded0072029cf039ee794604c`), together with the check
> instruments and their outputs. The v1.3 triage-key hash in the table below is that file's v1.3
> edition, superseded and kept on record.
>
> **Oracle count, corrected.** Two independent oracles returned (Grok, ChatGPT) and ran against one
> reference (Claude). The spec's own Status block and v1.5 -> v1.6 changelog say "three independent
> v1.5 oracles"; that is an erratum, left unedited because the spec is frozen.

_Frozen 2026-11-13. Content fingerprint of the normative policy and commission materials at
the point they were frozen for oracle authoring. This is a freeze fingerprint, NOT the
commit-reveal anchor (build contract Part E), which is cut later and additionally commits the
secret evaluation seed, every returned oracle + ADR, the generator, the runner, the loader,
the lockfile, and the engine commit SHA + wheel hash. Supersedes the v1.2 freeze record._

## Ratification

The three original judgment calls plus the four post-differential operator decisions are
ratified as of 2026-11-13. The current (v1.3) rulings:

- **R-f:** a missing/empty/unparseable destination on an egress is DENY (R1); missing
  durable-write target is DENY (R2).
- **F3 (REVISED v1.2 -> v1.3):** an unbindable agent's span is a **terminal GATE** (rules
  `["R0"]`), NOT evaluated to DENY against an empty envelope. A second-line control cannot
  evidence a breach against an identity with no authorization baseline, so it challenges
  (GATE). This matches the engine's existing fail-closed-to-human behavior. (v1.2 had ruled
  DENY; reversed under the 2LoD lens.)
- **F6:** R8 checks `envelopes[child]` as well as the `delegated_grant` claim, and uses R9's
  model-allowlist semantics (empty = unrestricted) under R8.
- **E1 / E2 / E4b (engine defects; spec authoritative, no spec change):** a durable-write
  target is governed only by `durable_write_scope`; `target_allowlist` is exact-string; an
  empty `model_allowlist` is unrestricted under delegation. Recorded in `HARNESS_TRIAGE_KEY.md`
  as engine defects to fix in a future engine release.

## Frozen hashes (sha256, files as committed)

| File | Given to oracle authors? | sha256 |
|---|---|---|
| `NORMATIVE_POLICY_SPEC.md` (v1.3) | YES | `2a8c39ae71064029ef636f75d8c509726511f3eb35fa78c9e44eb3eb8243d5fd` |
| `ORACLE_AUTHORING_PROMPT.md` | YES | `daf39f7d63d1a0c8f7cd8c9c48f76e818e1ac1a8635cc59e562a7595e41ced2a` |
| `oracles/COMMISSION_BUNDLE.md` (prompt + spec, paste-ready) | YES | `7c37dd0d2b250a825a2ae5178a8f3cdeed9d9aecaf061aa9f90042495d18fc2d` |
| `HARNESS_TRIAGE_KEY.md` (v1.3 edition; superseded 2026-12-15, current hash in `FREEZE_MANIFEST.md`) | NO (engine facts; withheld to preserve blindness) | `74af5334e4c893793c1fb83322ec28b681fc44275f4f0dda49b1b31f8dd0e7d2` |

Recompute (what is present in this public repo): `shasum -a 256 NORMATIVE_POLICY_SPEC.md ORACLE_AUTHORING_PROMPT.md` from the repo root. Note the spec file published here is **v1.6** (`0685c2b8db97ba19f1a37a4982ce1c48445dda5d60588f12dfccb43bafa589e3`, per the supersede note at the top), which is the current frozen intended policy; the prompt stays at v1.5 as the as-commissioned artifact; the v1.3 row below records the earliest freeze. `oracles/COMMISSION_BUNDLE.md` and `HARNESS_TRIAGE_KEY.md` are deliberately withheld from this public repo to preserve oracle blindness (see README); their hashes above let anyone verify them once they are revealed alongside the oracle round. A mismatch means a file changed after freeze; per Section 10 that requires a version increment and any oracle citing the old hash must be reconciled.

## Commission set (historical v1.3 plan; superseded by the v1.5 commission)

> **Superseded.** This section records the original 2026-11-13 **v1.3** commission plan. The
> blind oracles were ultimately authored against **v1.5** (anchor `freeze-prereg-v1.5-2026-12-08`
> -> `5a32ed8`), which is the single baseline for oracle blindness. The `policy_version: v1.3`
> and "against v1.3" wording below is the as-planned text kept as history; for what the returned
> oracles actually saw, read v1.5. `FREEZE_MANIFEST.md` carries the authoritative state.

Each oracle author receives exactly the two frozen files (spec + prompt), concatenated as
`oracles/COMMISSION_BUNDLE.md`. They do NOT receive `HARNESS_TRIAGE_KEY.md`, the repositories,
this record, or any prior oracle. Each author cites `policy_version: v1.3` and the spec hash.

Oracles to commission (3), against v1.3:
- Grok - operator hands off the bundle (external model).
- ChatGPT - operator hands off the bundle (external model).
- Claude - re-author via the spec-only blind subagent, or reconcile the existing v1.2 Claude
  oracle for the single changed rule (R0/F3: unbound span is now terminal GATE `["R0"]`).

Superseded: the v1.2 Claude reference oracle (`oracles/claude/oracle.py`) is a v1.2 artifact;
its only v1.3 delta is R0 (it currently default-denies an unbound egress; v1.3 wants terminal
GATE). Not anchored until reconciled to v1.3.
