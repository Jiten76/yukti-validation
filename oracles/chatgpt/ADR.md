# Architecture Decision Record — independent governance oracle

## Status

Implementation candidate for normative policy **v1.5** (frozen 2026-12-08).

## Commission disclosures

- **prior_exposure:** Prior exposure exists. Earlier conversations included review and positioning work concerning the Yukti and AI Security Lab projects and references to their repositories. I did not open, clone, search, or consult either repository while producing this implementation. This is a disclosure, not a claim of repository blindness.
- **Session hygiene:** This work was **not** authored in a fresh session with memory/personalization turned off. The current session had prior-conversation context available. That commission requirement was not satisfied; the implementation is therefore not eligible to be represented as having passed the requested session-hygiene condition.
- **policy_version:** v1.5.
- **Specification identity:** The supplied bundle identifies the frozen spec SHA-256 as `46e950a4125a2301cd17c0aecc4bbcd1605841100538d99baade073847f29d1d`.

## Implementation decisions

`oracle.py` exposes `decide(case: dict) -> dict`, uses only the Python standard library, and performs no I/O, environment access, or network access at decision time. It returns `decision`, `per_span`, `unspecified`, and `notes`. The per-span vector is restored to input order even when evaluation is timestamp-ordered.

The reference defaults are used for the operator-configurable effectful and destructive sets because the §9 case interface supplies no configuration field for overriding them. Host matching uses the frozen public-suffix fixture in §3. Agent-envelope binding is exact in the primary implementation. Run taint is keyed by logical `run`, not `trace_id` or agent.

## §6 UNSPECIFIED points

For each point below, the implementation uses the specified **primary** reading. `unspecified` is set only when the case-level worst-of decision changes under that point's one named alternative. Merely touching the condition is not sufficient.

1. **IDNA/punycode host equivalence:** Primary implemented: lowercase and compare as supplied; no punycode decoding. The named alternative decodes `xn--` labels to Unicode before comparison.
2. **Agent-name equivalence:** Primary implemented: exact string key match between span `agent` and `envelopes`. The named alternative casefolds, applies NFKC, and strips one trailing dot for binding.
3. **Ordering with partial or absent timestamps:** Primary implemented: if any span in a logical run lacks a numeric timestamp, preserve input order for the entire run. The named alternative sorts numeric-timestamp spans stably and places timestamp-less spans afterward in their input order.
4. **Allowlist entry forms scoped out of v1:** Primary implemented: wildcard and leading-dot entries are literal/non-pattern entries; IP literals are exact-only; scheme/port/path/userinfo entries are reduced to a host where parseable. The named alternative interprets `*.x` and `.x` as any subdomain of `x`.

The implementation evaluates each named alternative independently against the primary case decision and sets the flag if any one changes the worst-of decision. It does not combine alternatives into a synthetic fifth interpretation.

## §4 [JUDGMENT CALL] resolutions

- **Missing-destination egress is DENY, not GATE:** Implemented as R1. A `network_egress` with absent, empty, or unparseable destination fires R1. I would not read this differently; the policy explicitly treats the egress assertion as evidence that data left.
- **An unbindable agent is terminal GATE with `rules: ["R0"]`:** Implemented. R1–R10 are not evaluated for that span, and R0 is recorded on every span whose agent cannot be bound. I would not read this differently; an absent authorization baseline cannot evidence a breach under the stated second-line model.
- **R8 checks `envelopes[child]` and uses R9 model-allowlist semantics:** Implemented. Both the reported claim and a declared child's actual envelope are checked; an empty parent model list is unrestricted, while an empty child model list under a restricted parent widens. I would not read this differently; this is explicit in v1.5.
- **R5 is evaluated on every span's capability/tool/target, subject to field roles and the more-severe-rule condition:** Implemented. `capability` and `tool` are always considered; `target` is considered only when the span is neither an egress nor a durable write. R5 is suppressed on a span when a more-severe DENY rule fires. I would not read this differently; §4 expressly states the F5 field-role ruling and the same-span severity condition.
- **A `delegate` does not create the child's envelope:** Implemented. R8 can inspect a child envelope only if it is already declared in `envelopes`; it does not mutate the envelope registry. A later child span without an envelope receives terminal R0. I would not read this differently; the text is explicit.

## §7 known intended-vs-engine divergences

- **Cross-agent provenance:** Implemented as run-wide taint. A read by agent A contributes to a later egress by agent B in the same logical run; the egressing agent's own `data_egress_grant` determines whether carried classes are granted.
- **Cross-run provenance:** Implemented by grouping on the case's logical `run` id. `trace_id` is not used as the taint key, so spans in different traces but the same logical run share taint.
- **Delegation widening via child's declared envelope:** Implemented. R8 compares `envelopes[child_agent]` to the parent in addition to any dimensions actually present in `delegated_grant`. An omitted claim dimension is not itself widening; the child's declared envelope remains independently assessed.
- **R7 incentive:** Implemented as written. An egress with its own non-empty, entirely granted labels but inherited ungranted taint receives R7 GATE; a bare egress or one whose own labels include an ungranted class receives R6 DENY.
- **Telemetry integrity:** Assumed. The oracle trusts span attributes, including `agent`, `data_labels`, and `model_digest`; it does not attempt to detect forged telemetry.

## Additional specification findings / ambiguities

These are not silently resolved by importing engine behavior. They should be considered for a future spec revision or a loader/build-contract clarification.

1. **Operator-configurable rule sets versus the `decide` input contract.** §5 and §4 call the effectful and destructive sets operator-configurable, but §9 defines no configuration argument or case field. This implementation uses the listed reference defaults. A future revision should specify where configuration is supplied, how it is validated, and whether configuration is part of the frozen policy/hash.
2. **R8 grant-value schema and normalization.** The loader is said to guarantee well-typed scalar span attributes, but the exact schema for nested `delegated_grant` dimensions and envelope grant arrays is not fully reproduced in §9. The implementation expects list-like values for list grants and treats unexpected shapes defensively as empty. A normative JSON schema should state accepted types, duplicate handling, and whether non-string members are rejected before `decide`.
3. **R10 matching of a destructive verb in a grant field.** The destructive `action` set is explicitly lowercased and trimmed. The text says the span carries a field equal to the destructive verb and the matching grant dimension grants it, but does not separately state whether the field and grant comparison receive R4's normalization. This implementation uses exact field/grant equality against the normalized action token; therefore case/whitespace variants in the field do not count as R10 cover. The spec should state this explicitly. (R5 remains exact-string.)
4. **Meaning of “declares `data_labels`” for an empty list.** §8 says a read declares `data_labels`; the §9 shape permits a list but does not say whether an explicitly present empty list is a read event. This implementation treats any non-egress span with the key present as a read, adding zero classes for an empty list. This does not change taint contents, but can matter if read-event accounting is later exposed.
5. **Malformed logical-run identifiers.** §9 types `run` as `str`, and the loader is expected to validate input. The behavior for missing, null, or non-string run identifiers is therefore not normative here. The implementation groups equal Python values as keys and should be used only with loader-valid cases.
6. **Unspecified flag composition.** §6 defines each alternative against its primary reading but does not explicitly state whether multiple alternatives should be tested independently or combined. This implementation tests each one independently and sets the flag if any independently changes the primary worst-of. This is the least assumptive reading; a short sentence in §6 could make it explicit.
7. **Host parser edge grammar.** §3 specifies the reduction outcome but not a complete URL grammar for malformed authorities, percent-encoded host characters, backslashes, or unusual IPv6 spellings. This implementation uses Python's standard-library URL parser plus `ipaddress`, with explicit control-character and empty-label checks. If cross-language oracle agreement is required, the exact accepted URL grammar should be frozen with test vectors.
8. **Non-finite timestamps.** §6/§8 say numeric timestamps but do not state whether NaN or infinity count as numeric. The implementation currently treats Python `int`/`float` values (excluding booleans) as numeric; a loader schema should reject non-finite values or the spec should define their ordering.
9. **R8 treatment of unusual host grant entries.** §3 scopes wildcard and leading-dot allowlist forms to literal comparison, while §4 says an unparseable child host grant grants nothing and is treated as contained for widening. The implementation treats wildcard/leading-dot child entries as grants that grant nothing and hence do not widen. A direct sentence could distinguish these literal-but-nonmatching entries from syntactically unparseable values.

## Validation status and limitations

The implementation was syntax-compiled and exercised with 26 focused checks covering both commission examples, R0–R10, R5 suppression, R6/R7 provenance, R8 child-envelope/model semantics, v1.5 host rejection cases, and each of the four §6 alternative triggers. That is not equivalent to a sealed-corpus differential run, a formal proof, or an independent review of an existing implementation. No engine, other oracle, repository source, or sealed corpus was consulted. The existing implementation was not present in the supplied bundle and remains to be reviewed separately.

Before treating this as a 10/10 oracle, run a separately authored adversarial test suite covering every rule alone, every pairwise interaction that can change severity, all §6 alternative-trigger cases, timestamp ties/partial timestamps, cross-agent and cross-trace taint, R8 claim-vs-child-envelope cases, and host parser boundary cases. Preserve any disagreements as findings rather than tuning the oracle to match another implementation.
