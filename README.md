# yukti-validation

Pre-registration materials for an independent, differential validation of the
[Yukti](https://github.com/Jiten76/yukti) agent-governance engine.

## What this is

Yukti is a deterministic second-line control: it decides ALLOW / GATE / DENY on a trace
of agent actions, judged against a declared task envelope. The question this repo exists
to answer is not "do Yukti's own tests pass" (they do, and self-tests prove little). It
is "does Yukti decide what the policy intends, judged by parties that did not write
Yukti's code".

The method is N-version differential validation:

1. Write the intended policy as a standalone specification, from design intent, not from
   the engine. That is `NORMATIVE_POLICY_SPEC.md`.
2. Commission several reference oracles, each authored by a different model from the spec
   alone, code-blind. The commission is `ORACLE_AUTHORING_PROMPT.md`.
3. Run every oracle and the engine over one sealed corpus. Every disagreement, engine vs
   oracle or oracle vs oracle, is a finding, triaged as an engine defect, a spec
   ambiguity, or an oracle defect.
4. Fix the inputs before the run and timestamp them, so the result cannot be tuned after
   the fact (commit-reveal). The freeze is `FREEZE_RECORD.md`.

The full build contract for the harness is `STAGE_V2_VALIDATION_SPEC.md`.

## What is here, and what is deliberately not

This repo publishes the **pre-registration layer**: the inputs that must be fixed and
public before an honest oracle round, so a reader can confirm they were not changed to
fit a result.

Present:

- `NORMATIVE_POLICY_SPEC.md`: the intended policy (v1.5, frozen; rules R0 through R10).
- `ORACLE_AUTHORING_PROMPT.md`: the blind commission handed to each model.
- `STAGE_V2_VALIDATION_SPEC.md`: the build contract and the honest-claims section.
- `FREEZE_RECORD.md`: the frozen hashes, including the hash of the withheld triage key.

Withheld, by design, until the independent oracle round is complete:

- the harness triage key (the engine's actual behavior at each divergence point),
- the engine-findings tracker,
- the reference oracle implementation and its decision record,
- the differential run results.

These are withheld because publishing them now would let a model commissioned later read
the engine's behavior and lose its blindness. Their hashes are already in
`FREEZE_RECORD.md`, so when they are revealed you can confirm they were fixed in advance
and not edited to match. That is the point of pre-registration.

## Honest status

- **Nothing here is "validated".** In this project that word attaches only to the
  sealed-fuzz differential, run once from a revealed seed against the anchored inputs.
  That run has not happened. A visible grammar-track dev run exists (one reference
  oracle, agreeing with the engine on all but one pre-declared known limitation); it is
  held with the other results until the independent round.
- **Independence is partial and disclosed.** Every model has seen public repositories
  before; blindness is enforced by authoring from the spec with no code access and an
  import guard, not by claiming the authors are strangers to the work. A human review of
  the spec and oracles is the stronger form, and is named as such in the build contract.
- **Spec version.** The spec here is v1.5. The commission prompt and bundle are regenerated
  against v1.5, and the Claude reference oracle is reconciled to v1.5; the freeze record carries
  a v1.5 supersede note. v1.5 hardens adversarial input normalization (raw-value control-character
  reject before parsing, empty-DNS-label observed hosts, whitespace-trimmed name matching) and
  ratifies two delegation / destructive-action decisions. The v1.4 and v1.5 changelogs are inside
  the spec; the authoritative current hashes are in `FREEZE_MANIFEST.md`.
- The largest real gap, cross-agent and cross-run provenance, is disclosed in the spec
  (Section 7) and is measured, not hidden.

## Reproduce the freeze

From the repo root:

```sh
shasum -a 256 NORMATIVE_POLICY_SPEC.md ORACLE_AUTHORING_PROMPT.md
```

See `FREEZE_MANIFEST.md` for the authoritative current (v1.5) hashes and the signed anchor, and
`FREEZE_RECORD.md` for the v1.3 to v1.5 version notes and the ratification history.
