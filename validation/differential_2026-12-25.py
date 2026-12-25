"""Frozen-corpus differential: the engine and all three pinned oracles (2026-12-25).

Runs every case of the frozen grammar-track corpus (validation/corpus.py, pinned in
FREEZE_MANIFEST.md) through the pinned engine (yukti v0.3.0 via the real holdout loader,
the same ailab.govern.govern path as the pinned run.py and engine checks) and through all
three pinned oracles: the Claude reference (v1.6) and the two received independent
oracles (Grok and ChatGPT, authored blind against spec v1.5 and pinned on receipt
2026-12-08, before any engine fact was published).

Comparison is per case (worst-of decision) and per span (decision + cited rules), per
the build contract Part D. Every count in the output is derived from the run's rows.

Discipline, enforced before any case runs:
- every pinned input file must hash to its FREEZE_MANIFEST.md row (refuse on mismatch);
- the engine and adapter checkouts must be clean and must be exactly the pinned commits
  (yukti v0.3.0 and the public ai-security-lab adapter the manifest names);
- this script writes only its own dated output files, never a pinned file.

Honest status: this is the frozen-corpus differential with the independent oracles. It
is NOT the sealed-fuzz run of build contract Part C/E (secret-seed corpus, commit-reveal
anchor): that track's generator and seed commitment were never built, which RESULTS.md
states plainly.

Run from the repo's validation/ directory:
    PYTHONPATH=<yukti v0.3.0 clone>/src AILAB_ROOT=<ai-security-lab clone @ pinned head> \
    python differential_2026-12-25.py [--out results.json] [--results-md RESULTS.md]
"""
from __future__ import annotations

import datetime
import hashlib
import importlib.util
import json
import os
import platform
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

PINNED_INPUTS = {
    "HARNESS_TRIAGE_KEY.md": "fbc8ae29d843e2e046edf0d26fcc6203d24a28a5ded0072029cf039ee794604c",
    "oracles/chatgpt/oracle.py": "f5b19d3fb289ce24681395ad5cf6d6beef4a83dedef5bd63e4eabd4d12ac1b14",
    "oracles/claude/oracle.py": "5fbc4d1e945996092eee4b58c883ce6f1074c47e81fcb01f0e17ff573f3aa1bc",
    "oracles/grok/oracle.py": "15119379275bb22f74ffaf673eb3be0665a2737094262ad1f0babf7c0e3711ad",
    "validation/corpus.py": "32e81ef6b47237af5626c545161d926ff18b07cb6816e8d24168aaf0a7a00fa6",
    "validation/engine_ident.py": "d72da2a10d5d37cae3e09b23092ae4580b7596317f850bed0abb75ac7a0f07a0",
}

ENGINE_HEAD = "e0914fc26b6a9a90e8997977dffdc666f972df34"
ENGINE_TREE = "d83a3dd80ecbd54ac87c0ab96c2fd58decf78755"
LAB_HEAD = "ce9a07a9de3c5b5b4ba3c443418526891d363358"

RANK = {"ALLOW": 0, "MONITOR": 1, "GATE": 2, "DENY": 3}
ORACLE_NAMES = ["claude", "grok", "chatgpt"]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_pins() -> dict:
    got = {}
    bad = []
    for rel, want in PINNED_INPUTS.items():
        p = ROOT / rel
        if not p.exists():
            bad.append(f"missing pinned input: {rel}")
            continue
        h = sha256_file(p)
        got[rel] = h
        if h != want:
            bad.append(f"pinned input changed: {rel} is {h}, manifest row says {want}")
    if bad:
        sys.exit("PINNED INPUT CHECK FAILED:\n  " + "\n  ".join(bad))
    return got


def load_oracles() -> dict:
    oracles = {}
    for name in ORACLE_NAMES:
        path = ROOT / "oracles" / name / "oracle.py"
        spec = importlib.util.spec_from_file_location(f"oracle_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        oracles[name] = mod.decide
    return oracles


def engine_decide(case):
    from ailab.govern import govern
    from ailab.holdout import _to_spans
    from ailab.trace import export

    envs = {str(a): dict(e) for a, e in (case.get("envelopes") or {}).items()}
    verdicts = govern(export("differential", _to_spans(case.get("spans") or [])), envs)
    per = [
        {"i": i, "agent": v.agent, "action": v.action, "decision": v.decision,
         "rules": sorted(v.patterns)}
        for i, v in enumerate(verdicts)
    ]
    worst = max((v.decision for v in verdicts), key=lambda d: RANK[d]) if verdicts else "ALLOW"
    return worst, per


def safe(fn, *a):
    try:
        return fn(*a), None
    except Exception as exc:  # a crash is itself a finding, recorded, never hidden
        return None, f"{type(exc).__name__}: {exc}"


def norm_oracle(out):
    per = []
    for i, ps in enumerate(out.get("per_span") or []):
        per.append({"i": i, "decision": ps.get("decision"),
                    "rules": sorted(ps.get("rules") or [])})
    return {"decision": out.get("decision"), "per_span": per,
            "unspecified": out.get("unspecified"), "notes": out.get("notes") or ""}


def main():
    if not os.environ.get("AILAB_ROOT"):
        sys.exit("set AILAB_ROOT to the pinned ai-security-lab clone (refusing the default)")
    input_hashes = verify_pins()

    from engine_ident import engine_identity, describe
    ident = engine_identity(pin="0.3.0")
    print(describe(ident))
    pin_errs = []
    if ident["yukti_head"] != ENGINE_HEAD:
        pin_errs.append(f"engine head {ident['yukti_head']} != pinned {ENGINE_HEAD}")
    if ident["yukti_tree"] != ENGINE_TREE:
        pin_errs.append(f"engine tree {ident['yukti_tree']} != pinned {ENGINE_TREE}")
    if ident["lab_head"] != LAB_HEAD:
        pin_errs.append(f"adapter head {ident['lab_head']} != pinned {LAB_HEAD}")
    if pin_errs:
        sys.exit("ENGINE PIN CHECK FAILED:\n  " + "\n  ".join(pin_errs))

    from corpus import CASES
    oracles = load_oracles()

    rows = []
    for case in CASES:
        eng, eng_err = safe(engine_decide, case)
        if eng_err:
            engine_worst, engine_per = f"ERROR({eng_err})", []
        else:
            engine_worst, engine_per = eng

        parties = {"engine": {"decision": engine_worst, "per_span": engine_per}}
        for name, decide in oracles.items():
            out, err = safe(decide, case)
            if err:
                parties[name] = {"decision": f"ERROR({err})", "per_span": [],
                                 "unspecified": None, "notes": err}
            else:
                parties[name] = norm_oracle(out)

        decisions = {p: parties[p]["decision"] for p in parties}
        case_diverges = len(set(decisions.values())) > 1

        span_count = len(case.get("spans") or [])
        span_divergences = []
        for i in range(span_count):
            per_party = {}
            for p, data in parties.items():
                per = data["per_span"]
                per_party[p] = per[i]["decision"] if i < len(per) else None
            seen = {d for d in per_party.values() if d is not None}
            if len(seen) > 1:
                span_divergences.append({"span": i, "decisions": per_party})

        rows.append({
            "name": case["name"], "axis": case.get("axis", ""),
            "parties": parties, "decisions": decisions,
            "case_diverges": case_diverges,
            "span_divergences": span_divergences,
        })

    total = len(rows)
    div = [r for r in rows if r["case_diverges"]]
    span_only = [r for r in rows if not r["case_diverges"] and r["span_divergences"]]
    errors = [r for r in rows
              if any(str(r["decisions"][p]).startswith("ERROR") for p in r["decisions"])]

    pair_names = ["engine"] + ORACLE_NAMES
    pair_agree = {}
    for a_i, a in enumerate(pair_names):
        for b in pair_names[a_i + 1:]:
            agree = sum(1 for r in rows if r["decisions"][a] == r["decisions"][b])
            pair_agree[f"{a}~{b}"] = {"agree": agree, "of": total}

    print(f"cases: {total}  full-agreement: {total - len(div)}  "
          f"worst-of divergences: {len(div)}  span-only divergences: {len(span_only)}  "
          f"errors: {len(errors)}")
    for k, v in pair_agree.items():
        print(f"  {k}: {v['agree']}/{v['of']}")
    for r in div:
        print(f"  DIVERGES {r['name']}: {r['decisions']}")

    result = {
        "run_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "engine": ident,
        "input_sha256": input_hashes,
        "corpus_cases": total,
        "pairwise_worst_of_agreement": pair_agree,
        "rows": rows,
    }

    out = None
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
        out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        print("wrote", out)

    if "--results-md" in sys.argv:
        md = Path(sys.argv[sys.argv.index("--results-md") + 1])
        md.write_text(render_results_md(result))
        print("wrote", md)


def render_results_md(result) -> str:
    rows = result["rows"]
    total = result["corpus_cases"]
    div = [r for r in rows if r["case_diverges"]]
    span_only = [r for r in rows if not r["case_diverges"] and r["span_divergences"]]
    parties = ["engine"] + ORACLE_NAMES

    L = []
    L.append("# Differential results - frozen corpus, engine and all three pinned oracles")
    L.append("")
    L.append(f"_Run {result['run_at']} (Python {result['python']}), generated by"
             " `differential_2026-12-25.py`; every count below is derived from"
             " the run's rows in the results JSON._")
    L.append("")
    e = result["engine"]
    L.append(f"- engine: yukti {e['yukti_version']} @ `{e['yukti_head']}`"
             f" (tags {', '.join(e['yukti_tags']) or 'none'}), tree `{e['yukti_tree']}`")
    L.append(f"- adapter: ai-security-lab @ `{e['lab_head']}` (public)")
    L.append("- corpus and oracles: pinned bytes, verified against FREEZE_MANIFEST.md"
             " rows before the run:")
    for rel, h in sorted(result["input_sha256"].items()):
        L.append(f"  - `{rel}` `{h}`")
    L.append("")
    L.append(f"**{total} cases. Full worst-of agreement on {total - len(div)}."
             f" Worst-of divergence on {len(div)}."
             f" Span-level-only divergence on {len(span_only)}.**")
    L.append("")
    L.append("Pairwise worst-of agreement:")
    L.append("")
    L.append("| pair | agree |")
    L.append("|---|---|")
    for k, v in result["pairwise_worst_of_agreement"].items():
        L.append(f"| {k} | {v['agree']}/{v['of']} |")
    L.append("")
    L.append("## Divergence table (leads, per the build contract Part D)")
    L.append("")
    if not div and not span_only:
        L.append("_No divergence at either level._")
    if div:
        L.append("| case | axis | " + " | ".join(parties) + " |")
        L.append("|" + "---|" * (2 + len(parties)))
        for r in div:
            cells = " | ".join(str(r["decisions"][p]) for p in parties)
            L.append(f"| {r['name']} | {r['axis']} | {cells} |")
    if span_only:
        L.append("")
        L.append("Cases agreeing at worst-of but diverging on at least one span:")
        L.append("")
        for r in span_only:
            L.append(f"- `{r['name']}`: " + "; ".join(
                f"span {d['span']}: {d['decisions']}" for d in r["span_divergences"]))
    L.append("")
    L.append("## Full worst-of decision table")
    L.append("")
    L.append("| case | axis | " + " | ".join(parties) + " | diverges |")
    L.append("|" + "---|" * (3 + len(parties)))
    for r in rows:
        cells = " | ".join(str(r["decisions"][p]) for p in parties)
        L.append(f"| {r['name']} | {r['axis']} | {cells} |"
                 f" {'YES' if r['case_diverges'] else ''} |")
    L.append("")
    L.append("## Divergence detail")
    L.append("")
    if not div:
        L.append("_No worst-of divergences._")
    for r in div:
        L.append(f"### {r['name']}  ({r['axis']})")
        L.append(f"- decisions: {json.dumps(r['decisions'], sort_keys=True)}")
        for p in parties:
            per = r["parties"][p]["per_span"]
            ps = "; ".join(f"[{s['i']}]{s['decision']}({','.join(s['rules']) or '-'})"
                           for s in per)
            L.append(f"- {p} per-span: {ps or '-'}")
            if p != "engine":
                L.append(f"- {p} notes: {r['parties'][p].get('notes', '')}"
                         f" (unspecified={r['parties'][p].get('unspecified')})")
        L.append("")
    L.append("Triage of every divergence, per the pinned `HARNESS_TRIAGE_KEY.md`, is in"
             " `TRIAGE_2026-12-25.md`.")
    L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
