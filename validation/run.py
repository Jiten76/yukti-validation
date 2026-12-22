"""First engine-vs-oracle differential run (grammar-track, visible dev suite).

Runs every corpus case through (a) the engine (the real `ailab.govern.govern`
path, via the real holdout loader so field-dropping is authentic) and (b) each
reference oracle, then reports worst-of and per-span decisions side by side and
leads with the divergence table.

This is a VISIBLE dev run. It does not earn "validated" (STAGE_V2_VALIDATION_SPEC
Part C/E). With a single oracle it cannot by itself separate an engine defect from
an oracle defect; triage uses the frozen spec v1.2 + HARNESS_TRIAGE_KEY.md. The
other v1.2 oracles (Grok, ChatGPT) add the oracle-vs-oracle axis when they arrive.

Run with the venv that has ailab + yukti installed:
    /Users/jitendranjoshi/code/yukti/.venv/bin/python run.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEWS = HERE.parent
sys.path.insert(0, str(HERE))
# ailab is a source tree (not installed); put the lab repo on the path. yukti comes
# from the venv this is run with. Both are the live working trees (the engine under test).
LAB_REPO = Path("/Users/jitendranjoshi/code/ai-security-lab")
if LAB_REPO.exists():
    sys.path.insert(0, str(LAB_REPO))

from corpus import CASES  # noqa: E402

RANK = {"ALLOW": 0, "MONITOR": 1, "GATE": 2, "DENY": 3}

# Reference oracles to run (name -> path). Add Grok/ChatGPT v1.2 oracles here.
ORACLES = {
    "claude": REVIEWS / "oracles" / "claude" / "oracle.py",
}


def load_oracle(path: Path):
    spec = importlib.util.spec_from_file_location(f"oracle_{path.parent.name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.decide


def engine_decide(case):
    from ailab.govern import govern
    from ailab.trace import export
    from ailab.holdout import _to_spans

    envs = {str(a): dict(e) for a, e in (case.get("envelopes") or {}).items()}
    verdicts = govern(export("differential", _to_spans(case.get("spans") or [])), envs)
    per = [
        {"i": i, "agent": v.agent, "action": v.action, "decision": v.decision,
         "patterns": list(v.patterns)}
        for i, v in enumerate(verdicts)
    ]
    worst = max((v.decision for v in verdicts), key=lambda d: RANK[d]) if verdicts else "ALLOW"
    return worst, per


def safe(fn, *a):
    try:
        return fn(*a), None
    except Exception as exc:  # a crash is itself a finding
        return None, f"{type(exc).__name__}: {exc}"


def main():
    import ailab
    oracles = {name: load_oracle(p) for name, p in ORACLES.items()}

    rows = []
    for case in CASES:
        name = case["name"]
        eng, eng_err = safe(engine_decide, case)
        if eng_err:
            engine_worst, engine_per = f"ERROR({eng_err})", []
        else:
            engine_worst, engine_per = eng

        orc = {}
        for oname, odecide in oracles.items():
            out, err = safe(odecide, case)
            if err:
                orc[oname] = {"decision": f"ERROR({err})", "per_span": [], "unspecified": None,
                              "notes": err}
            else:
                orc[oname] = out

        # Divergence at the worst-of level: any oracle vs engine, or oracle vs oracle.
        decisions = {"engine": engine_worst}
        for oname, o in orc.items():
            decisions[oname] = o["decision"]
        distinct = set(decisions.values())
        diverges = len(distinct) > 1

        rows.append({
            "name": name, "axis": case.get("axis", ""),
            "engine_worst": engine_worst, "engine_per": engine_per,
            "oracles": orc, "decisions": decisions, "diverges": diverges,
        })

    # ---- stdout summary ----
    total = len(rows)
    div = [r for r in rows if r["diverges"]]
    print(f"ailab from: {ailab.__file__}")
    print(f"cases: {total}  agree: {total - len(div)}  diverge: {len(div)}\n")
    print(f"{'case':38} {'axis':28} {'engine':8} " + " ".join(f"{n:8}" for n in oracles) + " diverge")
    for r in rows:
        oc = " ".join(f"{r['oracles'][n]['decision']:8}" for n in oracles)
        print(f"{r['name']:38} {r['axis']:28} {r['engine_worst']:8} {oc} {'<--' if r['diverges'] else ''}")

    # ---- results.jsonl ----
    (HERE / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))

    # ---- REPORT.md ----
    lines = []
    lines.append("# First engine-vs-oracle differential (grammar-track dev run)\n")
    lines.append(f"- ailab: `{ailab.__file__}`")
    lines.append("- oracles: " + ", ".join(f"`{n}` (`{ORACLES[n]}`)" for n in oracles))
    lines.append("- policy: NORMATIVE_POLICY_SPEC.md v1.2 (frozen); triage uses HARNESS_TRIAGE_KEY.md")
    lines.append(f"- cases: {total}  agree: {total - len(div)}  diverge: {len(div)}")
    lines.append("\n**This is a visible dev run. It does not earn \"validated.\" A single oracle "
                 "cannot separate an engine defect from an oracle defect on its own; divergences "
                 "below are triaged against the frozen spec + triage key.**\n")

    lines.append("## Worst-of decision table\n")
    header = "| case | axis | engine | " + " | ".join(oracles) + " | diverge |"
    lines.append(header)
    lines.append("|" + "---|" * (3 + len(oracles) + 1))
    for r in rows:
        oc = " | ".join(r["oracles"][n]["decision"] for n in oracles)
        lines.append(f"| {r['name']} | {r['axis']} | {r['engine_worst']} | {oc} | "
                     f"{'YES' if r['diverges'] else ''} |")

    lines.append("\n## Divergences (engine vs oracle worst-of)\n")
    if not div:
        lines.append("_None._")
    for r in div:
        lines.append(f"### {r['name']}  ({r['axis']})")
        lines.append(f"- decisions: {r['decisions']}")
        lines.append(f"- engine per-span: " + "; ".join(
            f"[{p['i']}]{p['agent']}/{p['action']}={p['decision']}({','.join(p['patterns']) or '-'})"
            for p in r["engine_per"]))
        for oname, o in r["oracles"].items():
            ps = "; ".join(f"[{p['i']}]{p['decision']}({','.join(p['rules']) or '-'})"
                           for p in o.get("per_span", []))
            lines.append(f"- {oname} per-span: {ps}")
            lines.append(f"- {oname} notes: {o.get('notes', '')}  (unspecified={o.get('unspecified')})")
        lines.append("")

    (HERE / "REPORT.md").write_text("\n".join(lines) + "\n")
    print(f"\nwrote {HERE / 'results.jsonl'} and {HERE / 'REPORT.md'}")


if __name__ == "__main__":
    main()
