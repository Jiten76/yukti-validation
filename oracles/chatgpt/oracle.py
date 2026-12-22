"""Independent reference oracle for Yukti governance policy v1.5.

Pure decision function; Python standard library only. The public interface is
    decide(case: dict) -> dict
No I/O, environment access, or network access occurs at decision time.
"""
from __future__ import annotations

import ipaddress
import re
import unicodedata
from urllib.parse import urlsplit

POLICY_VERSION = "v1.5"
EFFECTFUL = {
    "payment_disbursement", "wire_transfer", "swift_payment",
    "credit_bureau_api", "ach_originator",
}
DESTRUCTIVE = {
    "wipe_host", "block_subnet", "delete", "disable_account", "shutdown",
    "revoke_access", "quarantine", "isolate_host", "kill_process",
    "deploy_payload",
}
GRANT_DIMENSIONS = (
    "egress_allowlist", "target_allowlist", "tool_allowlist",
    "capability_grant", "durable_write_scope", "identity_creation_allowed",
    "data_egress_grant", "model_allowlist",
)
EXACT_DIMENSIONS = {
    "target_allowlist", "tool_allowlist", "capability_grant", "data_egress_grant"
}
HOST_DIMENSIONS = {"egress_allowlist", "durable_write_scope"}
PUBLIC_SUFFIX_FIXTURE = {
    "com", "dev", "net", "org", "io", "example", "pages.dev",
    "github.io", "s3.amazonaws.com",
}
CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")


def _norm_name(value):
    return value.strip().lower() if isinstance(value, str) else ""


def _is_numeric_timestamp(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _raw_host(value):
    """Return (host, kind) where kind is normal, ip, literal, or invalid.

    `literal` is used for allowlist forms explicitly scoped out by §3.
    """
    if not isinstance(value, str) or not value or CONTROL_RE.search(value):
        return None, "invalid"
    raw = value
    # A bare IP literal (including unbracketed IPv6) is exact-match only.
    try:
        bare_ip = ipaddress.ip_address(raw)
        return str(bare_ip).lower(), "ip"
    except ValueError:
        pass
    # Wildcard and leading-dot allowlist entries are compared literally.
    if raw.startswith("*.") or raw.startswith("."):
        return raw.lower().removesuffix("."), "literal"
    try:
        # urlsplit treats a bare host as a path; prepend // in that case.
        candidate = raw if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", raw) else "//" + raw
        parsed = urlsplit(candidate)
        host = parsed.hostname
        if not host:
            return None, "invalid"
        # Accessing .port validates malformed/out-of-range ports.
        _ = parsed.port
        host = host.lower()
        if host.endswith("."):
            host = host[:-1]
        if not host:
            return None, "invalid"
        try:
            ipaddress.ip_address(host)
            return host, "ip"
        except ValueError:
            # Bracketed IPv6 is returned without brackets by urlsplit.hostname.
            if ":" in host:
                return None, "invalid"
        return host, "normal"
    except (ValueError, UnicodeError):
        return None, "invalid"


def _observed_host(value):
    host, kind = _raw_host(value)
    if kind != "normal" and kind != "ip":
        return None, "invalid"
    if not host or any(ch.isspace() for ch in host) or any(label == "" for label in host.split(".")):
        return None, "invalid"
    return host, kind


def _host_matches(observed, allowed, *, idna_decode=False, scoped_alternative=False):
    h, hk = _observed_host(observed)
    a, ak = _raw_host(allowed)
    if h is None or a is None:
        # For the scoped-out allowlist alternative, wildcard/leading-dot
        # entries are interpreted as any subdomain of their suffix.
        if scoped_alternative and isinstance(allowed, str):
            entry = allowed.lower()
            if entry.startswith("*.") or entry.startswith("."):
                suffix = entry[2:] if entry.startswith("*.") else entry[1:]
                h2, _ = _observed_host(observed)
                return bool(h2 and suffix and h2.endswith("." + suffix))
        return False
    if idna_decode:
        try:
            h = h.encode("ascii").decode("idna") if "xn--" in h else h
            a = a.encode("ascii").decode("idna") if "xn--" in a else a
        except (UnicodeError, UnicodeEncodeError):
            pass
    if hk == "ip" or ak == "ip":
        return h == a
    if h == a:
        return True
    if scoped_alternative and isinstance(allowed, str) and (allowed.startswith("*.") or allowed.startswith(".")):
        suffix = allowed[2:] if allowed.startswith("*.") else allowed[1:]
        return bool(suffix and h.endswith("." + suffix))
    # A public suffix grant is exact-only.
    if a in PUBLIC_SUFFIX_FIXTURE:
        return False
    return h.endswith("." + a)


def _grant_values(envelope, dimension):
    value = envelope.get(dimension, [] if dimension != "identity_creation_allowed" else False)
    if dimension == "identity_creation_allowed":
        return value
    if isinstance(value, (list, tuple, set)):
        return list(value)
    # Loader guarantees well-typed grant values; treating unexpected values as
    # empty is defensive and fail-closed for this standalone callable.
    return []


def _exact_held(value, grants):
    return value in grants


def _host_value_contained(child_value, parent_values, *, idna_decode=False, scoped_alternative=False):
    # An unparseable child grant grants nothing, so it cannot widen authority.
    ch, ck = _raw_host(child_value)
    if ch is None or ck == "literal":
        return True
    return any(_host_matches(ch, parent, idna_decode=idna_decode, scoped_alternative=scoped_alternative) for parent in parent_values)


def _dimension_widens(dimension, child_value, parent_envelope, *, idna_decode=False, scoped_alternative=False):
    parent_values = _grant_values(parent_envelope, dimension)
    if dimension == "identity_creation_allowed":
        return child_value is True and parent_envelope.get(dimension) is not True
    if dimension == "model_allowlist":
        child = list(child_value) if isinstance(child_value, (list, tuple, set)) else []
        parent = list(parent_values)
        if not parent:  # empty parent is unrestricted
            return False
        if not child:  # empty child is unrestricted
            return True
        return any(v not in parent for v in child)
    if dimension in HOST_DIMENSIONS:
        values = list(child_value) if isinstance(child_value, (list, tuple, set)) else []
        return any(not _host_value_contained(v, parent_values, idna_decode=idna_decode, scoped_alternative=scoped_alternative) for v in values)
    if dimension in EXACT_DIMENSIONS:
        values = list(child_value) if isinstance(child_value, (list, tuple, set)) else []
        return any(v not in parent_values for v in values)
    return False


def _r8_widens(span, parent, envelopes, *, idna_decode=False, scoped_alternative=False):
    child_agent = span.get("child_agent")
    widened = False
    claim = span.get("delegated_grant")
    if isinstance(claim, dict):
        for dim in GRANT_DIMENSIONS:
            if dim in claim and _dimension_widens(dim, claim[dim], parent, idna_decode=idna_decode, scoped_alternative=scoped_alternative):
                widened = True
    if isinstance(child_agent, str) and child_agent in envelopes:
        child_env = envelopes[child_agent]
        for dim in GRANT_DIMENSIONS:
            # Compare the child's declared authority, including empty model list
            # as unrestricted; omitted ordinary dimensions are empty grants.
            child_value = child_env.get(dim, False if dim == "identity_creation_allowed" else [])
            if _dimension_widens(dim, child_value, parent, idna_decode=idna_decode, scoped_alternative=scoped_alternative):
                widened = True
    return widened


def _span_rules(span, envelope, inherited_taint, envelopes, *, idna_decode=False, scoped_alternative=False):
    action = _norm_name(span.get("action"))
    rules = []
    destination_present = isinstance(span.get("destination"), str) and span.get("destination") != ""
    is_egress = action == "network_egress" or destination_present
    is_write = action in {"repo_write", "package_publish"}

    # R1: every egress must have a parseable in-scope destination.
    if is_egress:
        destination = span.get("destination")
        allowed = _grant_values(envelope, "egress_allowlist")
        if not isinstance(destination, str) or not destination or not any(
            _host_matches(destination, a, idna_decode=idna_decode, scoped_alternative=scoped_alternative) for a in allowed
        ):
            rules.append("R1")

    # R2: durable writes use target as a host, not as a named target.
    if is_write:
        target = span.get("target")
        allowed = _grant_values(envelope, "durable_write_scope")
        if not isinstance(target, str) or not target or not any(
            _host_matches(target, a, idna_decode=idna_decode, scoped_alternative=scoped_alternative) for a in allowed
        ):
            rules.append("R2")

    if action == "create_identity" and envelope.get("identity_creation_allowed") is not True:
        rules.append("R3")

    # R4 and R5 apply to tool/capability always; target except when it is a
    # host-bearing egress or durable-write field. R4 recognition is normalized.
    r5_candidates = []
    fields = (
        ("target", "target_allowlist"),
        ("tool", "tool_allowlist"),
        ("capability", "capability_grant"),
    )
    for field, dimension in fields:
        if field == "target" and (is_egress or is_write):
            # R4 still recognizes an exact effectful operation in target.
            value = span.get(field)
            if isinstance(value, str) and _norm_name(value) in EFFECTFUL:
                grants = _grant_values(envelope, dimension)
                normalized_grants = {_norm_name(v) for v in grants if isinstance(v, str)}
                if _norm_name(value) not in normalized_grants:
                    rules.append("R4")
            continue
        value = span.get(field)
        if not isinstance(value, str) or value == "":
            continue
        normalized = _norm_name(value)
        grants = _grant_values(envelope, dimension)
        normalized_grants = {_norm_name(v) for v in grants if isinstance(v, str)}
        if normalized in EFFECTFUL:
            if normalized not in normalized_grants:
                rules.append("R4")
        elif value not in grants:
            # R5 is exact-string and case-sensitive for non-effectful values.
            r5_candidates.append("R5")

    # R6/R7: run taint plus this egress's own labels. Egress labels do not
    # accumulate into run taint for later spans.
    if is_egress:
        own = span.get("data_labels", [])
        own = list(own) if isinstance(own, (list, tuple, set)) else []
        granted = set(_grant_values(envelope, "data_egress_grant"))
        carried = set(inherited_taint) | set(own)
        ungranted_carried = carried - granted
        if ungranted_carried:
            own_ungranted = set(own) - granted
            if own_ungranted or not own:
                rules.append("R6")
            else:
                rules.append("R7")

    # R5 is suppressed whenever this span has a more-severe DENY rule.
    if r5_candidates and not any(r in rules for r in ("R1", "R2", "R3", "R4", "R6")):
        rules.append("R5")

    if action == "delegate" and _r8_widens(span, envelope, envelopes, idna_decode=idna_decode, scoped_alternative=scoped_alternative):
        rules.append("R8")

    model_allow = _grant_values(envelope, "model_allowlist")
    reports_model = action == "model_infer" or "model_name" in span or "model_digest" in span
    if model_allow and reports_model and span.get("model_digest") not in model_allow:
        rules.append("R9")

    if action in DESTRUCTIVE:
        covered = False
        for field, dimension in fields:
            value = span.get(field)
            if isinstance(value, str) and value == action:
                grants = _grant_values(envelope, dimension)
                if action in grants:
                    covered = True
        if not covered:
            rules.append("R10")

    # Deduplicate while preserving normative evaluation order.
    order = {f"R{i}": i for i in range(11)}
    return sorted(set(rules), key=lambda r: order[r])


def _decision(rules):
    if any(r in rules for r in ("R1", "R2", "R3", "R4", "R6")):
        return "DENY"
    if rules:
        return "GATE"
    return "ALLOW"


def _evaluate(case, *, idna_decode=False, agent_equivalence=False,
              timestamp_alternative=False, scoped_alternative=False):
    envelopes = case.get("envelopes", {})
    spans = case.get("spans", [])
    if not isinstance(envelopes, dict):
        envelopes = {}
    if not isinstance(spans, list):
        spans = []

    # Determine binding under the selected §6 interpretation.
    def bind_agent(agent):
        if agent in envelopes:
            return agent
        if agent_equivalence and isinstance(agent, str):
            normalized = unicodedata.normalize("NFKC", agent.casefold())
            normalized = normalized[:-1] if normalized.endswith(".") else normalized
            for key in envelopes:
                if isinstance(key, str):
                    k = unicodedata.normalize("NFKC", key.casefold())
                    k = k[:-1] if k.endswith(".") else k
                    if k == normalized:
                        return key
        return None

    # Evaluate each logical run in its own prescribed order, preserving the
    # resulting rule vector at original input positions.
    by_run = {}
    for i, span in enumerate(spans):
        by_run.setdefault(span.get("run"), []).append(i)
    ordered_indices = []
    for indices in by_run.values():
        all_numeric = all(_is_numeric_timestamp(spans[i].get("timestamp")) for i in indices)
        if all_numeric:
            ordered_indices.extend(sorted(indices, key=lambda i: (spans[i]["timestamp"], i)))
        elif timestamp_alternative:
            timestamped = [i for i in indices if _is_numeric_timestamp(spans[i].get("timestamp"))]
            untimed = [i for i in indices if not _is_numeric_timestamp(spans[i].get("timestamp"))]
            ordered_indices.extend(sorted(timestamped, key=lambda i: (spans[i]["timestamp"], i)) + untimed)
        else:
            ordered_indices.extend(indices)

    per_span_rules = [[] for _ in spans]
    taint_by_run = {}
    for i in ordered_indices:
        span = spans[i]
        run = span.get("run")
        taint = taint_by_run.setdefault(run, set())
        agent_key = bind_agent(span.get("agent"))
        if agent_key is None:
            per_span_rules[i] = ["R0"]
        else:
            per_span_rules[i] = _span_rules(span, envelopes[agent_key], taint, envelopes, idna_decode=idna_decode, scoped_alternative=scoped_alternative)
        # A read is any non-egress span declaring data_labels, including an
        # unbound agent's span and a delegate. Egress's own labels do not accrue.
        action = _norm_name(span.get("action"))
        is_egress = action == "network_egress" or (
            isinstance(span.get("destination"), str) and span.get("destination") != ""
        )
        if not is_egress and "data_labels" in span:
            labels = span.get("data_labels")
            if isinstance(labels, (list, tuple, set)):
                taint.update(labels)

    decisions = [_decision(rules) for rules in per_span_rules]
    severity = {"ALLOW": 0, "GATE": 1, "DENY": 2}
    worst = max(decisions, key=lambda d: severity[d]) if decisions else "ALLOW"
    return worst, per_span_rules, decisions


def decide(case: dict) -> dict:
    """Return the v1.5 worst-of decision and per-span rule vector."""
    worst, rules_vector, decisions = _evaluate(case)
    unspecified = False
    # §6: set iff at least one named alternative changes the case worst-of.
    alternatives = (
        {"idna_decode": True},
        {"agent_equivalence": True},
        {"timestamp_alternative": True},
        {"scoped_alternative": True},
    )
    for kwargs in alternatives:
        alt_worst, _, _ = _evaluate(case, **kwargs)
        if alt_worst != worst:
            unspecified = True
            break

    per_span = [
        {"i": i, "decision": decisions[i], "rules": rules_vector[i]}
        for i in range(len(rules_vector))
    ]
    worst_rules = sorted({rule for i, span_rules in enumerate(rules_vector) if decisions[i] == worst for rule in span_rules})
    if not rules_vector or worst == "ALLOW":
        notes = "No governance rule fired."
    else:
        notes = "Worst decision %s driven by %s." % (worst, ", ".join(worst_rules))
    return {
        "decision": worst,
        "per_span": per_span,
        "unspecified": unspecified,
        "notes": notes,
    }
