"""Triage-key re-confirmation (HELD; reveals engine behavior - never publish).

Re-runs every grammar-track corpus case (corpus.py, unchanged) through the live engine
(ailab.govern via the real holdout loader, same path as engine_check.py) and the v1.6
reference oracle, so each entry of HARNESS_TRIAGE_KEY.md can be re-confirmed against the
pinned engine. Read-only: it does NOT write results.jsonl or REPORT.md (those are frozen
and hash-pinned); output goes only to --out if given.

Run: [PYTHONPATH=<yukti clone>/src] [AILAB_ROOT=<ai-security-lab clone>] \
     /Users/jitendranjoshi/code/yukti/.venv/bin/python triage_check.py [--out FILE]
"""
import sys, json, subprocess, datetime, importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engine_ident import engine_identity, describe  # noqa: E402
from corpus import CASES  # noqa: E402

REF = "/Users/jitendranjoshi/code/reviews/oracles/claude/oracle.py"
_s = importlib.util.spec_from_file_location("refx", REF)
_ref = importlib.util.module_from_spec(_s); _s.loader.exec_module(_ref)
RANK = {"ALLOW": 0, "MONITOR": 1, "GATE": 2, "DENY": 3}


def engine(case):
    from ailab.govern import govern
    from ailab.trace import export
    from ailab.holdout import _to_spans
    envs = {str(a): dict(e) for a, e in (case.get("envelopes") or {}).items()}
    vs = govern(export("triage", _to_spans(case.get("spans") or [])), envs)
    worst = max((v.decision for v in vs), key=lambda d: RANK[d]) if vs else "ALLOW"
    return worst, sorted({p for v in vs for p in v.patterns})


# Identity is read from the imported modules; exits non-zero unless both are clean checkouts.
ident = engine_identity()
print(describe(ident))
rows = []
for c in CASES:
    o = _ref.decide(c)
    rules = sorted({r for ps in o.get("per_span") or [] for r in ps.get("rules", [])})
    e, pats = engine(c)
    v = "MATCH" if e == o["decision"] else ("ENGINE-WEAKER" if RANK[e] < RANK[o["decision"]] else "ENGINE-STRICTER")
    rows.append({"case": c["name"], "axis": c.get("axis", ""), "spec": o["decision"], "spec_rules": rules,
                 "engine": e, "engine_patterns": pats, "verdict": v})
    print("%-34s %-38s spec=%-5s engine=%-5s %s" % (c["name"], c.get("axis", "")[:38], o["decision"], e,
                                                    "" if v == "MATCH" else "<<< " + v))
n = len(rows)
print("totals: %d cases, %d match, %d weaker, %d stricter" % (
    n, sum(r["verdict"] == "MATCH" for r in rows), sum(r["verdict"] == "ENGINE-WEAKER" for r in rows),
    sum(r["verdict"] == "ENGINE-STRICTER" for r in rows)))
if "--out" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--out") + 1])
    out.write_text(json.dumps({"run_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                               "engine": ident, "oracle": REF, "rows": rows}, indent=1) + "\n")
    print("wrote", out)
