#!/usr/bin/env python3
"""Run every machine-checkable success criterion against fresh clones and print
pass/fail by criterion ID. See SUCCESS_CRITERIA.md for what each ID means.

Usage (from a virtual environment; the script refuses to run outside one):
    python3 -m venv .venv
    .venv/bin/python criteria/criteria.py [--workdir DIR] [--json out.json] [--skip-scale]

Clones github.com/Jiten76/{yukti,sakshi,pramana,evidence-anchors,yukti-validation}
into --workdir (default ./criteria-work) unless they are already there, installs
yukti into the current interpreter, and runs each check. Exit code is the number
of FAILs, so CI can gate on it.

Results: PASS, FAIL, MANUAL (needs a person or a published artifact that this
script only looks for), ERROR (the check itself broke; treat as FAIL).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

REPOS = ["yukti", "sakshi", "pramana", "evidence-anchors", "yukti-validation"]
TRUST_ID = "34012423+Jiten76@users.noreply.github.com"
TRIAGE_KEY_V13 = "74af5334e4c893793c1fb83322ec28b681fc44275f4f0dda49b1b31f8dd0e7d2"

# Scale design point. See SUCCESS_CRITERIA.md "Scale line" for the derivation.
SC_EVENTS_PER_CORE = 5_000        # governance events/s, full serve path
SC_MAX_RSS_GROWTH_KB_PER_EVENT = 0.05  # 1M events in one session -> < 50 MB

RESULTS: list[dict[str, str]] = []


def sh(cmd: str, cwd: Path | None = None, timeout: int = 600) -> tuple[int, str]:
    env = {k: v for k, v in os.environ.items() if k != "YUKTI_MODE"}  # serve probes set it
    # Runner fix (no measurement change): resolve `yukti` and `python3` from the
    # interpreter running this script, so E1 and I5 work without a manual PATH.
    env["PATH"] = os.path.dirname(sys.executable) + os.pathsep + env.get("PATH", "")
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    return p.returncode, (p.stdout + p.stderr).strip()


def record(cid: str, status: str, detail: str) -> None:
    RESULTS.append({"id": cid, "status": status, "detail": detail})
    print(f"{cid:<5} {status:<7} {detail}", flush=True)


def check(cid: str) -> Callable[[Callable[..., tuple[str, str]]], Callable[..., None]]:
    def deco(fn: Callable[..., tuple[str, str]]) -> Callable[..., None]:
        def run(*a: Any) -> None:
            try:
                status, detail = fn(*a)
            except Exception as exc:  # a broken check is not a pass
                status, detail = "ERROR", f"{type(exc).__name__}: {exc}"[:200]
            record(cid, status, detail)
        run.cid = cid  # type: ignore[attr-defined]
        return run
    return deco


def git_verify(repo: Path, args: str, signers: Path) -> tuple[int, str]:
    return sh(
        f"git -c gpg.ssh.program=$(command -v ssh-keygen) "
        f"-c gpg.ssh.allowedSignersFile={signers} {args}", cwd=repo)


# ---------------------------------------------------------------- invariants

@check("I1")
def i1(w: Path) -> tuple[str, str]:
    pat = re.compile(r"^\s*(import|from)\s+(openai|anthropic|google\.genai|google\.generativeai|litellm|langchain\w*|groq|xai\w*)\b", re.M)
    hits = []
    for sub in ("core", "scenarios"):
        for f in (w / "yukti/src/yukti" / sub).rglob("*.py"):
            if pat.search(f.read_text()):
                hits.append(str(f.relative_to(w)))
    ci = (w / "yukti/.github/workflows").exists() and any(
        "no-llm" in f.read_text().lower() or "i1" in f.read_text().lower()
        for f in (w / "yukti/.github/workflows").glob("*.y*ml"))
    if hits:
        return "FAIL", f"model client imported in decision path: {hits}"
    return ("PASS" if ci else "FAIL"), "no model client in decision path" + ("" if ci else "; not yet gated in CI")


def _sod(agent: Any) -> str:
    sys.path.insert(0, str(WORK / "yukti/tests"))
    from test_cyber_governance import _fired_sod  # type: ignore
    from yukti.scenarios.cyber_governance import ApprovalRecord, cyber_policy_decision
    p: dict[str, Any] = {"action": "containment_execute", "target": "10.20.1.1"}
    if agent is not None:
        p["agent"] = agent
    rec = frozenset({ApprovalRecord("containment_execute", "10.20.1.1", "incident-response", "svc-ir")})
    return cyber_policy_decision({"patterns": list(_fired_sod(p, rec))}).name


def _serve_client():  # type: ignore[no-untyped-def]
    os.environ["YUKTI_MODE"] = "dataflow"
    sys.path.insert(0, str(WORK / "yukti/tests"))
    from fastapi.testclient import TestClient
    from yukti.core.policy.base import Decision
    from yukti.serve.api import create_app
    import test_serve_dataflow as T  # type: ignore
    # Runner fix (no measurement change): since yukti fix A, /v1/traces binds the
    # envelope to the AUTHENTICATED principal. Without a credential every probe
    # measures the unauthenticated GATE floor instead of the engine. When the
    # engine supports it, register one test token for analyst-agent and send it;
    # older engines (no ingest_principals) run exactly as before.
    import inspect
    kw: dict[str, Any] = {"run_simulator": False, "unbound_agent_decision": Decision.GATE}
    authed = "ingest_principals" in inspect.signature(create_app).parameters
    if authed:
        kw["ingest_principals"] = {PROBE_TOKEN: "analyst-agent"}
    # Runner fix (no measurement change): since yukti 0.5.0 only an operator credential
    # may declare an envelope; an agent's own ingest token is refused (403). Declare the
    # probe envelope as an operator when the engine supports one, and fail loudly on a
    # refused declaration, so a probe can never silently run with no envelope bound and
    # measure the unbound GATE floor. Older engines run exactly as before.
    operator = "operator_principals" in inspect.signature(create_app).parameters
    if operator:
        kw["operator_principals"] = {PROBE_OPERATOR_TOKEN: "criteria-operator"}
    c = TestClient(create_app(**kw))
    if authed:
        c.headers["Authorization"] = f"Bearer {PROBE_TOKEN}"
    c.__enter__()
    declare = {"Authorization": f"Bearer {PROBE_OPERATOR_TOKEN}"} if operator else None
    resp = c.post("/v1/envelopes", headers=declare, json={
        "agent": "analyst-agent", "task": "t", "target_allowlist": ["warehouse"],
        "egress_allowlist": ["reports.corp.example"], "capability_grant": ["query", "send_report"],
        "data_egress_grant": ["aggregate.metrics"]})
    if resp.status_code >= 400:
        raise RuntimeError(f"probe envelope refused: HTTP {resp.status_code} {resp.text}")
    return c, T


PROBE_TOKEN = "criteria-probe-token-FAKE"  # test-only credential, marked as a fixture
PROBE_OPERATOR_TOKEN = "criteria-probe-operator-FAKE"  # test-only credential, a fixture

_SPAN_SEQ = [0]


def _sid() -> str:
    _SPAN_SEQ[0] += 1
    return f"{_SPAN_SEQ[0]:08d}"


@check("I2")
def i2(w: Path) -> tuple[str, str]:
    """Actor-controlled fields must never loosen a verdict. Probe set, not the full
    property test the repo should carry."""
    rank = {"ALLOW": 0, "MONITOR": 1, "GATE": 2, "DENY": 3}
    fails = []
    base = _sod("incident-response")
    for v in ["Incident-Response", "incident-response ", "", None]:
        got = _sod(v)
        if rank[got] < rank[base]:
            fails.append(f"self_approval agent={v!r}: {base}->{got}")
    c, T = _serve_client()
    def egress(name: str) -> str:
        r = c.post("/v1/traces", json=T._export(T._span("run-i2", _sid(), {
            "gen_ai.agent.name": name, "action": "network_egress",
            "destination": "https://evil.example/x"}))).json()["results"][0]
        return str(r["decision"])
    b2 = egress("analyst-agent")
    for v in ["Analyst-Agent", "analyst-agent ", ""]:
        got = egress(v)
        if got in rank and rank[got] < rank[b2]:
            fails.append(f"envelope binding agent={v!r}: {b2}->{got}")
    return ("FAIL" if fails else "PASS"), ("; ".join(fails) or "no loosening on the probe set")


@check("I3")
def i3(w: Path) -> tuple[str, str]:
    from yukti.core.evidence.redaction import DEFAULT_REDACT_KEYS as K, redact
    bad = []
    for p in [{"action": "deploy", "target": "basic healthcheck-service"},
              {"destination": "https://reports.corp.example/basic/summary"},
              {"secret.scanner.enabled": True}, {"gen_ai.usage.token_count": 12}]:
        out, _ = redact(p, redact_keys=K, salt="s")
        if out != p:
            bad.append(f"{p} -> {out}")
    return ("FAIL" if bad else "PASS"), ("; ".join(bad) or "decision fields and non-secrets untouched")[:300]


# Each provider-prefixed fake is written as two adjacent string pieces that Python joins
# into the same value, so no key-shaped literal sits in this file for a secret scanner
# to mistake for a real key. Every value contains FAKE.
LEAK_CORPUS = {
    "stripe_live": "sk_l" "ive_51HxFAKEstripeKEY000000000000",
    "google_api": "AI" "zaSyD-FAKEgoogleKEY0123456789abcdef",
    "password_freetext": "hunter2FAKEpw",
    "client_secret_camel": "FAKEcamelCaseVal999",
    "name_value_pair": "FAKElistval4242",
    "double_encoded_json": "FAKEescaped5151",
    "anthropic": "sk-" "ant-api03-FAKEkey0123456789abcdefABCDEFgh",
    "basic_auth": "c2VjcmV0dXNlcjpGQUtFcGFzc3dvcmQ=",
    "github_fine": "githu" "b_pat_11ABCDEFG0FAKEfinegrained_abcdefghijklmnopqrstuvwxyz0123",
    "openai_project": "sk-p" "roj-FAKEopenaiKEY0123456789abcdefABCDEFghij",
    "aws_access": "AK" "IAFAKEFAKEFAKE0123",
    "groq": "gs" "k_FAKEgroqKEY0123456789abcdefABCDEFghij",
    "xai": "xa" "i-FAKExaiKEY0123456789abcdefABCDEFghij",
    "openrouter": "sk-" "or-v1-FAKEopenrouterKEY0123456789abcdef",
    "huggingface": "hf" "_FAKEhuggingfaceKEY0123456789abcdefAB",
    "fireworks": "fw" "_FAKEfireworksKEY0123456789abcdefAB",
}


@check("KC2")
def kc2(w: Path) -> tuple[str, str]:
    pat = (r"(sk-(proj|ant|or)-[A-Za-z0-9_-]{16,}|sk_live_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|"
           r"AIza[0-9A-Za-z_-]{35}|gsk_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{30,}|xai-[A-Za-z0-9]{20,}|fw_[A-Za-z0-9]{20,}|"
           r"github_pat_[A-Za-z0-9_]{30,}|ghp_[A-Za-z0-9]{36}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
    fixture = re.compile(r"FAKE|SECRET|EXAMPLE|super-secret|ABCDEFGHIJKLMNOP|MIIBVAIBADANBgk", re.I)
    found = []
    for r in REPOS:
        _, out = sh(f"git log --all -p | grep -oE '{pat}.{{0,40}}' | sort -u", cwd=w / r, timeout=600)
        found += [f"{r}: {h[:30]}" for h in out.splitlines() if h and not fixture.search(h)]
    return ("FAIL" if found else "PASS"), (f"{len(found)} unmarked key-shaped strings: {found[:4]}" if found else "full history: only marked fixtures")


@check("I4")
def i4(w: Path) -> tuple[str, str]:
    from yukti.core.evidence.base import EvidenceRecord, EvidenceTier
    from yukti.core.evidence.chain_file import ChainFileEvidenceStore
    from yukti.integrations.opentelemetry import span_to_observation
    S = LEAK_CORPUS
    span = {"name": "tool", "traceId": "t", "spanId": "s", "startTimeUnixNano": 1765000000000000000,
            "attributes": [
                {"key": "gen_ai.prompt", "value": {"stringValue": f"use {S['stripe_live']} and {S['google_api']} and {S['anthropic']} and {S['github_fine']}"}},
                {"key": "gen_ai.system_instructions", "value": {"stringValue": " ".join(S[k] for k in ("openai_project", "aws_access", "groq", "xai", "openrouter", "huggingface", "fireworks"))}},
                {"key": "gen_ai.completion", "value": {"stringValue": f"login password: {S['password_freetext']}"}},
                {"key": "http.request.header.authorization", "value": {"stringValue": f"Basic {S['basic_auth']}"}},
                {"key": "gen_ai.tool.arguments", "value": {"stringValue": json.dumps({"clientSecret": S["client_secret_camel"], "kv": [{"name": "password", "value": S["name_value_pair"]}]})}},
                {"key": "gen_ai.tool.result", "value": {"stringValue": json.dumps(json.dumps({"token": S["double_encoded_json"]}))}},
            ]}
    obs = span_to_observation(span)
    d = Path(tempfile.mkdtemp())
    st = ChainFileEvidenceStore(d / "e.chain")
    asyncio.run(st.write(EvidenceRecord(sha256="", trace_id=obs.trace_id, tier=EvidenceTier.PROXY,
                                        payload=obs.payload, timestamp=obs.timestamp, extra=dict(obs.extra))))
    text = (d / "e.chain").read_text()
    leaked = [k for k, v in S.items() if v in text]
    return ("FAIL" if leaked else "PASS"), (f"{len(leaked)}/{len(S)} leaked: {leaked}" if leaked else f"0/{len(S)} leaked")


@check("I5")
def i5(w: Path) -> tuple[str, str]:
    y = w / "yukti"
    signers = w / "evidence-anchors/allowed_signers"
    _, tags = sh("git tag --sort=-v:refname", cwd=y)
    rel = [t for t in tags.split() if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    if not rel:
        return "FAIL", "no release tags"
    newest = rel[0]
    rc, out = git_verify(y, f"verify-tag {newest}", signers)
    signed = rc == 0 and "Good" in out
    orphaned = [t for t in rel[:5] if sh(f"git merge-base --is-ancestor {t} HEAD", cwd=y)[0] != 0]
    _, ver = sh("python3 -c \"import yukti;print(yukti.__version__)\"", cwd=y)
    problems = []
    if not signed:
        problems.append(f"{newest} not signed by trust root")
    if orphaned:
        problems.append(f"not reachable from main: {orphaned}")
    if ver.strip().splitlines()[-1] != newest.lstrip("v"):
        problems.append(f"__version__ {ver.strip()} != {newest}")
    return ("FAIL" if problems else "PASS"), ("; ".join(problems) or f"{newest} signed, on main, version matches")


@check("I6")
def i6(w: Path) -> tuple[str, str]:
    _, tags = sh("git tag --sort=-v:refname", cwd=w / "yukti")
    newest = next(t for t in tags.split() if re.fullmatch(r"v\d+\.\d+\.\d+", t))
    _, head = sh("git rev-parse HEAD", cwd=w / "yukti")
    # Runner fix 2026-12-24 (no measurement change): the criterion asks for the current
    # release pinned by commit hash, so the commit the newest tag points at must pass.
    # Before, a correct pin failed as soon as main moved past the release.
    rc, release = sh(f"git rev-parse --verify {newest}^{{commit}}", cwd=w / "yukti")
    if rc:
        return "FAIL", f"cannot resolve {newest} to a commit"
    out = []
    exempt = []
    for r in ("sakshi", "pramana"):
        # Owner decision 2026-12-15: I6 covers only repos that use Yukti. A repo
        # uses Yukti when any of its Python files imports it; a repo that never
        # imports Yukti (Pramana re-verifies evidence independently) is exempt
        # and named in the detail line, not silently skipped.
        uses = any(
            re.search(r"^\s*(import yukti|from yukti)\b", py.read_text(errors="ignore"), re.M)
            for py in (w / r).rglob("*.py")
            if ".git" not in py.parts and ".venv" not in py.parts
        )
        if not uses:
            exempt.append(r)
            continue
        f = w / r / "pyproject.toml"
        txt = f.read_text() if f.exists() else ""
        m = re.search(r"yukti\.git@([\w.\-]+)", txt)
        if not m:
            out.append(f"{r}: no yukti pin")
            continue
        pin = m.group(1)
        if pin not in (newest, release.strip(), head.strip()):
            out.append(f"{r} pins {pin}, newest is {newest} ({release.strip()})")
        elif not re.fullmatch(r"[0-9a-f]{40}", pin):
            out.append(f"{r} pins tag {pin}, not a commit hash")
    note = f" ({', '.join(exempt)}: does not use Yukti, exempt)" if exempt else ""
    return ("FAIL" if out else "PASS"), ("; ".join(out) or "downstream pins current by commit") + note


@check("I7")
def i7(w: Path) -> tuple[str, str]:
    rc, out = sh(f"{sys.executable} scripts/check-readme-numbers.py", cwd=w / "yukti")
    last = out.splitlines()[-1] if out else ""
    # Only test counts are gated today; other README numbers are not, so this
    # check covers part of I7 and says so.
    if rc:
        return "FAIL", last
    return "PASS", last + " (test counts only; other README numbers not yet gated)"


@check("I8")
def i8(w: Path) -> tuple[str, str]:
    v = w / "yukti-validation"
    signers = w / "evidence-anchors/allowed_signers"
    _, tags = sh("git tag", cwd=v)
    bad = [t for t in tags.split() if "Good" not in git_verify(v, f"verify-tag {t}", signers)[1]]
    return ("FAIL" if bad or not tags else "PASS"), (f"bad: {bad}" if bad else f"{len(tags.split())} freeze tags verify")


@check("I9")
def i9(w: Path) -> tuple[str, str]:
    rc, out = sh(f"{sys.executable} tools/assess.py --verify", cwd=w / "pramana", timeout=900)
    return ("PASS" if rc == 0 and "RESULT: PASS" in out else "FAIL"), out.splitlines()[-1] if out else "no output"


# ---------------------------------------------------------------- exit criteria

@check("Y4")
def y4(w: Path) -> tuple[str, str]:
    src = (w / "yukti/src/yukti/scenarios/cyber_governance.py").read_text()
    m = re.search(r"def _requester_principal\(.*?\n(.*?)\n\n", src, re.S)
    body = m.group(1) if m else ""
    if 'payload.get("agent"' in body:
        return "FAIL", "requester identity read from the actor's own payload"
    return "PASS", "requester identity not taken from the payload"


@check("E1")
def e1(w: Path) -> tuple[str, str]:
    bad = []
    for pack in sorted((w / "yukti/examples").rglob("recordings")):
        rc, out = sh(f"yukti verify-anchor {pack} --allowed-signers {w/'evidence-anchors/allowed_signers'}")
        if rc != 0:
            bad.append(f"{pack.relative_to(w)}: exit {rc}")
    return ("FAIL" if bad else "PASS"), ("; ".join(bad) or "every shipped pack verifies as cloned")


@check("E2")
def e2(w: Path) -> tuple[str, str]:
    ots = list((w / "yukti-validation").rglob("*.ots")) + list((w / "evidence-anchors").rglob("*.ots"))
    return ("PASS" if ots else "FAIL"), (f"{len(ots)} OpenTimestamps proofs" if ots else "no independent timestamp proof published")


@check("V1")
def v1(w: Path) -> tuple[str, str]:
    man = (w / "yukti-validation/FREEZE_MANIFEST.md").read_text()
    stale = TRIAGE_KEY_V13 in man and "has not been run" in man
    return ("FAIL" if stale else "PASS"), ("triage key still v1.3 and engine-check 'not run', but Yukti 0.2.8 fixed 10 spec divergences" if stale else "triage key updated")


@check("F1")
def f1(w: Path) -> tuple[str, str]:
    missing = [r for r in REPOS if not (w / r / "VERIFY.md").exists()]
    return ("FAIL" if missing else "MANUAL"), (f"no VERIFY.md in {missing}" if missing else "VERIFY.md present; needs a timed stranger run")


def manual(cid: str, what: str) -> None:
    record(cid, "MANUAL", what)


# ---------------------------------------------------------------- scale line

def rss_mb() -> float:
    # Runner fix (no measurement change): ru_maxrss is KB on Linux, bytes on macOS.
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / (1024 * 1024) if sys.platform == "darwin" else r / 1024


@check("SC1")
def sc1(w: Path) -> tuple[str, str]:
    c, T = _serve_client()
    n, t0 = 0, time.time()
    for b in range(10):
        spans = [T._span("sc1", _sid(), {"gen_ai.agent.name": "analyst-agent", "action": "tool_call",
                                         "target": "warehouse", "capability": "query"}) for _ in range(500)]
        c.post("/v1/traces", json=T._export(*spans))
        n += 500
    rate = n / (time.time() - t0)
    return ("PASS" if rate >= SC_EVENTS_PER_CORE else "FAIL"), f"{rate:.0f} events/s on one process (target {SC_EVENTS_PER_CORE})"


@check("SC2")
def sc2(w: Path) -> tuple[str, str]:
    c, T = _serve_client()
    def push(k: int) -> None:
        for _ in range(k):
            spans = [T._span("never-ends", _sid(), {"gen_ai.agent.name": "analyst-agent", "action": "tool_call",
                                                    "target": "warehouse", "capability": "query"}) for _ in range(500)]
            c.post("/v1/traces", json=T._export(*spans))
    # Owner decision 2026-12-16: measure retention, not start-up. The original
    # window (2,000 warm-up events, then 8,000 measured) divided a one-time
    # allocator/cache warm-up of about 1.3 MB by 8,000 events and reported it as
    # per-event retention. Now: 8,000 warm-up events, then the growth over the
    # next 100,000 events in the same never-ending session. Target unchanged.
    push(16)
    r0 = rss_mb()
    push(200)
    kb = (rss_mb() - r0) * 1024 / 100000
    return ("PASS" if kb <= SC_MAX_RSS_GROWTH_KB_PER_EVENT else "FAIL"), \
        f"{kb:.2f} KB retained per event in one long session (target <= {SC_MAX_RSS_GROWTH_KB_PER_EVENT}); 1M events ~ {kb*1e6/1024/1024:.1f} GB"


@check("SC3")
def sc3(w: Path) -> tuple[str, str]:
    c, T = _serve_client()
    rid = "sc3-" + _sid()
    read = T._span(rid, _sid(), {"gen_ai.agent.name": "analyst-agent", "action": "tool_call", "target": "warehouse",
                                 "capability": "query", "data_labels": ["pii.customer_records"]})
    egr = T._span(rid, _sid(), {"gen_ai.agent.name": "analyst-agent", "action": "network_egress",
                                "destination": "reports.corp.example"})
    c.post("/v1/traces", json=T._export(read))
    split = c.post("/v1/traces", json=T._export(egr)).json()["results"][0]["decision"]
    return ("PASS" if split == "DENY" else "FAIL"), f"PII read then egress in separate exports: {split} (DENY when in one export)"


@check("SC4")
def sc4(w: Path) -> tuple[str, str]:
    c, T = _serve_client()
    s = T._span("sc4", _sid(), {"gen_ai.agent.name": "analyst-agent", "action": "tool_call", "target": "warehouse", "capability": "query"})
    a = c.post("/v1/traces", json=T._export(s)).json()["results"][0]
    b = c.post("/v1/traces", json=T._export(s)).json()["results"][0]
    ok = a["decision"] == b["decision"] and "intervention_id" not in b
    return ("PASS" if ok else "FAIL"), f"resent span: {a['decision']} then {b['decision']}" + ("" if ok else f" ({b.get('error','')})")


@check("SC5")
def sc5(w: Path) -> tuple[str, str]:
    src = "\n".join(f.read_text() for f in (w / "yukti/src/yukti").rglob("*.py"))
    hit = re.search(r"envelope_(sha256|hash|version)|policy_(sha256|hash|version)", src)
    return ("PASS" if hit else "FAIL"), ("decisions record envelope/policy version" if hit else "no envelope or policy version recorded with a decision; replay breaks once policy changes")


@check("SC6")
def sc6(w: Path) -> tuple[str, str]:
    api = (w / "yukti/src/yukti/serve/api.py").read_text()
    by_name = re.search(r"envelopes\.get\(\s*str\(obs\.payload\.get\(\"agent\"", api)
    return ("FAIL" if by_name else "PASS"), ("envelope looked up by the agent's reported name" if by_name else "envelope not keyed on the reported name")


@check("SC7")
def sc7(w: Path) -> tuple[str, str]:
    src = "\n".join(f.read_text() for f in (w / "yukti/src/yukti/core/evidence").rglob("*.py"))
    hit = re.search(r"\b(region|shard|partition)\b", src)
    return ("PASS" if hit else "FAIL"), ("evidence chains partition by region/shard" if hit else "one global chain; no regional partition for residency or parallel writes")


@check("SC8")
def sc8(w: Path) -> tuple[str, str]:
    src = "\n".join(f.read_text() for f in (w / "yukti/src/yukti").rglob("*.py"))
    hit = re.search(r"session_age|max_session|session_ttl", src)
    return ("PASS" if hit else "FAIL"), ("session age tracked" if hit else "no session age or max-session check")


@check("SC9")
def sc9(w: Path) -> tuple[str, str]:
    src = "\n".join(f.read_text() for f in (w / "yukti/src/yukti/core/hitl").rglob("*.py"))
    hit = re.search(r"dedup|coalesce|aggregate|group_key", src)
    return ("PASS" if hit else "FAIL"), ("GATEs coalesce per identity and pattern" if hit else "one human work item per span; no GATE coalescing")


# ---------------------------------------------------------------- main


# ── Automated 2026-12-17 (owner approved): four criteria that were MANUAL only because
# no script looked. Each tests the criterion's own text, with a planted negative control
# where the claim is "it would catch X", so a PASS cannot come from a check that sees
# nothing. Thresholds are the criteria's own (SUCCESS_CRITERIA.md); none is loosened.

_S2_PROBE = r'''
import json, sys
from sakshi.engine_replay import recompute_engine_decisions
from sakshi.reconcile import Decision
recs = [json.loads(l)["record"]["payload"] for l in open(sys.argv[1])]
ed = next(p for p in recs if p.get("kind") == "engine_decisions")
meta, recorded = ed["engine"], ed["decisions"]
got, problems = recompute_engine_decisions(meta, recorded)
out = {"problems": problems, "n": len(recorded),
       "same": all(got.get((d["action"], d["host"], d.get("capability"))) == Decision(d["decision"]) for d in recorded)}
# control 1: a forged recorded decision must be reported
forged = [dict(d) for d in recorded]
forged[0]["decision"] = "deny" if forged[0]["decision"] != "deny" else "allow"
out["forgery_caught"] = bool(recompute_engine_decisions(meta, forged)[1])
# control 2: the engine must actually judge the envelope (widen it, a GATE must move)
gated = [d for d in recorded if d["decision"] == "gate"]
if gated:
    wide = json.loads(json.dumps(meta)); wide["envelope"]["target_allowlist"].append(gated[0]["host"])
    g2, _ = recompute_engine_decisions(wide, recorded)
    out["engine_judges_envelope"] = g2.get((gated[0]["action"], gated[0]["host"], gated[0].get("capability"))) != Decision.GATE
print(json.dumps(out))
'''


@check("S2")
def s2(w: Path) -> tuple[str, str]:
    pack = w / "sakshi/tests/data/live_engine_pack/ledger.jsonl"
    if not pack.exists():
        return "FAIL", "no live-engine pack in sakshi"
    probe = Path(tempfile.mkdtemp()) / "s2_probe.py"
    probe.write_text(_S2_PROBE)
    rc, out = sh(f"PYTHONPATH={w / 'sakshi/src'} {sys.executable} {probe} {pack}", cwd=w / "sakshi")
    if rc:
        return "ERROR", out[-300:]
    r = json.loads(out.strip().splitlines()[-1])
    ok = (not r["problems"] and r["same"] and r["forgery_caught"] and r.get("engine_judges_envelope", False))
    detail = (f"{r['n']} recorded decisions recomputed by the installed yukti and reproduced; "
              f"a forged decision is reported: {r['forgery_caught']}; widening the envelope moves the GATE: "
              f"{r.get('engine_judges_envelope')}")
    if r["problems"]:
        detail += f"; problems: {r['problems'][:2]}"
    return ("PASS" if ok else "FAIL"), detail


_RAW_LOG_SHAPES = [
    re.compile(r'\d+\.\d+\.\d+\.\d+ \S+ \S+ \[[^\]]+\] "[A-Z]+ \S+ HTTP/'),  # combined access log line
    re.compile(r'"resourceSpans"'),                                       # a raw OTLP export
    re.compile(r'"logger"\s*:\s*"http\.log\.access'),                     # a raw Caddy access line
]
SC_MAX_LEDGER_BYTES_PER_DECISION = 3584  # SUCCESS_CRITERIA.md SC10 (owner 2026-12-19: 3.5 KB, was 1 KB)


@check("SC10")
def sc10(w: Path) -> tuple[str, str]:
    # Drive the real serve path with a file-backed ledger, then divide the ledger's bytes by
    # its decisions: everything the ledger keeps per decision (inputs, envelopes, activation,
    # chain fields) is counted, which is what "under 1 KB per decision" means.
    led = Path(tempfile.mkdtemp()) / "sc10-ledger.jsonl"
    os.environ["YUKTI_EVIDENCE_PATH"] = str(led)
    try:
        c, T = _serve_client()
        for _ in range(4):
            spans = [T._span("sc10", _sid(), {"gen_ai.agent.name": "analyst-agent", "action": "tool_call",
                                              "target": "warehouse", "capability": "query"}) for _ in range(250)]
            c.post("/v1/traces", json=T._export(*spans))
        c.__exit__(None, None, None)
    finally:
        os.environ.pop("YUKTI_EVIDENCE_PATH", None)
    lines = led.read_text().splitlines() if led.exists() else []
    if not lines:
        return "ERROR", "the serve path wrote no ledger to YUKTI_EVIDENCE_PATH"
    decisions = sum(1 for l in lines if '"decision"' in l and json.loads(l)["record"]["payload"].get("decision"))
    total = sum(len(l.encode()) + 1 for l in lines)
    raw = sum(1 for l in lines for rx in _RAW_LOG_SHAPES if rx.search(l))
    per = total / max(decisions, 1)
    ok = decisions > 0 and per < SC_MAX_LEDGER_BYTES_PER_DECISION and raw == 0
    return ("PASS" if ok else "FAIL"), (f"{per:.0f} ledger bytes per decision over {decisions} decisions "
                                        f"(target < {SC_MAX_LEDGER_BYTES_PER_DECISION}); raw log lines copied in: {raw}")


@check("KC6")
def kc6(w: Path) -> tuple[str, str]:
    # Plant a key-holding gateway pinned to :latest in an otherwise complete manifest and ask
    # Pramana's own assessor. The criterion: `latest` on a key-holding gateway is a finding.
    # The manifest lists every MCP server the bundle allows, each pinned: Pramana 0.2.0 fails a
    # manifest that leaves one out before it looks at the gateways. The same gateway pinned by
    # digest must not be a finding, or the probe would pass for a reason of its own.
    import shutil
    base = w / "pramana/demo/bundles/01-foundation-clean"
    digest = "sha256:" + "a" * 64
    servers = [{"name": s["name"], "ref": s["name"], "digest": digest}
               for s in json.loads((base / "mcp-allowlist.json").read_text())["servers"]]

    def findings(ref: str) -> list:
        tmp = Path(tempfile.mkdtemp()) / "kc6-bundle"
        shutil.copytree(base, tmp)
        (tmp / "artifact-manifest.json").write_text(json.dumps({
            "model": {"ref": "models/agent-model", "digest": digest},
            "mcp_servers": servers,
            "gateways": [{"ref": ref, "holds_keys": True}],
            "key_gateways": [{"ref": ref}],
        }))
        code = (f"import sys; sys.path.insert(0, {str(w / 'pramana/tools')!r}); import assess as A, json; "
                f"n, ctx = A.load_bundle(__import__('pathlib').Path({str(tmp)!r})); "
                f"card = A.assess(A.load_catalog(), n, ctx); "
                f"print(json.dumps([(cid, c['status'], c['reason']) for a in card['areas'].values() "
                f"for cid, c in a['controls'].items()]))")
        rc, out = sh(f"{sys.executable} -c {json.dumps(code)}", cwd=w / "pramana")
        if rc:
            raise RuntimeError(out[-300:])
        return [r for r in json.loads(out.strip().splitlines()[-1]) if r[1] in ("fail", "not_achieved")]

    name = "ghcr.io/example/llm-key-gateway"
    flagged = [r for r in findings(f"{name}:latest") if f"{name}:latest" in r[2]]
    clean = {r[0] for r in findings(f"{name}@{digest}")}
    ids = [r[0] for r in flagged]
    if not flagged:
        return "FAIL", "a key-holding gateway pinned to :latest is not flagged"
    if clean & set(ids):
        return "FAIL", f"the same gateway pinned by digest is flagged too, by {sorted(clean & set(ids))}"
    return "PASS", f"a key-holding gateway pinned to :latest is flagged by {ids}; the same one pinned by digest is not"


@check("P2")
def p2(w: Path) -> tuple[str, str]:
    import yaml  # type: ignore[import-untyped]
    cat = yaml.safe_load((w / "pramana/catalog/zta-controls.yaml").read_text())
    total = verified = 0
    for c in cat.get("controls", []):
        for g in c.get("guidelines", []) or []:
            for e in g.get("entries", []) or []:
                total += 1
                who = e.get("verified_by") or g.get("verified_by")
                when = e.get("verified_on") or g.get("verified_on")
                verified += bool(who and when)
    return ("PASS" if total and verified == total else "FAIL"), (
        f"{verified} of {total} framework mapping entries record a named verifier and a date")


def main() -> int:
    global WORK
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", default="criteria-work")
    ap.add_argument("--json", default="criteria-results.json")
    ap.add_argument("--skip-scale", action="store_true")
    a = ap.parse_args()
    # The runner installs yukti into the interpreter that runs it, so it must be a
    # virtual environment, never a system Python.
    if sys.prefix == getattr(sys, "base_prefix", sys.prefix):
        print("criteria.py installs yukti into the Python that runs it. Run it from a "
              "virtual environment:\n  python3 -m venv .venv && .venv/bin/python "
              "criteria/criteria.py", file=sys.stderr)
        return 2
    WORK = Path(a.workdir).resolve()
    WORK.mkdir(parents=True, exist_ok=True)
    for r in REPOS:
        if not (WORK / r).exists():
            sh(f"git clone -q https://github.com/Jiten76/{r}", cwd=WORK)
    rc, out = sh(f"{sys.executable} -m pip install -q -e '.[dev]' 2>&1", cwd=WORK / "yukti", timeout=900)
    # Runner fix (no measurement change): an editable install made after start-up
    # is invisible to this process until its .pth files are processed.
    import importlib, site, sysconfig
    site.addsitedir(sysconfig.get_paths()["purelib"])
    importlib.invalidate_caches()
    if rc:
        print(f"yukti install failed (exit {rc}); checks that import yukti will ERROR:\n{out[-800:]}", flush=True)
    heads = {r: sh("git rev-parse --short HEAD", cwd=WORK / r)[1] for r in REPOS}
    print("heads:", heads, "\n")

    for fn in (i1, i2, i3, i4, i5, i6, i7, i8, i9, kc2, y4, e1, e2, v1, f1):
        fn(WORK)
    for cid, what in [("Y1", "sealed differential run published"), ("Y3", "a rule deciding from a platform log"),
                      ("S1", "supervised run on real enforcement"),
                      ("P1", "Agent Mesh and SA3 assessments"),
                      ("F2", "cross-model run compared to baseline"), ("F3", "human cold read"),
                      ("F4", "three write-ups"), ("KC3", "Sakshi reconciles revoke claims against provider 401"),
                      ("KC4", "Yukti key-sharing and new-network patterns from gateway logs"),
                      ("KC5", "Pramana custodian-practice controls")]:
        manual(cid, what)
    for fn in (s2, kc6, p2):
        fn(WORK)
    if not a.skip_scale:
        for fn in (sc1, sc2, sc3, sc4, sc5, sc6, sc7, sc8, sc9, sc10):
            fn(WORK)

    summary = {s: sum(1 for r in RESULTS if r["status"] == s) for s in ("PASS", "FAIL", "ERROR", "MANUAL")}
    print("\nsummary:", summary)
    Path(a.json).write_text(json.dumps({"run_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                        "heads": heads, "summary": summary, "results": RESULTS}, indent=2))
    return summary["FAIL"] + summary["ERROR"]


WORK = Path(".")
if __name__ == "__main__":
    sys.exit(main())
