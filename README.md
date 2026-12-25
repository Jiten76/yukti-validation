# yukti-validation

Frozen, forward-tamper-evident commission inputs for an independent, differential
validation of the [Yukti](https://github.com/Jiten76/yukti) agent-governance engine.

> **Read this first.** The intended-policy spec published here is **v1.6**, a refinement
> made *after* a first differential pass. The version the blind oracles were authored
> against is **v1.5**, whose pre-commitment anchor (`freeze-prereg-v1.5-2026-12-08` ->
> `5a32ed8`) is untouched and is the single baseline for oracle blindness. What this repo
> provides is **forward** tamper-evidence: from each signed anchor on, no input can be
> changed to fit a later result without breaking a signature. It is **not** a
> freeze-then-run-once pre-registration of the validated v1.6 spec, and v1.6 is not the
> version the blind oracles saw. See "Honest status" below for the full disclosure.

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

This repo publishes the **frozen commission inputs**: the materials fixed and made public
for an honest oracle round, each forward-tamper-evident from its signed anchor, so a reader
can confirm none were changed after the anchor to fit a result. For the spec specifically,
"fixed before the round" holds at **v1.5** (the version the blind oracles saw, anchored and
untouched); the **v1.6** spec published here is a later, disclosed refinement.

Present:

- `NORMATIVE_POLICY_SPEC.md`: the intended policy (v1.6, frozen; rules R0 through R10).
- `ORACLE_AUTHORING_PROMPT.md`: the blind commission handed to each model.
- `STAGE_V2_VALIDATION_SPEC.md`: the build contract and the honest-claims section.
- `FREEZE_MANIFEST.md`: the authoritative current hashes, including the hashes of every withheld
  file, anchored by a signed tag.
- `FREEZE_RECORD.md`: the version notes and ratification history behind the freezes.
- `VERIFY.md`: how a stranger with a fresh clone checks all of this in about 15 minutes.
- `REVEAL.md`: the 2026-12-21 reveal of everything listed below.

Held until 2026-12-21, now revealed (see `REVEAL.md`):

- the harness triage key (the engine's actual behavior at each divergence point),
- the engine-check instruments and their outputs (the runs the triage key rests on),
- the engine-findings tracker,
- the reference oracle implementation and its decision record,
- the two received independent oracles and their decision records,
- the grammar-track dev-run results.

These were withheld while an oracle commission was open, because publishing them would let a
model commissioned later read the engine's behavior and lose its blindness. Their hashes were
fixed in `FREEZE_MANIFEST.md` under the signed anchor before the reveal, so you can confirm
each revealed file was fixed before that anchor and not edited afterward to fit a result: every
file above hashes to its manifest row, byte-identical. That forward tamper-evidence, not a
claim that any input pre-dates the engine, is what this layer gives. From the reveal on, no
newly commissioned oracle can be called blind; the two received oracles were pinned on receipt
(2026-12-08), before any engine fact was published, so a sealed run against exactly those
oracles remains possible.

## Honest status

- **Nothing here is "validated".** In this project that word attaches only to the
  sealed-fuzz differential, run once from a revealed seed against the anchored inputs.
  That run has not happened (its generator and seed commitment were never built). What
  has run is published in full: the **frozen-corpus differential of 2026-12-25**, every
  case of the frozen corpus through the pinned engine and all three pinned oracles,
  with full four-party agreement on 32 of 33 cases and the single divergence being the
  pre-declared known limitation KL1 (`validation/RESULTS.md`); plus, since the
  2026-12-21 reveal, the grammar-track dev run, the 65-case engine-check and 33-case
  triage-check on the signed engine release, and the probe-surface differential pass.
  See `REVEAL.md` for what each does and does not claim.
- **Independence is partial and disclosed.** Every model has seen public repositories
  before; blindness is enforced by authoring from the spec with no code access and an
  import guard, not by claiming the authors are strangers to the work. A human review of
  the spec and oracles is the stronger form, and is named as such in the build contract.
- **Spec version.** The spec here is **v1.6**, a post-differential refinement of the
  pre-registered v1.5. The commission prompt, bundle, and build contract stay at **v1.5** - the
  version the blind oracles were authored against - while only the spec and the Claude reference
  oracle + ADR advance to v1.6. A first differential pass over the v1.6-change surface (probe
  cases, ahead of the sealed corpus) ran the two returned independent oracles against the
  reference: they agreed on every core v1.5 rule and surfaced two fail-open host-reduction gaps
  the reference had taken the unsafe side of. v1.6 closes both fail-closed, **adopting the
  independent oracles' reading** (a host-bearing field's raw value is not whitespace-stripped to
  rescue a match; a backslash is an authority delimiter) - the opposite of tuning the spec to a
  result - and records two minor differences (IPv6-literal canonicalization; R10-cover field
  normalization) as known Section 6 divergences. v1.5 had hardened adversarial input normalization
  (raw-value control-character reject before parsing, empty-DNS-label observed hosts,
  whitespace-trimmed name matching) and ratified two delegation / destructive-action decisions.
  The changelogs are inside the spec; the authoritative current hashes are in `FREEZE_MANIFEST.md`.
- The largest real gap, cross-agent and cross-run provenance, is disclosed in the spec
  (Section 7) and is measured, not hidden.

## Reproduce the freeze

Follow `VERIFY.md`: it checks every freeze tag against the pinned trust root, recomputes every
public hash in the manifest, and confirms which files are published and which are held. The quickest
spot check, from the repo root:

```sh
shasum -a 256 NORMATIVE_POLICY_SPEC.md ORACLE_AUTHORING_PROMPT.md
```

See `FREEZE_MANIFEST.md` for the authoritative current (v1.6) hashes and the signed anchor, and
`FREEZE_RECORD.md` for the v1.3 to v1.6 version notes and the ratification history.

## Success criteria for the whole portfolio

[`criteria/`](criteria/) holds the portfolio's exit criteria and one command that checks them: `criteria/criteria.py` clones the five public repos and prints PASS, FAIL or MANUAL for every criterion. On 2026-12-19 it gave 27 PASS, 0 FAIL and 11 MANUAL (the MANUAL items need a person). See [`criteria/README.md`](criteria/README.md) to run it.

## Part of a portfolio

<!-- S8 canonical family block - owner-ratified LOCKED 2026-12-10 (reviews/CREDIBILITY_DECISIONS_LOCKED.md §2). One identical block across every repo; one-liners verbatim, do not drift. -->
**The portfolio - seven repos, one idea:**
- **[yukti](https://github.com/Jiten76/yukti)** govern: catches an agent doing what it was never sanctioned to do (unsanctioned egress, excessive agency, identity fabrication), judged from the trace against a per-run task envelope.
- **[sakshi](https://github.com/Jiten76/sakshi)** attest: reconciles what an agent reported against what its environment independently proves.
- **[pramana](https://github.com/Jiten76/pramana)** assess: deterministic Zero-Trust maturity scoring over real yukti/sakshi evidence.
- **[ai-security-lab](https://github.com/Jiten76/ai-security-lab)**: the adversarial agent scenarios the engine is tested against.
- **yukti-validation** (you are here): independent N-version differential validation of the engine against code-blind oracles.
- **[evidence-anchors](https://github.com/Jiten76/evidence-anchors)**: out-of-band, signed tamper-evidence anchors.
- **[agentic-risk-portfolio](https://github.com/Jiten76/agentic-risk-portfolio)**: the risk-as-code portfolio, seeded, sealed, browser-re-checkable scenarios that crosswalk to a KRI catalog and export to OSCAL.
