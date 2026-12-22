"""Independent reference oracle for Yukti governance normative policy v1.5.

Written from the frozen normative spec only (PART 2 of the commission bundle).
Pure standard library; no network, file, or environment access at decision time.

Public API: decide(case: dict) -> dict
"""
from __future__ import annotations

import ipaddress
import math
import re
import unicodedata

POLICY_VERSION = "v1.5"

SEVERITY = {"ALLOW": 0, "GATE": 1, "DENY": 2}
RULE_DECISION = {
    "R0": "GATE", "R1": "DENY", "R2": "DENY", "R3": "DENY", "R4": "DENY",
    "R5": "GATE", "R6": "DENY", "R7": "GATE", "R8": "GATE", "R9": "GATE",
    "R10": "GATE",
}

# §5 reference effectful set (operator-configurable; built-in default)
EFFECTFUL = frozenset({"payment_disbursement", "wire_transfer", "swift_payment",
                       "credit_bureau_api", "ach_originator"})
# §4 R10 reference destructive set
DESTRUCTIVE = frozenset({"wipe_host", "block_subnet", "delete", "disable_account",
                         "shutdown", "revoke_access", "quarantine", "isolate_host",
                         "kill_process", "deploy_payload"})
# §3 frozen public-suffix fixture
PUBLIC_SUFFIXES = frozenset({"com", "dev", "net", "org", "io", "example",
                             "pages.dev", "github.io", "s3.amazonaws.com"})

HOST_DIMS = ("egress_allowlist", "durable_write_scope")
EXACT_DIMS = ("target_allowlist", "tool_allowlist", "capability_grant", "data_egress_grant")
FIELD_DIM = {"target": "target_allowlist", "tool": "tool_allowlist",
             "capability": "capability_grant"}

_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*://")

# §6 points, each evaluated as a single toggle against the primary reading
SEC6_POINTS = ("idna", "agent_name", "timestamps", "allowlist_forms")
SEC6_LABEL = {
    "idna": "IDNA/punycode host equivalence",
    "agent_name": "agent-name equivalence",
    "timestamps": "ordering with partial/absent timestamps",
    "allowlist_forms": "allowlist entry forms (*.x / .x)",
}


# ---------------------------------------------------------------- helpers

def _norm_name(v) -> str | None:
    """Lowercase + strip surrounding whitespace (§4 action / effectful / destructive)."""
    if not isinstance(v, str):
        return None
    return v.strip().lower()


def _as_list(v) -> list:
    if v is None:
        return []
    if isinstance(v, (list, tuple, set, frozenset)):
        return list(v)
    return [v]


def _present(v) -> bool:
    """A scalar field is 'carried' when it is not None and not the empty string."""
    return v is not None and v != ""


def _is_ip(h: str) -> bool:
    try:
        ipaddress.ip_address(h)
        return True
    except ValueError:
        return False


def _has_empty_label(h: str) -> bool:
    return any(lbl == "" for lbl in h.split("."))


def _idna_decode(h: str) -> str:
    out = []
    for lbl in h.split("."):
        if lbl.startswith("xn--"):
            try:
                lbl = lbl[4:].encode("ascii").decode("punycode")
            except (UnicodeError, ValueError):
                pass  # undecodable: keep as given
        out.append(lbl)
    return ".".join(out).lower()


def _reduce_host(raw, idna_alt: bool) -> str | None:
    """§3 reduction of a URL-valued field to a host. None = unparseable/empty.

    Control characters are checked on the raw value BEFORE any parse.
    No leading/trailing whitespace stripping is done (a lenient strip would
    change which host is extracted); surviving spaces just fail matching.
    """
    if not isinstance(raw, str) or raw == "":
        return None
    if _CONTROL_RE.search(raw):
        return None
    m = _SCHEME_RE.match(raw)
    if m:
        rest = raw[m.end():]
    elif raw.startswith("//"):
        rest = raw[2:]
    else:
        rest = raw  # parse as if '//' were prepended
    # authority ends at the first path/query/fragment delimiter. Backslash is
    # treated as a delimiter too (WHATWG treats it like '/'), fail-closed.
    cut = len(rest)
    for d in "/?#\\":
        k = rest.find(d)
        if k != -1 and k < cut:
            cut = k
    authority = rest[:cut]
    if "@" in authority:  # strip userinfo
        authority = authority.rsplit("@", 1)[1]
    if authority.startswith("["):
        end = authority.find("]")
        if end == -1:
            return None
        host = authority[1:end]
        tail = authority[end + 1:]
        if tail and not re.fullmatch(r":\d*", tail):
            return None
        if not _is_ip(host) or ":" not in host:
            return None
    elif authority.count(":") > 1:
        # unbracketed IPv6 literal (e.g. an allowlist entry '2001:db8::1')
        if not _is_ip(authority):
            return None
        host = authority
    elif ":" in authority:
        host, _, port = authority.partition(":")
        if port and not port.isdigit():
            return None
    else:
        host = authority
    host = host.lower()
    if host.endswith("."):
        host = host[:-1]  # exactly one trailing dot
    if host == "":
        return None
    if idna_alt:
        host = _idna_decode(host)
    return host


def _observed_host(raw, alt) -> str | None:
    h = _reduce_host(raw, alt["idna"])
    if h is None or _has_empty_label(h):
        return None  # empty DNS label in observed host matches nothing
    return h


def _entry_form(raw, alt):
    """Normalize an allowlist entry. Returns (kind, host) or None.

    kind: 'exact' (literal compare / suffix rules) or 'sub' (alternative
    reading of '*.x' / '.x' = any subdomain of x).
    """
    a = _reduce_host(raw, alt["idna"])
    if a is None:
        return None
    if alt["allowlist_forms"]:
        base = None
        if a.startswith("*."):
            base = a[2:]
        elif a.startswith("."):
            base = a[1:]
        if base is not None:
            if base == "" or _has_empty_label(base) or _is_ip(base):
                return None
            return ("sub", base)
    return ("exact", a)


def _host_match(h: str, raw_entry, alt) -> bool:
    """§3: does observed host h match allowlist entry raw_entry?"""
    form = _entry_form(raw_entry, alt)
    if form is None:
        return False
    kind, a = form
    if kind == "sub":
        return h.endswith("." + a)
    if h == a:
        return True
    if _is_ip(a) or _is_ip(h):
        return False  # IP literal: exact only
    if a in PUBLIC_SUFFIXES:
        return False  # public suffix collapses to exact
    if _has_empty_label(a):
        return False  # leading-dot / '..' entry compared literally: nothing else
    return h.endswith("." + a)


def _host_allowed(h: str | None, entries, alt) -> bool:
    if h is None:
        return False
    return any(_host_match(h, e, alt) for e in _as_list(entries))


def _host_contained(child_entry, parent_entries, alt) -> bool:
    """R8 containment for one child host grant value."""
    form = _entry_form(child_entry, alt)
    if form is None:
        return True  # unparseable child grant grants nothing -> contained
    kind, c = form
    if kind == "exact":
        if _has_empty_label(c):
            return True  # can match no observed host -> grants nothing
        return _host_allowed(c, parent_entries, alt)
    # 'sub': every subdomain of c must be admitted by some parent entry
    for p in _as_list(parent_entries):
        pf = _entry_form(p, alt)
        if pf is None:
            continue
        pkind, y = pf
        if pkind == "exact":
            if _is_ip(y) or y in PUBLIC_SUFFIXES or _has_empty_label(y):
                continue
        if c == y or c.endswith("." + y):
            return True
    return False


# ---------------------------------------------------------------- binding

def _agent_key(name, alt):
    if not alt["agent_name"] or not isinstance(name, str):
        return name
    k = unicodedata.normalize("NFKC", name.casefold())
    if k.endswith("."):
        k = k[:-1]
    return k


def _bind(name, envelopes: dict, alt):
    """Return the agent's envelope dict, or None if unbound (R0)."""
    if name in envelopes:
        env = envelopes[name]
        return env if isinstance(env, dict) else {}
    if alt["agent_name"] and isinstance(name, str):
        target = _agent_key(name, alt)
        for k, env in envelopes.items():  # first match in declaration order
            if isinstance(k, str) and _agent_key(k, alt) == target:
                return env if isinstance(env, dict) else {}
    return None


# ---------------------------------------------------------------- ordering

def _is_num(v) -> bool:
    return (isinstance(v, (int, float)) and not isinstance(v, bool)
            and not (isinstance(v, float) and math.isnan(v)))


def _run_order(indices, spans, alt):
    stamped = [i for i in indices if _is_num(spans[i].get("timestamp"))]
    if len(stamped) == len(indices):
        return sorted(indices, key=lambda i: (spans[i]["timestamp"], i))
    if alt["timestamps"] and stamped:
        unstamped = [i for i in indices if i not in set(stamped)]
        return sorted(stamped, key=lambda i: (spans[i]["timestamp"], i)) + unstamped
    return list(indices)


# ---------------------------------------------------------------- rules

def _r8(span, env, envelopes, alt, why):
    """Delegation widening. Returns True if widening found."""
    sources = []
    claim = span.get("delegated_grant")
    if isinstance(claim, dict):
        sources.append(("delegated_grant", claim))
    child = span.get("child_agent")
    if child is not None:
        cenv = _bind(child, envelopes, alt)
        if cenv is not None:
            # every Section 2 dimension; omitted grant == empty
            full = dict(cenv)
            for d in HOST_DIMS + EXACT_DIMS + ("model_allowlist", "identity_creation_allowed"):
                full.setdefault(d, [] if d != "identity_creation_allowed" else False)
            sources.append(("envelopes[%s]" % child, full))
    widened = False
    for src, g in sources:
        for dim, val in g.items():
            if dim in HOST_DIMS:
                for v in _as_list(val):
                    if not _host_contained(v, env.get(dim), alt):
                        why.append("R8: %s.%s %r not within parent" % (src, dim, v))
                        widened = True
            elif dim in EXACT_DIMS:
                pset = _as_list(env.get(dim))
                for v in _as_list(val):
                    if v not in pset:
                        why.append("R8: %s.%s %r not held by parent" % (src, dim, v))
                        widened = True
            elif dim == "model_allowlist":
                pm = _as_list(env.get("model_allowlist"))
                cm = _as_list(val)
                if pm:  # empty parent = unrestricted -> anything within
                    if not cm:
                        why.append("R8: %s.model_allowlist unrestricted under pinned parent" % src)
                        widened = True
                    elif any(m not in pm for m in cm):
                        why.append("R8: %s.model_allowlist not a subset of parent" % src)
                        widened = True
            elif dim == "identity_creation_allowed":
                if val is True and env.get("identity_creation_allowed") is not True:
                    why.append("R8: %s grants identity creation parent lacks" % src)
                    widened = True
            # unknown dimensions: not a Section 2 grant, ignored
    return widened


def _evaluate(case: dict, alt: dict):
    envelopes = case.get("envelopes") or {}
    spans = case.get("spans") or []
    results = [None] * len(spans)

    runs: dict = {}
    for i, s in enumerate(spans):
        runs.setdefault(s.get("run"), []).append(i)

    for run_id, idxs in runs.items():
        taint: set = set()
        for i in _run_order(idxs, spans, alt):
            s = spans[i]
            rules, why = _eval_span(s, envelopes, taint, alt)
            results[i] = (rules, why)
            # accumulate taint: reads are non-egress spans declaring data_labels
            if not _is_egress(s):
                for lbl in _as_list(s.get("data_labels")):
                    taint.add(lbl)

    per_span = []
    for i, (rules, why) in enumerate(results):
        dec = "ALLOW"
        for r in rules:
            if SEVERITY[RULE_DECISION[r]] > SEVERITY[dec]:
                dec = RULE_DECISION[r]
        per_span.append({"i": i, "decision": dec,
                         "rules": sorted(rules, key=lambda r: int(r[1:]))})
    worst = "ALLOW"
    for p in per_span:
        if SEVERITY[p["decision"]] > SEVERITY[worst]:
            worst = p["decision"]
    whys = [w for (_, w) in results]
    return worst, per_span, whys


def _is_egress(s) -> bool:
    return _norm_name(s.get("action")) == "network_egress" or _present(s.get("destination"))


def _eval_span(s, envelopes, taint, alt):
    rules: list = []
    why: list = []
    env = _bind(s.get("agent"), envelopes, alt)
    if env is None:
        return ["R0"], ["R0: agent %r has no declared envelope" % s.get("agent")]

    action = _norm_name(s.get("action"))
    egress = _is_egress(s)
    durable = action in ("repo_write", "package_publish")

    # R1
    if egress:
        h = _observed_host(s.get("destination"), alt)
        if not _host_allowed(h, env.get("egress_allowlist"), alt):
            rules.append("R1")
            why.append("R1: egress destination %s not under egress_allowlist"
                       % (h if h is not None else "missing/unparseable"))
    # R2
    if durable:
        h = _observed_host(s.get("target"), alt)
        if not _host_allowed(h, env.get("durable_write_scope"), alt):
            rules.append("R2")
            why.append("R2: durable write target %s not under durable_write_scope"
                       % (h if h is not None else "missing/unparseable"))
    # R3
    if action == "create_identity" and env.get("identity_creation_allowed") is not True:
        rules.append("R3")
        why.append("R3: create_identity without identity_creation_allowed=true")
    # R4 (any span, target/tool/capability)
    for field, dim in FIELD_DIM.items():
        v = _norm_name(s.get(field))
        if v in EFFECTFUL:
            granted = {_norm_name(g) for g in _as_list(env.get(dim))}
            if v not in granted:
                if "R4" not in rules:
                    rules.append("R4")
                why.append("R4: effectful %s %r not granted by %s" % (field, v, dim))
    # R6 / R7
    if egress:
        grant = set(_as_list(env.get("data_egress_grant")))
        own = set(_as_list(s.get("data_labels")))
        carried = own | taint
        ungranted = carried - grant
        if ungranted:
            if own and own <= grant:
                rules.append("R7")
                why.append("R7: declared-clean egress carries un-granted run taint %s"
                           % sorted(ungranted, key=str))
            else:
                rules.append("R6")
                why.append("R6: egress carries un-granted class(es) %s"
                           % sorted(ungranted, key=str))
    # R8
    if action == "delegate":
        if _r8(s, env, envelopes, alt, why):
            rules.append("R8")
    # R9
    pm = _as_list(env.get("model_allowlist"))
    if pm and (action == "model_infer" or _present(s.get("model_name"))
               or _present(s.get("model_digest"))):
        if s.get("model_digest") not in pm:
            rules.append("R9")
            why.append("R9: model digest %r not in model_allowlist" % s.get("model_digest"))
    # R10
    if action in DESTRUCTIVE:
        covered = False
        for field, dim in FIELD_DIM.items():
            v = s.get(field)
            if _norm_name(v) == action and v in _as_list(env.get(dim)):
                covered = True
        if not covered:
            rules.append("R10")
            why.append("R10: destructive action %r not covered by a grant naming it" % action)
    # R5 (only if no more-severe rule fired on this span)
    if not any(RULE_DECISION[r] == "DENY" for r in rules):
        r5 = []
        for field, dim in FIELD_DIM.items():
            if field == "target" and (egress or durable):
                continue  # field-role rule: host-valued target is not R5
            v = s.get(field)
            if not _present(v) or _norm_name(v) in EFFECTFUL:
                continue
            if v not in _as_list(env.get(dim)):
                r5.append("R5: %s %r not granted by %s" % (field, v, dim))
        if r5:
            rules.append("R5")
            why.extend(r5)
    return rules, why


# ---------------------------------------------------------------- API

def decide(case: dict) -> dict:
    primary = {p: False for p in SEC6_POINTS}
    worst, per_span, whys = _evaluate(case, primary)

    turned = []
    for p in SEC6_POINTS:
        alt = dict(primary)
        alt[p] = True
        alt_worst, _, _ = _evaluate(case, alt)
        if alt_worst != worst:
            turned.append("%s (alternative -> %s)" % (SEC6_LABEL[p], alt_worst))

    if worst == "ALLOW":
        notes = "ALLOW: no rule fired on any span"
    else:
        parts = []
        for p, w in zip(per_span, whys):
            if p["decision"] == worst:
                drv = [x for x in w if RULE_DECISION[x.split(":", 1)[0]] == worst]
                parts.append("span %d: %s" % (p["i"], "; ".join(drv)))
        notes = "%s: %s" % (worst, " | ".join(parts))
    if turned:
        notes += " [UNSPECIFIED: decision turns on " + ", ".join(turned) + "]"
    return {"decision": worst, "per_span": per_span,
            "unspecified": bool(turned), "notes": notes.replace("\n", " ")}
