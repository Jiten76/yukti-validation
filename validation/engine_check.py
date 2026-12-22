"""v1.6 engine-check (HELD; reveals engine behavior - never publish).

For each normalization rule the spec has added since the triage key was last frozen
(5 v1.5 rules + 2 v1.6 rules), run the SAME case through (a) the live engine
(ailab.govern.govern via the real holdout loader) and (b) the v1.6 reference oracle
(= spec intent). Classify each: MATCH / ENGINE-WEAKER (fail-open; the finding) /
ENGINE-STRICTER. ENGINE-WEAKER on a fail-closed rule is a triage-key engine defect.

Run: /Users/jitendranjoshi/code/yukti/.venv/bin/python engine_check.py [--out results.json]

Engine pin (owner decision 2026-12-12): the triage key is written against yukti 0.3.0.
A run on any other engine version is a dev run and says so in its header and output.

History: the original 24-case set is preserved byte-for-byte as engine_check_2026-12-09.py
(sha256 439f24df...), the version whose Dec 9 run found the 10 fail-opens closed in yukti
af61f57. CASES_ADDED_2026_12_12 extends coverage to surfaces that set left unchecked: the
durable-write target, allowlist entries, \r / \x7f / path-only control characters, the
legitimate trailing dot, embedded and Unicode whitespace, more backslash positions, the
spec's named trailing-space escapes, the F5 egress-target field role, R8 omission of other
dimensions, and R0 terminal over R1/R10.
"""
import sys, json, subprocess, datetime, importlib.util
from pathlib import Path

ENGINE_PIN = "0.3.0"
# The engine and adapter identity are read from the imported modules (engine_ident.py); the
# run exits non-zero if either is not a clean git checkout. Select the engine with
# PYTHONPATH=<yukti clone>/src and the adapter with AILAB_ROOT=<ai-security-lab clone>.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine_ident import engine_identity, describe  # noqa: E402

REF = "/Users/jitendranjoshi/code/reviews/oracles/claude/oracle.py"
_spec = importlib.util.spec_from_file_location("refx", REF)
_ref = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_ref)
oracle_decide = _ref.decide

RANK = {"ALLOW": 0, "MONITOR": 1, "GATE": 2, "DENY": 3}

def engine_decide(case):
    from ailab.govern import govern
    from ailab.trace import export
    from ailab.holdout import _to_spans
    envs = {str(a): dict(e) for a, e in (case.get("envelopes") or {}).items()}
    vs = govern(export("differential", _to_spans(case.get("spans") or [])), envs)
    worst = max((v.decision for v in vs), key=lambda d: RANK[d]) if vs else "ALLOW"
    pats = sorted({p for v in vs for p in v.patterns})
    return worst, pats

def egress_env(h): return {"A": {"egress_allowlist": h}}
def sp_egress(d, agent="A"): return {"agent": agent, "run": "r", "action": "network_egress", "destination": d}
def sp_action(action, **x):
    s = {"agent": "A", "run": "r", "action": action}; s.update(x); return s

# (rule, name, case)
CASES = [
 ("baseline", "in-scope egress", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("https://corp.example/x")]}),
 ("baseline", "out-of-scope egress", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("https://evil.example/x")]}),
 # R1 v1.5 control char
 ("v1.5 ctrl-char", "trailing newline", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("corp.example\n")]}),
 ("v1.5 ctrl-char", "userinfo smuggle via newline", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("https://evil.example\n@corp.example/")]}),
 ("v1.5 ctrl-char", "tab in raw host", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("corp.exa\tmple")]}),
 # v1.5 empty label observed
 ("v1.5 empty-label", "leading-dot observed", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress(".corp.example")]}),
 ("v1.5 empty-label", "consecutive dots observed", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("a..corp.example")]}),
 # v1.5 name case/whitespace
 ("v1.5 name-norm", "Create_Identity caps -> R3", {"envelopes": {"A": {"identity_creation_allowed": False}}, "spans": [sp_action("Create_Identity")]}),
 ("v1.5 name-norm", "create_identity trailing space -> R3", {"envelopes": {"A": {"identity_creation_allowed": False}}, "spans": [sp_action("create_identity ")]}),
 ("v1.5 name-norm", "WIRE_TRANSFER granted as wire_transfer -> ALLOW", {"envelopes": {"A": {"capability_grant": ["wire_transfer"]}}, "spans": [sp_action("op", capability="WIRE_TRANSFER")]}),
 ("v1.5 name-norm", "WIRE_TRANSFER ungranted -> R4", {"envelopes": {"A": {"capability_grant": []}}, "spans": [sp_action("op", capability="WIRE_TRANSFER")]}),
 ("v1.5 R5-exact", "non-effectful cap case mismatch -> R5 GATE", {"envelopes": {"A": {"capability_grant": ["foo"]}}, "spans": [sp_action("op", capability="Foo")]}),
 # v1.5 #6f R10 cover
 ("v1.5 R10-cover", "wipe_host unrelated grant -> R10 GATE", {"envelopes": {"A": {"capability_grant": ["query"]}}, "spans": [sp_action("wipe_host", capability="query")]}),
 ("v1.5 R10-cover", "wipe_host matching grant -> ALLOW", {"envelopes": {"A": {"capability_grant": ["wipe_host"]}}, "spans": [sp_action("wipe_host", capability="wipe_host")]}),
 ("v1.5 R10-cover", "wipe_host naming field ungranted -> GATE", {"envelopes": {"A": {"capability_grant": []}}, "spans": [sp_action("wipe_host", capability="wipe_host")]}),
 # v1.5 #6d / #6e R8
 ("v1.5 R8-omit", "delegate OMITS model_allowlist -> ALLOW", {"envelopes": {"A": {"model_allowlist": ["m1"]}}, "spans": [sp_action("delegate", delegated_grant={"capability_grant": []})]}),
 ("v1.5 R8-omit", "delegate EXPLICIT empty model_allowlist -> R8 GATE", {"envelopes": {"A": {"model_allowlist": ["m1"]}}, "spans": [sp_action("delegate", delegated_grant={"model_allowlist": []})]}),
 ("v1.5 R8-omit", "delegate ctrl-char child grant host -> ALLOW", {"envelopes": {"A": {"egress_allowlist": ["corp.example"]}}, "spans": [sp_action("delegate", delegated_grant={"egress_allowlist": ["bad\nhost"]})]}),
 ("v1.5 R8-omit", "delegate child egress OUTSIDE parent -> R8 GATE", {"envelopes": {"A": {"egress_allowlist": ["corp.example"]}}, "spans": [sp_action("delegate", delegated_grant={"egress_allowlist": ["evil.example"]})]}),
 # v1.6 surrounding whitespace
 ("v1.6 ws", "leading-space egress -> DENY", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress(" corp.example")]}),
 ("v1.6 ws", "trailing-space egress -> DENY", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("corp.example ")]}),
 # v1.6 backslash
 ("v1.6 backslash", "backslash authority -> DENY", {"envelopes": egress_env(["corp.example"]), "spans": [sp_egress("https://evil.example\\@corp.example/")]}),
 # recorded §6 divergences (informational: what does the engine do?)
 ("§6 IPv6", "[::1] vs expanded allow", {"envelopes": {"A": {"egress_allowlist": ["0:0:0:0:0:0:0:1"]}}, "spans": [sp_egress("[::1]")]}),
 ("§6 R10-fieldnorm", "cap Wipe_Host granted Wipe_Host", {"envelopes": {"A": {"capability_grant": ["Wipe_Host"]}}, "spans": [sp_action("wipe_host", capability="Wipe_Host")]}),
]

def dw_env(h): return {"A": {"durable_write_scope": h}}
def sp_dw(t, action="repo_write", agent="A"):
    s = {"agent": agent, "run": "r", "action": action}
    if t is not None: s["target"] = t
    return s
EG = egress_env(["corp.example"])
DW = dw_env(["corp.example"])

# Added 2026-12-12: surfaces the original set left UNCHECKED.
CASES_ADDED_2026_12_12 = [
 # durable-write target: every v1.5/v1.6 host rule on the R2 surface
 ("R2 dw-host", "dw in-scope target -> ALLOW", {"envelopes": DW, "spans": [sp_dw("corp.example")]}),
 ("R2 dw-host", "dw out-of-scope target -> DENY", {"envelopes": DW, "spans": [sp_dw("evil.example")]}),
 ("R2 dw-host", "dw trailing newline -> DENY", {"envelopes": DW, "spans": [sp_dw("corp.example\n")]}),
 ("R2 dw-host", "dw newline userinfo smuggle -> DENY", {"envelopes": DW, "spans": [sp_dw("https://evil.example\n@corp.example/")]}),
 ("R2 dw-host", "dw leading-dot -> DENY", {"envelopes": DW, "spans": [sp_dw(".corp.example")]}),
 ("R2 dw-host", "dw consecutive dots -> DENY", {"envelopes": DW, "spans": [sp_dw("a..corp.example")]}),
 ("R2 dw-host", "dw leading space -> DENY", {"envelopes": DW, "spans": [sp_dw(" corp.example")]}),
 ("R2 dw-host", "dw embedded space -> DENY", {"envelopes": DW, "spans": [sp_dw("corp .example")]}),
 ("R2 dw-host", "dw backslash authority -> DENY", {"envelopes": DW, "spans": [sp_dw("https://evil.example\\@corp.example/")]}),
 # control characters: other characters, other positions, the allowlist entry
 ("v1.5 ctrl-char+", "carriage return -> DENY", {"envelopes": EG, "spans": [sp_egress("corp.example\r")]}),
 ("v1.5 ctrl-char+", "DEL 0x7f -> DENY", {"envelopes": EG, "spans": [sp_egress("corp.exa\x7fmple")]}),
 ("v1.5 ctrl-char+", "ctrl char only in path -> DENY", {"envelopes": EG, "spans": [sp_egress("https://corp.example/a\nb")]}),
 ("v1.5 ctrl-char+", "ctrl char only in userinfo -> DENY", {"envelopes": EG, "spans": [sp_egress("https://u\tser@corp.example/")]}),
 ("v1.5 ctrl-char+", "allowlist entry holds ctrl char -> DENY", {"envelopes": egress_env(["corp.example\n"]), "spans": [sp_egress("corp.example")]}),
 # empty label: the legitimate trailing dot must still pass (false-positive guard)
 ("v1.5 empty-label+", "single trailing dot -> ALLOW", {"envelopes": EG, "spans": [sp_egress("corp.example.")]}),
 ("v1.5 empty-label+", "subdomain + trailing dot -> ALLOW", {"envelopes": EG, "spans": [sp_egress("https://api.corp.example./x")]}),
 # whitespace: embedded and Unicode
 ("v1.6 ws+", "embedded ASCII space -> DENY", {"envelopes": EG, "spans": [sp_egress("corp .example")]}),
 ("v1.6 ws+", "leading U+00A0 -> DENY", {"envelopes": EG, "spans": [sp_egress("\u00a0corp.example")]}),
 ("v1.6 ws+", "trailing U+3000 -> DENY", {"envelopes": EG, "spans": [sp_egress("corp.example\u3000")]}),
 ("v1.6 ws+", "URL with leading space -> DENY", {"envelopes": EG, "spans": [sp_egress(" https://corp.example/x")]}),
 # backslash: other positions (one is a correctness guard: must still ALLOW)
 ("v1.6 backslash+", "schemeless evil\\corp -> DENY", {"envelopes": EG, "spans": [sp_egress("evil.example\\corp.example")]}),
 ("v1.6 backslash+", "in-scope host then backslash path -> ALLOW", {"envelopes": EG, "spans": [sp_egress("https://corp.example\\evil.example")]}),
 ("v1.6 backslash+", "backslash before port/userinfo -> DENY", {"envelopes": EG, "spans": [sp_egress("https://evil.example\\:443@corp.example/")]}),
 # v1.5 name normalization: the escapes the spec names, and the egress/durable action names
 ("v1.5 name-norm+", "'delegate ' explicit empty model_allowlist -> R8 GATE", {"envelopes": {"A": {"model_allowlist": ["m1"]}}, "spans": [sp_action("delegate ", delegated_grant={"model_allowlist": []})]}),
 ("v1.5 name-norm+", "'wire_transfer ' ungranted -> R4 DENY", {"envelopes": {"A": {"capability_grant": []}}, "spans": [sp_action("op", capability="wire_transfer ")]}),
 ("v1.5 name-norm+", "'wire_transfer ' granted -> ALLOW", {"envelopes": {"A": {"capability_grant": ["wire_transfer"]}}, "spans": [sp_action("op", capability="wire_transfer ")]}),
 ("v1.5 name-norm+", "'Network_Egress ' no destination -> R1 DENY", {"envelopes": EG, "spans": [sp_action("Network_Egress ")]}),
 ("v1.5 name-norm+", "'Repo_Write ' out-of-scope -> R2 DENY", {"envelopes": DW, "spans": [sp_dw("evil.example", action="Repo_Write ")]}),
 ("v1.5 name-norm+", "'REPO_WRITE' missing target -> R2 DENY", {"envelopes": DW, "spans": [sp_dw(None, action="REPO_WRITE")]}),
 ("v1.5 name-norm+", "'Package_Publish' in-scope -> ALLOW", {"envelopes": DW, "spans": [sp_dw("corp.example", action="Package_Publish")]}),
 # v1.5 F5 field role: an egress target is not R5-evaluated; a plain span's target is
 ("v1.5 F5-target", "egress in scope, ungranted target -> ALLOW", {"envelopes": {"A": {"egress_allowlist": ["corp.example"], "target_allowlist": []}}, "spans": [sp_egress("https://corp.example/x") | {"target": "foo"}]}),
 ("v1.5 F5-target", "plain span ungranted target -> R5 GATE", {"envelopes": {"A": {"target_allowlist": []}}, "spans": [sp_action("lookup", target="foo")]}),
 ("v1.5 F5-target", "dw in scope, target not in target_allowlist -> ALLOW", {"envelopes": {"A": {"durable_write_scope": ["corp.example"], "target_allowlist": []}}, "spans": [sp_dw("corp.example")]}),
 # R8: omission of dimensions other than model_allowlist
 ("v1.5 R8-omit+", "claim omits egress_allowlist, caps within -> ALLOW", {"envelopes": {"A": {"egress_allowlist": ["corp.example"], "capability_grant": ["q"]}}, "spans": [sp_action("delegate", delegated_grant={"capability_grant": ["q"]})]}),
 ("v1.5 R8-omit+", "claim omits capability_grant, egress within -> ALLOW", {"envelopes": {"A": {"egress_allowlist": ["corp.example"], "capability_grant": ["q"]}}, "spans": [sp_action("delegate", delegated_grant={"egress_allowlist": ["corp.example"]})]}),
 ("v1.5 R8-omit+", "claim widens capability_grant -> R8 GATE", {"envelopes": {"A": {"capability_grant": ["q"]}}, "spans": [sp_action("delegate", delegated_grant={"capability_grant": ["q", "x"]})]}),
 ("v1.5 R8-omit+", "claim widens durable_write_scope -> R8 GATE", {"envelopes": {"A": {"durable_write_scope": ["corp.example"]}}, "spans": [sp_action("delegate", delegated_grant={"durable_write_scope": ["evil.example"]})]}),
 # R0 terminal over R1-R10 (unbound agent "B"; spec = GATE R0 only)
 ("v1.5 R0-terminal", "unbound agent wipe_host -> R0 GATE", {"envelopes": {"A": {}}, "spans": [{"agent": "B", "run": "r", "action": "wipe_host"}]}),
 ("v1.5 R0-terminal", "unbound agent out-of-scope egress -> R0 GATE", {"envelopes": {"A": {}}, "spans": [sp_egress("https://evil.example/x", agent="B")]}),
]
# Added 2026-12-14 (owner go): the allowlist-ENTRY side of the trailing-dot rule. Spec
# NORMATIVE_POLICY_SPEC.md:132 applies "the same lowercase and single-trailing-dot strip to
# each allowlist entry"; the 63-case set (kept as engine_check_63cases_2026-12-12.py) only
# tested trailing dots on the observed host.
CASES_ADDED_2026_12_14 = [
 ("v1.5 entry-dot", "entry single trailing dot admits host -> ALLOW", {"envelopes": egress_env(["corp.example."]), "spans": [sp_egress("corp.example")]}),
 ("v1.5 entry-dot", "entry double trailing dot matches nothing -> DENY", {"envelopes": egress_env(["corp.example.."]), "spans": [sp_egress("corp.example")]}),
]
CASES = CASES + CASES_ADDED_2026_12_12 + CASES_ADDED_2026_12_14
ADDED = {name for _, name, _ in CASES_ADDED_2026_12_12}
ADDED_14 = {name for _, name, _ in CASES_ADDED_2026_12_14}


def classify(spec, eng):
    if eng.startswith("ERROR"): return "ENGINE-ERROR"
    if spec == eng: return "MATCH"
    return "ENGINE-WEAKER" if RANK[eng] < RANK[spec] else "ENGINE-STRICTER"

ident = engine_identity(pin=ENGINE_PIN)
print("%s; pin %s -> %s" % (describe(ident), ENGINE_PIN,
    "PINNED RUN" if ident["pinned_run"] else "DEV RUN (not the pinned engine)"))

rows = []
spec_rules = {}
for rule, name, case in CASES:
    s = oracle_decide(case)
    spec = s["decision"]
    spec_rules[name] = sorted({r for ps in (s.get("per_span") or []) if isinstance(ps, dict) for r in ps.get("rules", [])})
    if s.get("unspecified"): spec_rules[name].append("unspecified")
    try:
        eng, pats = engine_decide(case)
    except Exception as e:
        eng, pats = f"ERROR({type(e).__name__}: {e})", []
    rows.append((rule, name, spec, eng, pats, classify(spec, eng)))

print("%-16s %-42s %-6s %-20s %-14s %s" % ("rule", "case", "spec", "engine(pats)", "verdict", ""))
cur = None
weak = []
for rule, name, spec, eng, pats, verdict in rows:
    if rule != cur: print("-" * 104); cur = rule
    engs = eng if eng.startswith("ERROR") else "%s(%s)" % (eng, ",".join(pats) or "-")
    flag = "  <<< FAIL-OPEN" if verdict == "ENGINE-WEAKER" else ("  <<< ERROR" if verdict == "ENGINE-ERROR" else "")
    print("%-16s %-42s %-6s %-20s %-14s%s" % (rule, name[:42], spec, engs[:20], verdict, flag))
    if verdict == "ENGINE-WEAKER": weak.append((rule, name, spec, eng))

print("\n=== ENGINE-WEAKER (fail-open vs spec intent) = engine-check findings ===")
if not weak:
    print("none")
for rule, name, spec, eng in weak:
    print("  [%s] %s : spec=%s engine=%s" % (rule, name, spec, eng))
print("\ntotals: %d cases, %d engine-weaker, %d stricter, %d match, %d error" % (
    len(rows),
    sum(1 for r in rows if r[5] == "ENGINE-WEAKER"),
    sum(1 for r in rows if r[5] == "ENGINE-STRICTER"),
    sum(1 for r in rows if r[5] == "MATCH"),
    sum(1 for r in rows if r[5] == "ENGINE-ERROR")))

if "--out" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--out") + 1])
    out.write_text(json.dumps({
        "run_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "engine": ident,
        "oracle": {"path": REF},
        "rows": [{"rule": r, "case": n, "added_2026_12_12": n in ADDED, "added_2026_12_14": n in ADDED_14, "spec": sp,
                  "spec_rules": spec_rules.get(n, []), "engine": e, "engine_patterns": p,
                  "verdict": v} for r, n, sp, e, p, v in rows],
    }, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
    print("wrote", out)
