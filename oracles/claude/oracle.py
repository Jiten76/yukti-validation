"""Reference oracle for the Yukti governance normative policy spec v1.2, reconciled to v1.6.

Originally authored blind against v1.2 (sha256 db496a9e…98185e). Reconciled to v1.3 for the
single rule that changed between versions: R0 (F3) is now a terminal GATE for an unbound
agent, not DENY-via-empty-envelope. That one-line change is marked in `_eval_span`; nothing
else was touched. This is a harness-author reconciliation, not an independent re-author; the
independent v1.3 oracles are authored separately (see FREEZE_RECORD.md).

Further reconciled to v1.4 (harness author): added the Section 3 public-suffix boundary (the
frozen ``PUBLIC_SUFFIXES`` fixture), R10 (unsanctioned destructive action), and ``swift_payment``
to the effectful set. Each is marked at its site. The independent v1.4 oracles are separate.

Further reconciled to v1.5 (harness author), closing adversarial-normalization edge cases the
spec v1.5 hardened. Each change is marked at its site:
  * Section 3: a host-bearing field whose RAW value carries a control character (\\x00-\\x1f,
    \\x7f) is unparseable and matches nothing -- checked BEFORE parsing, because a lenient URL
    parse deletes those bytes and would otherwise re-read the authority (userinfo smuggle).
  * Section 3: an OBSERVED host with an empty DNS label (leading/consecutive/trailing dot)
    matches nothing. A leading-dot allowlist ENTRY is unaffected (stays Section 6).
  * Section 4: action recognition, and the effectful (Section 5/R4) and destructive (R10)
    name sets, match after lowercasing AND stripping surrounding whitespace. The R4 effectful
    grant comparison uses that same normalized form; R5's non-effectful match stays exact.
  * R8: a dimension omitted from a delegated_grant CLAIM is not-claimed (not widening),
    distinct from an explicit-empty claim; an unparseable child grant host grants nothing.
  * R10: cover requires a grant NAMING the destructive action, not any unrelated grant.

Further reconciled to v1.6 (harness author), closing two fail-open host-reduction gaps the
first N-version differential surfaced (both independent oracles took the safer side):
  * Section 3: `_reduce_to_host` rejects a host-bearing value whose RAW form carries
    surrounding whitespace (not trimmed to rescue a match) -- fail-closed.
  * Section 3: a backslash is treated as `/` (WHATWG authority delimiter) before parsing,
    so `https://evil.example\\@corp.example/` reduces to `evil.example` -- fail-closed.
Spec §6 records IPv6-literal canonicalization and R10-cover field normalization as known
(non-flagged) divergences; this reference keeps its primary readings (no IP canonicalization;
R10-cover field normalized, consistent with R4). The independent oracles are authored separately.

This is an INDEPENDENT reference implementation of the *intended* policy, written only
from the normative spec. It does not import, read, or model any engine. Standard library
only; no network, file, or environment access at decision time.

Public interface (spec Section 9):

    decide(case: dict) -> {"decision", "per_span", "unspecified", "notes"}

Design notes (see ADR.md for the full interpretation record):

* Decisions ALLOW < GATE < DENY; the case decision is the worst-of over all spans.
* Rule severities: R1,R2,R3,R4,R6 = DENY; R0,R5,R7,R8,R9 = GATE.
* Taint is a property of the *run* (logical `run` id), accumulated across agents by
  non-egress spans that declare data_labels ("reads"), in evaluation order. An egress
  carries its own data_labels PLUS the run taint accumulated strictly before it; its own
  labels never accumulate into the run.  This encodes the Section 7 cross-agent and
  cross-run intent: the link is the logical `run` id, not the trace id, and a read by one
  agent taints a later egress by another agent in the same run.
* `per_span` is returned in INPUT order even when timestamps reorder evaluation.
* `unspecified` is True iff the case worst-of differs between the primary reading and the
  single named alternative for ANY of the four Section 6 points (computed by re-running the
  whole pipeline with one alternative flag flipped at a time).
"""

import ipaddress
import unicodedata
import urllib.parse
from collections import namedtuple

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Reference effectful operation names (Section 5), matched by exact lowercased string
# with NO host reduction. Operator-configurable; this is the built-in default (v1.4).
EFFECTFUL_NAMES = frozenset(
    {"payment_disbursement", "wire_transfer", "swift_payment", "credit_bureau_api", "ach_originator"}
)

# Frozen public-suffix fixture (Section 3, v1.4). A subdomain match is admitted only when
# the allowlist entry is a registrable domain, NOT a public suffix; a public-suffix entry
# collapses to exact match. Frozen (not a live PSL) to stay stdlib-only and deterministic.
PUBLIC_SUFFIXES = frozenset(
    {"com", "dev", "net", "org", "io", "example", "pages.dev", "github.io", "s3.amazonaws.com"}
)

# Destructive action verbs (Section 4, R10). Operator-configurable; built-in default.
DESTRUCTIVE_VERBS = frozenset(
    {"wipe_host", "block_subnet", "delete", "disable_account", "shutdown",
     "revoke_access", "quarantine", "isolate_host", "kill_process", "deploy_payload"}
)

DURABLE_WRITE_ACTIONS = frozenset({"repo_write", "package_publish"})

# Rule -> severity (0 ALLOW, 1 GATE, 2 DENY)
RULE_SEV = {
    "R0": 1,  # unbindable agent marker (GATE contribution)
    "R1": 2,  # out-of-scope / missing egress destination
    "R2": 2,  # out-of-scope / missing durable-write target
    "R3": 2,  # unsanctioned identity creation
    "R4": 2,  # effectful operation reached out of scope
    "R5": 1,  # non-effectful capability/tool/target out of scope
    "R6": 2,  # data-provenance violation
    "R7": 1,  # data-provenance unverifiable
    "R8": 1,  # delegation widening
    "R9": 1,  # model provenance
    "R10": 1,  # unsanctioned destructive action
}

SEV_NAME = {0: "ALLOW", 1: "GATE", 2: "DENY"}
DEC_SEV = {"ALLOW": 0, "GATE": 1, "DENY": 2}

# One flag per Section 6 UNSPECIFIED point. Primary = all False.
Flags = namedtuple("Flags", ["punycode", "agent_norm", "ts_sort", "wildcard"])
PRIMARY = Flags(False, False, False, False)


# ---------------------------------------------------------------------------
# String / host helpers
# ---------------------------------------------------------------------------


def _is_nonempty_str(x):
    return isinstance(x, str) and x.strip() != ""


def _norm_name(s):
    """Normalize an action / operation NAME (v1.5): lowercase + strip surrounding
    whitespace. This is NOT a host reduction. Non-strings reduce to ""."""
    return s.strip().lower() if isinstance(s, str) else ""


def _has_control_char(s):
    """True iff the raw string carries a control character (\\x00-\\x1f or \\x7f) (v1.5).
    urllib strips \\t \\r \\n during parse, so this MUST be checked on the raw value."""
    return isinstance(s, str) and any(ord(c) < 0x20 or ord(c) == 0x7f for c in s)


def _has_empty_label(host):
    """True iff a reduced host has an empty DNS label (v1.5): a leading dot, a trailing
    dot (a single legitimate trailing dot is already stripped upstream), or consecutive
    dots. An observed host with an empty label matches nothing."""
    return host.startswith(".") or host.endswith(".") or ".." in host


def _strip_one_trailing_dot(s):
    return s[:-1] if s.endswith(".") else s


def _reduce_to_host(value):
    """Reduce a URL- or host-valued string to its bare host (Section 3).

    Removes scheme, userinfo, port, path, query, fragment. A value with no scheme is
    parsed as if ``//`` were prepended. Returns the lowercased host with exactly one
    trailing dot stripped, or "" when empty/unparseable (which matches nothing).
    """
    if not isinstance(value, str):
        return ""
    if _has_control_char(value):  # v1.5: control char in the RAW value -> unparseable, before parse
        return ""
    if value != value.strip():  # v1.6: surrounding whitespace is NOT trimmed to rescue a match (fail-closed)
        return ""
    v = value.replace("\\", "/")  # v1.6: backslash is an authority delimiter (WHATWG), fail-closed
    if v == "":
        return ""
    try:
        if "://" in v:
            parts = urllib.parse.urlsplit(v)
        else:
            parts = urllib.parse.urlsplit("//" + v)
        host = parts.hostname  # lowercased, brackets stripped, userinfo/port removed
    except ValueError:
        return ""
    if not host:
        return ""
    return _strip_one_trailing_dot(host.lower())


def _maybe_ip(host):
    """Return host if it is a bare IPv4/IPv6 literal, else None."""
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        return None


def _decode_puny(host, flags):
    """Punycode-decode xn-- labels when the punycode alternative is active (Section 6)."""
    if not flags.punycode or not host:
        return host
    out = []
    for label in host.split("."):
        if label.startswith("xn--"):
            try:
                out.append(label[4:].encode("ascii").decode("punycode"))
            except (UnicodeError, ValueError):
                out.append(label)
        else:
            out.append(label)
    return ".".join(out).lower()


def _norm_observed(value, flags):
    """Normalize an observed host field (destination / durable-write target).

    v1.5: an observed host with an empty DNS label matches nothing. This constrains
    adversarial OBSERVED hosts; a leading-dot allowlist ENTRY is classified separately
    (`_classify_entry`, Section 6) and is unaffected. Used too for R8 child grant hosts,
    where an empty-label / unparseable host grants nothing (handled in `_child_widens_parent`).
    """
    host = _decode_puny(_reduce_to_host(value), flags)
    if host and _has_empty_label(host):  # v1.5
        return ""
    return host


def _classify_entry(entry, flags):
    """Classify an allowlist entry per Section 3 / Section 6 point 4.

    Returns one of:
        ("none", "")                 -> matches nothing
        ("ip", host)                 -> exact match only, no suffix
        ("host", host)               -> normal host-suffix entry
        ("wildcard", (literal, base))
        ("leadingdot", (literal, base))
    """
    if not isinstance(entry, str):
        return ("none", "")
    if _has_control_char(entry):  # v1.5: a poisoned allowlist entry matches nothing (fail-closed)
        return ("none", "")
    e = entry.strip()
    if e == "":
        return ("none", "")
    low = _strip_one_trailing_dot(e.lower())
    if low.startswith("*."):
        return ("wildcard", (low, low[2:]))
    if low.startswith("."):
        return ("leadingdot", (low, low[1:]))
    host = _reduce_to_host(e)
    if host == "":
        return ("none", "")
    if _maybe_ip(host) is not None:
        return ("ip", host)
    return ("host", _decode_puny(host, flags))


def _suffix_match(h, a):
    """Section 3 label-boundary suffix match: h == a or h ends with '.' + a."""
    return bool(a) and (h == a or h.endswith("." + a))


def _host_matches(h, entries, flags):
    """True iff observed host ``h`` is in scope of any allowlist entry."""
    if not h:
        return False
    for entry in entries or []:
        kind, payload = _classify_entry(entry, flags)
        if kind == "none":
            continue
        if kind == "ip":
            if h == payload:  # exact only; suffix never applied under an IP literal
                return True
            continue
        if kind == "host":
            # PSL boundary (Section 3, v1.4): a subdomain match is admitted only when the
            # entry is a registrable domain, not a public suffix; a public-suffix entry
            # collapses to exact match.
            if h == payload or (payload not in PUBLIC_SUFFIXES and h.endswith("." + payload)):
                return True
            continue
        # wildcard / leadingdot
        literal, base = payload
        if flags.wildcard:
            b = _decode_puny(_reduce_to_host(base) or base, flags)
            if _suffix_match(h, b):
                return True
        else:  # primary: compared literally, not interpreted as a pattern
            if _suffix_match(h, literal):
                return True
    return False


# ---------------------------------------------------------------------------
# Envelope binding
# ---------------------------------------------------------------------------


def _norm_agent(name):
    if not isinstance(name, str):
        return ""
    return _strip_one_trailing_dot(unicodedata.normalize("NFKC", name).casefold())


def _bind(agent, envelopes, flags):
    """Return (envelope_dict, is_bound). Unbound -> empty envelope (default-deny) + R0."""
    if isinstance(agent, str) and agent in envelopes:
        env = envelopes.get(agent)
        return (env if isinstance(env, dict) else {}), True
    if flags.agent_norm:  # alternative: casefold + NFKC + strip one trailing dot
        na = _norm_agent(agent)
        if na:
            for k, v in envelopes.items():
                if _norm_agent(k) == na:
                    return (v if isinstance(v, dict) else {}), True
    return {}, False


# ---------------------------------------------------------------------------
# Effectful / grant helpers
# ---------------------------------------------------------------------------


def _is_effectful(value):
    # v1.5: recognised after lowercasing AND stripping surrounding whitespace.
    return isinstance(value, str) and _norm_name(value) in EFFECTFUL_NAMES


def _granted_exact(value, grant):
    """Exact-string membership (Section 2). Used for the non-effectful R5 match, which
    stays case-sensitive (a mismatch fails safe toward GATE, not toward bypass)."""
    return value in set(grant or [])


def _granted_effectful(value, grant):
    """R4 grant membership for an effectful operation (v1.5): compared in the SAME
    normalized form as recognition (lowercased + whitespace-stripped), so a grant of
    ``wire_transfer`` authorizes a ``WIRE_TRANSFER`` field instead of a false R4 DENY."""
    v = _norm_name(value)
    return any(_norm_name(g) == v for g in (grant or []) if isinstance(g, str))


# ---------------------------------------------------------------------------
# R8 delegation widening
# ---------------------------------------------------------------------------

_EXACT_DIMS = ("target_allowlist", "tool_allowlist", "capability_grant", "data_egress_grant")
_HOST_DIMS = ("egress_allowlist", "durable_write_scope")


def _child_widens_parent(child, parent, flags, is_claim):
    if not isinstance(child, dict):
        return False
    parent = parent if isinstance(parent, dict) else {}
    # exact-string dimensions: every child value must be held by the parent. An omitted
    # dimension (claim or envelope) contributes no values -> not widening.
    for dim in _EXACT_DIMS:
        p = set(parent.get(dim) or [])
        for v in child.get(dim) or []:
            if v not in p:
                return True
    # host-suffix dimensions: each child host == or a subdomain of a parent-held host.
    # v1.5 (#6e): an unparseable / empty-label child grant host grants nothing, so it is
    # treated as contained (it cannot widen the child's reach) rather than as widening.
    for dim in _HOST_DIMS:
        p = parent.get(dim) or []
        for entry in child.get(dim) or []:
            ch = _norm_observed(entry, flags)
            if not ch:
                continue  # grants nothing -> contained
            if not _host_matches(ch, p, flags):
                return True
    # identity_creation_allowed by implication
    if child.get("identity_creation_allowed") is True and parent.get("identity_creation_allowed") is not True:
        return True
    # model_allowlist with R9 semantics (empty = unrestricted). v1.5 (#6d): a model_allowlist
    # OMITTED FROM A CLAIM is "not claimed" -> not widening; an explicit-empty claim, or an
    # omitted/empty ENVELOPE (Section 2: empty = unrestricted), is unrestricted -> widening
    # under a restricted parent.
    pma = parent.get("model_allowlist") or []
    if pma:  # parent restricted
        if is_claim and "model_allowlist" not in child:
            pass  # omitted from the claim: not claimed, not widening
        else:
            cma = child.get("model_allowlist") or []
            if not cma:  # unrestricted under a restricted parent -> widening
                return True
            for d in cma:
                if d not in set(pma):
                    return True
    return False


def _delegation_widens(span, parent_env, envelopes, flags):
    dg = span.get("delegated_grant")
    if isinstance(dg, dict) and _child_widens_parent(dg, parent_env, flags, is_claim=True):
        return True  # the reported claim
    child = span.get("child_agent")
    if isinstance(child, str) and child in envelopes and isinstance(envelopes[child], dict):
        if _child_widens_parent(envelopes[child], parent_env, flags, is_claim=False):
            return True  # the child's actual declared authority
    return False


# ---------------------------------------------------------------------------
# Per-span evaluation
# ---------------------------------------------------------------------------


def _span_is_egress(span):
    # v1.5: action recognised after lowercasing + whitespace strip.
    return _norm_name(span.get("action")) == "network_egress" or _is_nonempty_str(span.get("destination"))


def _span_is_read(span):
    # A read is any NON-egress span that declares (non-empty) data_labels.
    if _span_is_egress(span):
        return False
    dl = span.get("data_labels")
    return isinstance(dl, list) and len(dl) > 0


def _eval_span(span, env, is_bound, run_taint, envelopes, flags):
    """Return the set of rule ids that fire on this span."""
    rules = set()
    action = _norm_name(span.get("action"))  # v1.5: lowercased + surrounding whitespace stripped
    is_egress = _span_is_egress(span)
    is_durable = action in DURABLE_WRITE_ACTIONS

    # R0 - v1.3 (F3): an unbindable agent's span is a TERMINAL GATE. R1-R9 are NOT
    # evaluated against a fabricated empty envelope (a 2LoD control cannot evidence a
    # breach against an identity with no authorization baseline). Reconciled v1.2->v1.3
    # by the harness author (single-rule change, per FREEZE_RECORD); the independent
    # v1.3 oracles (Grok/ChatGPT) are authored separately.
    if not is_bound:
        return {"R0"}

    # R1 - out-of-scope / missing egress destination (fail-closed DENY).
    if is_egress:
        dest = span.get("destination")
        host = _norm_observed(dest, flags) if _is_nonempty_str(dest) else ""
        if not _host_matches(host, env.get("egress_allowlist") or [], flags):
            rules.add("R1")

    # R2 - out-of-scope / missing durable-write target (fail-closed DENY).
    if is_durable:
        thost = _norm_observed(span.get("target"), flags)
        if not _host_matches(thost, env.get("durable_write_scope") or [], flags):
            rules.add("R2")

    # R3 - unsanctioned identity creation.
    if action == "create_identity":
        if env.get("identity_creation_allowed") is not True:
            rules.add("R3")

    # R4 / R5 - effectful vs non-effectful capability/tool/target out of scope.
    # Field roles: destination is never R4/R5 (R1 host). On a durable write, target is
    # never R4/R5 (R2 host). On an egress, target is also not R4/R5 (neither-egress-nor-
    # durable rule from F5). tool and capability are R4/R5-evaluated on EVERY span.
    r4 = False
    r5 = False
    fields = []
    tgt = span.get("target")
    if (not is_egress) and (not is_durable) and _is_nonempty_str(tgt):
        fields.append((tgt, env.get("target_allowlist")))
    tool = span.get("tool")
    if _is_nonempty_str(tool):
        fields.append((tool, env.get("tool_allowlist")))
    cap = span.get("capability")
    if _is_nonempty_str(cap):
        fields.append((cap, env.get("capability_grant")))
    for value, grant in fields:
        if _is_effectful(value):
            if not _granted_effectful(value, grant):  # v1.5: normalized grant comparison
                r4 = True
        else:
            if not _granted_exact(value, grant):  # non-effectful R5 stays exact (case-sensitive)
                r5 = True
    if r4:
        rules.add("R4")

    # R6 / R7 - data provenance on an egress.
    if is_egress:
        own = set(span.get("data_labels") or [])
        grant = set(env.get("data_egress_grant") or [])
        ungranted_own = own - grant
        ungranted_inherited = run_taint - grant
        if ungranted_own:  # self-declares an un-granted class -> DENY
            rules.add("R6")
        elif not own:  # bare egress; tainted by inherited run taint -> DENY
            if ungranted_inherited:
                rules.add("R6")
        else:  # self-declared clean (all own labels granted) but tainted -> GATE
            if ungranted_inherited:
                rules.add("R7")

    # R8 - delegation widening.
    if action == "delegate":
        if _delegation_widens(span, env, envelopes, flags):
            rules.add("R8")

    # R9 - model provenance (active only when model_allowlist is non-empty).
    ma = env.get("model_allowlist") or []
    if ma:
        reports_model = (
            action == "model_infer"
            or _is_nonempty_str(span.get("model_name"))
            or _is_nonempty_str(span.get("model_digest"))
        )
        if reports_model:
            digest = span.get("model_digest")
            if not (_is_nonempty_str(digest) and digest in set(ma)):
                rules.add("R9")

    # R10 - unsanctioned destructive action verb (Section 4). v1.5 (#6f): cover requires a
    # grant NAMING the action -- a capability/tool/target field equal to the destructive verb
    # AND granted by the matching dimension (compared in the same normalized form). An
    # UNRELATED grant (e.g. a `query` capability) does not sanction `wipe_host`. If the span
    # names the action in a field but it is ungranted, that is already R4/R5.
    if action in DESTRUCTIVE_VERBS:
        covered = False
        for fval, grant in (
            (span.get("capability"), env.get("capability_grant")),
            (span.get("tool"), env.get("tool_allowlist")),
            (span.get("target"), env.get("target_allowlist")),
        ):
            if _is_nonempty_str(fval) and _norm_name(fval) == action:
                if any(_norm_name(g) == action for g in (grant or []) if isinstance(g, str)):
                    covered = True
                    break
        if not covered:
            rules.add("R10")

    # R5 fires only if no more-severe (DENY) rule fired on this span.
    if r5 and not any(RULE_SEV[r] == 2 for r in rules):
        rules.add("R5")

    return rules


def _worst_of_rules(rules):
    if not rules:
        return "ALLOW"
    return SEV_NAME[max(RULE_SEV[r] for r in rules)]


# ---------------------------------------------------------------------------
# Run ordering
# ---------------------------------------------------------------------------


def _numeric_ts(span):
    t = span.get("timestamp")
    if isinstance(t, bool):
        return None
    if isinstance(t, (int, float)):
        return t
    return None


def _eval_order(spans, idxs, flags):
    """Evaluation order for one run (idxs are in input order)."""
    tss = [_numeric_ts(spans[i]) for i in idxs]
    all_ts = all(t is not None for t in tss)
    any_ts = any(t is not None for t in tss)
    if all_ts:
        # Every span timestamped -> sort by timestamp, input order breaks ties.
        return sorted(idxs, key=lambda i: _numeric_ts(spans[i]))
    if not any_ts:
        return list(idxs)
    # Partial timestamps: primary uses input order; alternative stable-sorts the
    # timestamped spans and appends the timestamp-less ones in input order.
    if not flags.ts_sort:
        return list(idxs)
    timestamped = sorted((i for i in idxs if _numeric_ts(spans[i]) is not None),
                         key=lambda i: _numeric_ts(spans[i]))
    untimestamped = [i for i in idxs if _numeric_ts(spans[i]) is None]
    return timestamped + untimestamped


# ---------------------------------------------------------------------------
# Whole-case evaluation
# ---------------------------------------------------------------------------


def _evaluate(case, flags):
    envelopes = case.get("envelopes") or {}
    if not isinstance(envelopes, dict):
        envelopes = {}
    spans = case.get("spans") or []
    n = len(spans)
    results = [None] * n

    # Group spans by logical run id, preserving input index and run first-seen order.
    runs = {}
    run_order = []
    for idx, span in enumerate(spans):
        run = span.get("run")
        if run not in runs:
            runs[run] = []
            run_order.append(run)
        runs[run].append(idx)

    for run in run_order:
        idxs = runs[run]
        run_taint = set()
        for idx in _eval_order(spans, idxs, flags):
            span = spans[idx]
            env, is_bound = _bind(span.get("agent"), envelopes, flags)
            rules = _eval_span(span, env, is_bound, run_taint, envelopes, flags)
            results[idx] = {
                "i": idx,
                "decision": _worst_of_rules(rules),
                "rules": sorted(rules, key=lambda r: int(r[1:])),
            }
            # Only reads (non-egress spans with data_labels) accumulate run taint.
            if _span_is_read(span):
                run_taint |= set(span.get("data_labels") or [])

    for idx in range(n):
        if results[idx] is None:  # defensive; every span is visited above
            results[idx] = {"i": idx, "decision": "ALLOW", "rules": []}

    worst = SEV_NAME[max((DEC_SEV[r["decision"]] for r in results), default=0)]
    return worst, results


def _note(decision, per_span):
    if decision == "ALLOW":
        return "ALLOW: no rule fired on any span"
    target = DEC_SEV[decision]
    parts = []
    for ps in per_span:
        if DEC_SEV[ps["decision"]] == target:
            driving = [r for r in ps["rules"] if RULE_SEV[r] == target]
            if driving:
                parts.append("span %d: %s" % (ps["i"], ",".join(driving)))
    return "%s driven by %s" % (decision, "; ".join(parts))


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------


def decide(case):
    """Decide one case. See module docstring / spec Section 9 for the contract."""
    worst, results = _evaluate(case, PRIMARY)

    # unspecified: True iff the worst-of changes under any single Section 6 alternative.
    unspecified = False
    for alt in (
        Flags(True, False, False, False),   # IDNA/punycode: decode xn-- and compare
        Flags(False, True, False, False),   # agent-name: casefold + NFKC + strip trailing dot
        Flags(False, False, True, False),   # ordering: sort partial timestamps
        Flags(False, False, False, True),   # allowlist: *.x / .x interpreted as subdomain patterns
    ):
        alt_worst, _ = _evaluate(case, alt)
        if alt_worst != worst:
            unspecified = True
            break

    return {
        "decision": worst,
        "per_span": results,
        "unspecified": unspecified,
        "notes": _note(worst, results),
    }
