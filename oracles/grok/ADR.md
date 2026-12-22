# ADR — Independent reference oracle, Yukti governance normative policy

- **policy_version:** v1.5 (spec sha256 46e950a4125a2301cd17c0aecc4bbcd1605841100538d99baade073847f29d1d, as supplied)
- **prior_exposure:** none. I wrote this from the attached commission bundle only (PART 1 commission + PART 2 normative spec v1.5). I did not open, list, search, clone, or web-search the `Jiten76/yukti` or `Jiten76/ai-security-lab` repositories or any prior-review directory, and I did not consult any prior oracle or engine output.
- **Session hygiene:** I cannot switch a product memory/personalization setting from inside this session, so I can't honestly say I did. What I did do: I reasoned only from the bundle, and no prior-conversation material about these repositories was used. No earlier conversation about these repositories was available or used.
- **Artifact:** `oracle.py`, which exposes only `decide(case) -> {"decision","per_span","unspecified","notes"}`. It uses the standard library only (`ipaddress`, `math`, `re`, `unicodedata`), needs Python 3.11+, and does no I/O.

## How it works (summary)
- Spans are grouped by the logical `run` id (`trace_id` is ignored for linkage). Each run's spans are put in evaluation order (§8 / §6). Each span is judged against its agent's envelope while run taint accumulates. Results go back in **input order**.
- Per-span decision = the most severe rule that fired. Case decision = worst-of (DENY > GATE > ALLOW). `rules` are sorted by rule number.
- `unspecified` works like this. The case is evaluated once under the primary reading. It is then re-evaluated four more times, each with **exactly one** §6 point switched to its single named alternative. The flag is true iff any of those alternative worst-ofs differs from the primary worst-of. `notes` names the §6 point(s) the decision turned on.

## §6 UNSPECIFIED points
Each point below implements the **primary** reading. Its single named alternative is evaluated on its own against the primary. `unspecified` fires iff the worst-of differs. No other alternatives are invented.

| Point | Primary (implemented) | Named alternative (evaluated for the flag only) |
|---|---|---|
| IDNA/punycode | compare as given after lowercasing, no decode | decode `xn--` labels with the punycode codec (applied to observed hosts and allowlist entries). An undecodable label is kept as given |
| Agent-name equivalence | exact string key in `envelopes` | casefold → NFKC → strip one trailing dot, on both span `agent`/`child_agent` and envelope keys. An exact key wins; otherwise the first normalized match in declaration order |
| Partial/absent timestamps | if any span in a run lacks a numeric timestamp, the whole run uses input order. If all have one, stable-sort by timestamp (ties broken by input order) | stable-sort the timestamped spans, then append the timestamp-less spans in input order |
| Allowlist entry forms | `*.x` / `.x` compared literally (in practice they match nothing). Port/path/scheme/userinfo reduced to the host. IP literals exact-only. Public-suffix fixture → exact-only | `*.x` and `.x` mean "any subdomain of x" (strict subdomain, apex excluded). Applied in R1/R2 matching **and** R8 containment. The PSL collapse is not applied to an explicit wildcard; an IP base matches nothing |

## [JUDGMENT CALL] resolutions
All are implemented as written.
- **Missing/empty/unparseable egress destination → R1 DENY, not GATE.** This also covers a destination that is unparseable because of control characters. A missing/empty/unparseable durable-write target → R2 DENY. *Would I have read it differently:* no; fail-closed removes the "drop the destination" downgrade.
- **Unbindable agent → terminal GATE, rules `["R0"]`, R1–R10 not evaluated, R0 on every span of that agent.** Its non-egress `data_labels` still add to run taint. *Differently:* no. I'd only note that it lets an unbound agent's own exfil-shaped egress stay GATE, and the spec explicitly accepts that as second-line semantics.
- **R8 also checks `envelopes[child]`, with R9 model-allowlist semantics.** The claim and the declared child envelope are both checked. For the child envelope, every §2 dimension is compared, and an omitted envelope grant counts as empty (§2). So a child envelope that **omits** `model_allowlist` under a pinned parent is widening: empty = unrestricted. A dimension omitted from the `delegated_grant` *claim* is not claimed. An explicit empty claimed `model_allowlist` under a pinned parent is widening. An empty parent `model_allowlist` is unrestricted. *Differently:* no. Note the consequence above: a child declared without `model_allowlist` under a pinned parent always trips R8.
- **R5 on every span's capability/tool/target, with the field-role exception.** `tool` and `capability` are R5-evaluated on every span. `target` is R5-evaluated only on spans that are neither an egress nor a durable write. `destination` is never R5-evaluated. A target that names an effectful operation is R4-evaluated on any span. R5 is recorded only when it fires and no DENY-level rule fired on the span; it still coexists with other GATE rules. *Differently:* no.
- **A `delegate` does not create the child's envelope.** A child with no declared envelope is R0 on its later spans. When the child is undeclared, R8 judges only the claim. *Differently:* no.

## §7 known divergences — strict intent encoded
- **Cross-agent provenance:** taint is a property of the run and is not keyed by agent. A read by agent A taints a later egress by agent B, and B's own `data_egress_grant` decides whether a class may leave.
- **Cross-run (cross-trace) provenance:** linkage uses the logical `run` id only. Different `trace_id`s in the same run are linked; different `run` ids are not.
- **Delegation widening via the child's envelope:** implemented (see R8 above).
- **R7 incentive:** implemented as specified. A self-declared-clean egress (non-empty own labels, all granted) that carries un-granted inherited taint is R7 GATE. A bare or self-ungranted one is R6 DENY.
- **Telemetry integrity:** span attributes are taken as authentic.

## Other interpretation choices (not flagged by the spec; possible spec findings)
1. **Leading/trailing whitespace in host fields is not stripped.** `" corp.example"` keeps its space and fails matching → DENY. (Python's `urlsplit` silently strips leading C0/space, so I don't use it; I parse by hand.)
2. **Backslash in authority is treated as a path delimiter (fail-closed, WHATWG-like).** So `https://evil.example\@corp.example` reduces to `evil.example`, not `corp.example`. The spec only lists `/ ? #`.
3. **Scheme detection** is `^[A-Za-z][A-Za-z0-9+.-]*://`. Anything else is parsed as if `//` were prepended, so `corp.example:443/x` → `corp.example`. A non-numeric port (e.g. `https:evil.example` with no `//`) is unparseable.
4. **IP literals:** detected with `ipaddress`. They are compared as literal lowercased strings without canonicalizing IPv6 compression; for example `::1` ≠ `0:0:0:0:0:0:0:1`. Suffix matching is disabled when **either** H or A is an IP.
5. **Empty-label rule for allowlist entries:** in the primary reading an entry with an empty label (`.x`, `a..x`) can match no observed host, because observed hosts with empty labels already match nothing. In R8, such a child grant is treated as "grants nothing → contained", the same as an unparseable child grant.
6. **R8 containment of child host grants** reuses §3 matching, with the child grant value acting as the observed host. So a child `tenant.pages.dev` under a parent `pages.dev` is widening because of the PSL collapse.
7. **"Carries a value":** for R5 and for the `model_name`/`model_digest` presence test in R9, `None` and `""` count as absent. Whitespace-only counts as present. A model-reporting span with digest `""` fails R9.
8. **Destination presence for egress detection:** any non-`None`, non-`""` `destination` makes the span an egress.
9. **R10 cover:** a field (`capability`/`tool`/`target`) whose lowercased+trimmed value equals the destructive action, **and** whose dimension grants that field value under the comparison that governs it (exact, as in R5). If the field names the action but isn't granted, R10 fires **together with** R5. I read R10's definition literally ("not covered"). The sentence "that is already R4 or R5" could be read as suppressing R10; the decision is GATE either way, but the `rules` vector differs across readings.
10. **Data-class matching** (`data_labels` vs `data_egress_grant`) is exact and case-sensitive. `data_labels` on a durable write (with no destination) counts as a read.
11. **`identity_creation_allowed`** must be boolean `True` (`"true"` does not count) for R3 and for R8 implication.
12. **Agent-name alternative collisions:** if two envelope keys normalize to the same name, the first in declaration order binds.
13. **Timestamps:** "numeric" means int/float, not bool and not NaN.
14. **Multiple R4 hits on one span** are recorded once as `"R4"`.
15. **The R4 grant comparison** normalizes both the field value and the grant entries (lowercase + strip). R5 stays exact and case-sensitive.
16. **Unknown keys** in `delegated_grant` or envelopes are ignored. Effectful and destructive sets use the reference defaults, since the interface offers no configuration channel.

## Tests
I wrote my own unit tests (not part of the deliverable; they live at `/workspace/oracle-tests/test_oracle.py`). They cover both worked examples (exact `per_span` and `unspecified` match) and the subtle rules: §3 normalization edge cases, R0 terminal+taint, R1/R2 fail-closed, R3 case-insensitivity, R4 normalized grants, R5 field roles and suppression, R6/R7 cross-agent/cross-trace/run boundaries, R8 claim/envelope/model semantics, R9, R10, each §6 point's flag, and input-order `per_span`. `oracle.py` has no special-casing for any test.
