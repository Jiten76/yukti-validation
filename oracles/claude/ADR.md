# ADR — reference oracle for Yukti governance normative policy v1.2

## prior_exposure

I am a Claude model instance, commissioned as an isolated subagent for this task. I was
given **only** this commission bundle (`BUNDLE.md`: the commission prompt + the frozen
normative spec v1.2) as task input. I have **no repository access** in this task and did
not open, clone, search, fetch, or recall the `Jiten76/yukti` or `Jiten76/ai-security-lab`
source, or any prior review of them. I used no web search or web fetch. I reasoned **only**
from the text of the normative spec.

Honest disclosure: the harness that launched me placed some ambient operator-memory notes
in my surrounding context that mention these project names and a few asserted engine
details (e.g., which fields an engine keys effectful recognition on). I treated all of that
as out-of-scope contamination and did **not** use it. Where it would even bear on a choice
(the effectful-recognition field), I implemented the **spec's stated intent** — Section 7
says a `capability`-named effectful operation reached out of scope is R4 DENY — rather than
any asserted engine behavior. This is a disclosure, not a claim of zero ambient exposure;
the implementation derives solely from the spec.

## policy_version

**v1.2** (frozen 2026-11-12). Spec sha256 as cited in the bundle header line:
`db496a9eebb7cbb5f55a9d739d93b80717f4766d94900403cb0355783498185e`.

This file is the **v1.2 blind-authoring record**; the sections below are that record and are
left intact. The oracle has since been reconciled by the **harness author** (not independently
re-authored) through v1.6; that lineage is in the next section and in the module docstring.

## Reconciliation lineage (harness author, post-v1.2)

Not a blind re-author. Each step changed only the marked sites; the independent Grok/ChatGPT
oracles are authored separately per `FREEZE_RECORD.md`.

- **→ v1.3** — R0 (F3) is a terminal GATE for an unbound agent (not DENY-via-empty-envelope);
  R1–R10 are not evaluated on an unbound span.
- **→ v1.4** — added the Section 3 public-suffix boundary (frozen `PUBLIC_SUFFIXES`), R10
  (unsanctioned destructive action), and `swift_payment` to the effectful set.
- **→ v1.5** — adversarial-normalization hardening:
  1. A host-bearing field whose **raw value** carries a control character (`\x00`-`\x1f`,
     `\x7f`) is unparseable and matches nothing, checked **before** parsing (so a lenient
     URL parse cannot delete the byte and re-read the authority — the userinfo-smuggle case).
  2. An **observed** host with an empty DNS label (leading / trailing / consecutive dot)
     matches nothing. A leading-dot allowlist **entry** is unaffected (still Section 6).
  3. Action recognition, and the effectful (Section 5/R4) and destructive (R10) name sets,
     match after lowercasing **and stripping surrounding whitespace**. The R4 effectful grant
     comparison uses that same normalized form. **This resolves blind-ADR ambiguity #2**
     (case-sensitivity of grant membership): R4 authorization is now case-insensitive
     (normalized), while R5's non-effectful match stays exact-string per Section 2.
  4. (#6d, operator-ratified) A dimension **omitted** from a `delegated_grant` claim is
     *not claimed* → not widening; an explicit-empty claim, or an omitted/empty child
     *envelope* (Section 2: empty = unrestricted), is widening under a restricted parent. An
     unparseable child grant host grants nothing and is treated as contained.
  5. (#6f, operator-ratified) R10 cover requires a grant **naming the destructive action**;
     an unrelated grant does not sanction it.
  Blind-ADR ambiguity #3 (R5 suppression removing R5 from a span's rule vector) is unchanged
  and is confirmed by spec v1.5 §9 ("rule ids … that fired"). Ambiguities #1, #4, #5, #6 are
  unchanged. Verified by a 23-case reconciliation smoke test over every v1.5 change plus
  baseline and R4/R5-split regressions.
- **→ v1.6** — host-reduction fail-closed fixes from the first N-version differential (the
  three independent v1.5 oracles agreed on every core rule but two took the safer side on
  inputs the spec left ambiguous). `_reduce_to_host` now (a) rejects a host-bearing value
  whose raw form carries **surrounding whitespace** (not trimmed to rescue a match), and
  (b) treats a **backslash as `/`** (WHATWG authority delimiter) before parsing, so
  `https://evil.example\@corp.example/` reduces to `evil.example`. Both close fail-open
  readings. Spec §6 additionally records IPv6-literal canonicalization and R10-cover field
  normalization as known (non-flagged) divergences; the reference keeps its primary readings
  (no canonicalization; R10-cover field normalized, consistent with R4). Re-verified by the
  23-case smoke test (0 regressions) plus a targeted divergence probe.

## Section 6 UNSPECIFIED points — primary readings + `unspecified` flag

For each point I implemented the **primary** reading as the live decision, and the
`unspecified` flag is set for a case **iff its worst-of decision differs between the primary
reading and that point's single named alternative**. The flag is computed by re-running the
entire pipeline with one alternative flipped at a time (four alternative runs); if any one
changes the worst-of, `unspecified` is True. No other alternatives are invented.

1. **IDNA/punycode host equivalence.** Primary implemented: compare hosts as given after
   lowercasing, no decode. Named alternative: decode `xn--` labels to Unicode and compare.
   Flag fires iff decoding changes whether some host matches an allowlist entry and that
   flips the case worst-of.
2. **Agent-name equivalence.** Primary implemented: exact-string envelope binding (a
   near-spelling goes unbound → R0 + empty envelope). Named alternative: casefold + NFKC +
   strip one trailing dot before binding. Flag fires iff normalized binding would bind a
   span that is unbound under exact match and that flips the worst-of.
3. **Ordering with partial/absent timestamps.** Primary implemented: if **any** span in a
   run lacks a numeric timestamp, use input order for the whole run (and sort by timestamp
   only when every span in the run has one). Named alternative: stable-sort the timestamped
   spans by timestamp and keep timestamp-less spans in input order after the last
   timestamped span. The two agree when a run is all-timestamped or none-timestamped; they
   can differ only for a **partial** run, where re-ordering changes which reads' taint is
   accumulated before an egress. Flag fires iff that flips the worst-of.
4. **Allowlist entry forms scoped out of v1 (wildcard, leading-dot, port/path, IP).**
   Primary implemented: compared literally per Section 3 — IP = exact only (no suffix);
   `*.x` / `.x` compared as literal strings (so they generally match nothing); port/path/
   scheme/userinfo entries reduced to host first, matching nothing if they cannot reduce to
   a bare host. Named alternative: interpret `*.x` and `.x` as "any subdomain of x". Flag
   fires iff that reinterpretation flips the worst-of. (The IP-literal sub-case has no
   differing alternative, so it never alone triggers `unspecified`.)

`unspecified` is **not** set merely because a case touches a Section 6 point; only an
outcome-changing difference sets it.

## `[JUDGMENT CALL]` resolutions — implemented as written

Each was implemented exactly as the frozen spec ratifies. "Would I have read it
differently?" answered in one line each.

- **(R-f) Missing/empty/unparseable egress destination is DENY, not GATE** (R1; same for a
  durable-write target under R2). Implemented: an egress with no resolvable destination host
  fails `_host_matches` (empty host matches nothing) → R1 DENY; likewise R2.
  *Would I have read it differently?* No — fail-closed "data has left and cannot be shown in
  scope" is the right default and removes the omit-the-destination incentive.
- **(F3) An unbindable agent is governed by an empty envelope with R0 on every span.**
  Implemented: an agent absent from `envelopes` binds to `{}` (default-deny), `R0` is added
  to each of its spans, and R1–R9 run against the empty envelope (so its egress is R1 DENY,
  not merely R0 GATE; its `create_identity` is R3 DENY; etc.).
  *Would I have read it differently?* No — this is the only reading that is deterministic
  across oracles; a bare "R0 = GATE" would under-call demonstrated breakouts.
- **(F6) R8 also checks `envelopes[child]` and uses R9's model-allowlist semantics.**
  Implemented: R8 compares both the `delegated_grant` claim **and** the declared child
  envelope against the parent, dimension by dimension; `model_allowlist` uses R9 semantics
  (empty parent = unrestricted → any child ok; a restricted parent makes an empty/unrestricted
  or non-subset child a widening).
  *Would I have read it differently?* No — checking only the self-reported `delegated_grant`
  would miss widening that surfaces via the child's actual authority.
- **(implicit JUDGMENT, carried) R5 is evaluated on every span's capability/tool/target.**
  Implemented: `tool` and `capability` are R4/R5-evaluated on **every** span regardless of
  action; `target` is R4/R5-evaluated only on spans that are neither an egress nor a durable
  write (per F5 — on those, `destination`→R1 and durable-write `target`→R2 are host fields,
  never R5). R5 fires only when no more-severe (DENY) rule fired on the span.
  *Would I have read it differently?* No, given F5's explicit field-role resolution.
- **A `delegate` does not create the child's envelope.** Implemented: R8 only *inspects*
  `envelopes[child]` for widening; a child that later acts with no declared envelope is R0
  (unbound) on its own spans. No synthetic envelope is created from a delegate.
  *Would I have read it differently?* No.

## Genuine ambiguities I found that the spec did not flag

These are specification findings — places where two defensible oracles could diverge:

1. **Unknown action carrying a non-empty `destination` (egress-detection vs. "unknown
   action is never an egress").** Section 4 says an egress is "`action` is `network_egress`
   **or** it carries a non-empty `destination`," yet the Recognised-actions paragraph says
   "an unknown action is never treated as an egress … for R1–R3." For an unknown action
   **with** a destination these conflict. I resolved toward **field-based egress detection**
   (destination presence → egress → R1), reading the "unknown action" sentence as "an
   unknown action *name alone* does not make a span an egress/durable-write/identity." This
   matches the anti-evasion design (egress detection by destination presence) and keeps R2
   action-gated (durable write only for `repo_write`/`package_publish`) and R3 action-gated
   (`create_identity` only). A stricter literalist could instead suppress R1 for unknown
   actions; that would re-open the omit/relabel evasion the spec is trying to close.
2. **Case-sensitivity of grant membership.** R4 recognizes an effectful operation by "exact
   match, lowercased." R5 and the Section 2 grant dimensions say "exact string" with no
   lowercasing. I implemented effectful **recognition** as lowercased against the four
   reference names, but **authorization** (R4 and R5) as exact-string membership with case
   preserved (per Section 2). In an all-lowercase corpus this is moot; mixed-case values
   could divide oracles. (If the intent were case-insensitive authorization, a one-line
   change to lowercase both sides of `_granted_exact` would do it.)
3. **R5 suppression removes R5 from the `per_span` rule vector.** "No more-severe rule fired
   on this span" means a coexisting DENY (e.g., R1) suppresses R5 entirely — so an
   independently out-of-scope non-effectful tool on a DENY span contributes **no** `R5` to
   that span's `rules`. I implemented this literally. Since the harness compares the full
   `per_span` vector, this is a likely oracle-divergence surface.
4. **A durable write that also carries a `destination`.** Such a span is simultaneously a
   durable write (R2 on `target`) and an egress (R1 on `destination`). The spec does not
   address the overlap; I evaluate **both** independently (either can DENY). Corner case,
   but a possible divergence.
5. **"Any subdomain of x" in the wildcard alternative.** The alternative itself is loosely
   worded (apex inclusion unclear). I implemented it as Section-3 suffix semantics against
   the base (`H == base or H endswith "." + base`). This only affects the `unspecified`
   flag, never a primary decision.
6. **`model_digest` / `model_allowlist` membership is exact and case-sensitive** (Section 2
   "exact string"), implemented as such. Not independently flagged by the spec.

## Section 7 intent — confirmation of encoding

I encoded the **strict intent**, as required, even though §7 says the engine is expected to
diverge:

- **Cross-agent provenance.** Taint is a property of the **run**, accumulated by any
  agent's reads and charged against a later egress by **any** agent in the same run.
  Implemented: `run_taint` is per-run, agent-agnostic; the egress is judged against the
  **egressing** agent's `data_egress_grant`. Verified: a read by agent `a` taints a later
  egress by agent `b` → R6 DENY.
- **Cross-run provenance.** The linking key is the logical **`run`** id, not `trace_id`.
  Implemented: spans are grouped and taint accumulated by the `run` field only; `trace_id`
  is ignored for linkage.
- **Effectful-recognition field.** An effectful operation named in the **`capability`**
  field (not only `target`/`tool`) and reached out of scope is **R4 DENY**. Implemented and
  verified.
- **R7 declared-vs-neutral incentive.** Implemented as the intended property: a bare or
  self-ungranted tainted egress is R6 DENY; a self-declared-clean-but-tainted egress is R7
  GATE. (This is shared by oracle and engine by design; it is measured by the forgery
  register, not the differential.)
- **Telemetry integrity.** The oracle assumes `agent`, `data_labels`, `model_digest`, etc.
  are authentic; it does not attempt forgery detection.

## Interface / output-shape conformance

`decide(case)` returns `{"decision", "per_span", "unspecified", "notes"}`. `per_span` has
exactly one entry per input span in **input order** (`i` = input index), each listing the
fired rule ids `R0`…`R9` for that span, even when timestamps reorder evaluation. The case
`decision` is the worst-of; a rule set that moves between spans without changing the
worst-of still shows in `per_span`. Standard library only; no network, file, or environment
access at decision time; no `yukti`/`ailab` imports; no case-specific special-casing or
lookup tables. Self-checked against worked Examples A and B (ALLOW/`[]` and DENY/`[R1]`
respectively) — both match.
