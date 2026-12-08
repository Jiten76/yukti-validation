# Freeze manifest — yukti-validation pre-registration inputs (v1.4)

**Anchored 2026-12-08.** This manifest is anchored out of band by an SSH-signed git tag
(`freeze-prereg-v1.4-2026-12-08`) whose message records `sha256(FREEZE_MANIFEST.md)`, signed
by the trust-root key `SHA256:H7P0E5VGLTFE3/1sLrzFUiwXZ0q9FZ6Jyklpz0+xv3E` and verifiable
offline with `git verify-tag` against `github.com/Jiten76/evidence-anchors/allowed_signers`
(the one-stop trust root). From that public tag every input listed below is tamper-evident:
editing any listed file changes its hash, and editing this manifest changes the hash the tag
records — either breaks the signature.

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
| `NORMATIVE_POLICY_SPEC.md` | v1.4 | `ceaeff7f46d9a2203a4f0f1594d1f9dd4f1ac5c75167bbb586023d1140c05217` |
| `STAGE_V2_VALIDATION_SPEC.md` (build contract) | — | `fd09045c101642d26916da1b30ab89c1c345477149544c1088a1a8b876f07a6f` |
| `ORACLE_AUTHORING_PROMPT.md` | v1.3 † | `daf39f7d63d1a0c8f7cd8c9c48f76e818e1ac1a8635cc59e562a7595e41ced2a` |
| `README.md` | — | `d8d746f195422eadf2c764b326a04cf49819583aac07da1630c9d8e2e928bd83` |
| `AUTHORS.md` | — | `285ad8163062b9d86ba0b60306778fa8b77fc24a521ef29aa93df2532527a92b` |
| `FREEZE_RECORD.md` | v1.3+note | `12ea6f537126acc7852a0587721ed1da9ccfab135cf89bd4fb9462e266edd5ac` |

### Withheld, by design, until the independent oracle round completes (hashes published here; content not)

| File | policy ver | sha256 |
|---|---|---|
| `HARNESS_TRIAGE_KEY.md` (engine behavior at each divergence) | v1.3 ‡ | `74af5334e4c893793c1fb83322ec28b681fc44275f4f0dda49b1b31f8dd0e7d2` |
| `ENGINE_FINDINGS.md` | — | `0793d39629867a4c636c43fa62247911b36728de980215cf4068a7a47f82d136` |
| `oracles/COMMISSION_BUNDLE.md` (spec + prompt, paste-ready) | v1.3 † | `7c37dd0d2b250a825a2ae5178a8f3cdeed9d9aecaf061aa9f90042495d18fc2d` |
| `oracles/claude/oracle.py` (reference oracle) | v1.4 | `1797bafa8db89440345d93886e735741925171b3c9fa0f13b62a78db737ac810` |
| `oracles/claude/ADR.md` | v1.4 | `c0e3a782867b33cda93fe30a316fbbc8a6e14c67355b0c985ff1fb97e03839d1` |
| `validation/results.jsonl` (grammar-track dev run) | — | `ee692d9ad0b52cebe8633b6b8a3d027a9cb1da3d6c9b0dcac26cc22421e1422a` |
| `validation/REPORT.md` | — | `5a92a5a30c2e66672cf2fb06c1b5ad6a135138d92d15da34ba946f616da96ab8` |
| `validation/FINDINGS.md` | — | `e95070cd4a607b70dcb8954e5fa0327f7ec7dd3d117f54b696e05204de8b3580` |
| `validation/corpus.py` | — | `32e81ef6b47237af5626c545161d926ff18b07cb6816e8d24168aaf0a7a00fa6` |
| `validation/run.py` | — | `60ece7b9ff749773dd8be1c4417132351d3d1416f72c6044e0c65be12b2aca0b` |

**† v1.3, regeneration pending.** The commission prompt and bundle were cut at spec v1.3 and still
carry the v1.3 text; the spec is now v1.4. They **must be regenerated against v1.4 before the next
(Grok/ChatGPT) oracle round**, which will change their hashes and require a fresh anchor covering the
regenerated bundle. They are anchored here in their current v1.3 state for completeness, not as the
final commission package.

**‡** The withheld `HARNESS_TRIAGE_KEY.md` is byte-identical to the v1.3 freeze (`74af5334…`): the
engine facts it records did not change for v1.4. Its hash was already published in `FREEZE_RECORD.md`;
re-stating it here under a signed anchor strengthens that pre-commitment from "committed" to "signed
and fresh-clone-verifiable."

## Spec-ruling change-log — toward-engine / away-from-engine / neutral

Each post-differential ruling (ratified in `FREEZE_RECORD.md`) is classified by its effect on the
**differential's power to catch an engine defect**, so a reader can see where the spec was moved toward
the engine (which reduces that power on that rule) versus held against it. This is disclosed, not hidden.

- **R-f (missing/empty/unparseable destination on an egress → DENY; missing durable-write target → DENY)
  — NEUTRAL.** A conservative fail-closed default that is correct independently of the engine. The engine
  happens to match it (missing destination is floored and still judged to DENY), but the ruling was not
  made to match the engine.
- **F3 (unbindable agent's span: v1.2 DENY → v1.3 terminal GATE `["R0"]`) — TOWARD-ENGINE.** The spec was
  **revised** to match the engine's existing fail-closed-to-human behavior. The stated rationale is
  principled (a second-line control cannot evidence a breach against an identity with no authorization
  baseline, so it challenges rather than denies — the 2LoD lens), but the effect on the differential is
  that an oracle authored from v1.4 will now agree with the engine on the unbound-span case, so that case
  no longer tests the engine. Flagged as the one ruling that moved the spec toward the engine.
- **F6 (R8 also checks `envelopes[child]`; R9 empty-model-allowlist = unrestricted under R8) — NEUTRAL.**
  A delegation-check clarification; specifies what R8 evaluates without favoring engine or spec.
- **E1 / E2 / E4b (durable-write target governed only by `durable_write_scope`; `target_allowlist` is
  exact-string; empty `model_allowlist` is unrestricted under delegation) — AWAY-FROM-ENGINE.** The spec
  was held authoritative and the engine's current behavior is recorded in `HARNESS_TRIAGE_KEY.md` as a
  defect to fix in a future engine release. No spec change; the differential keeps its power on these.

Summary: 1 toward-engine (F3, principled but disclosed), 3 away-from-engine (E1/E2/E4b), 2 neutral
(R-f, F6).

## Verify (offline, from a fresh clone)

```sh
# 1) the signed freeze anchor verifies against the pinned trust root
git verify-tag freeze-prereg-v1.4-2026-12-08        # -> Good "git" signature ... SHA256:H7P0E5…

# 2) the tag message records this manifest's hash; recompute it and compare
git cat-file -p freeze-prereg-v1.4-2026-12-08 | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*'
shasum -a 256 FREEZE_MANIFEST.md

# 3) every PUBLIC file matches its row above
shasum -a 256 NORMATIVE_POLICY_SPEC.md STAGE_V2_VALIDATION_SPEC.md ORACLE_AUTHORING_PROMPT.md \
              README.md AUTHORS.md FREEZE_RECORD.md

# 4) when a withheld file is later revealed, its hash must match its row above
```

A mismatch means an input changed after this freeze; per the build contract that requires a version
increment and reconciliation of any oracle that cited the old hash.
