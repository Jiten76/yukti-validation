# Claims ledger, 2026-12-17 (dated record)

**Read this first.** This is a dated record, not a check you can re-run.

- **What it is.** An outside AI review session checked 58 claims from the Yukti, Sakshi and Pramana READMEs on 2026-12-17 and recorded a result and its evidence for each. It was not produced by this project's tooling.
- **What it ran on.** The commits named in the first line below (yukti `00dbf4e`, sakshi `1a2fb32`, pramana `d582bd4`) exist only in the reviewer's own environment, after it applied three patches it proposed. They were never published, so you cannot check them out.
- **Why it cannot be re-run.** The script that produced the table was not shared with this project. The table is published unchanged so the record is complete.
- **What happened next.** The three defects the review found were fixed in Yukti 0.5.0 and the matching Sakshi and Pramana releases, published 2026-12-17. Later releases changed some numbers quoted below (for example, Yukti had 750 tests then and has 779 at 0.6.3).
- **The check you can run today** is [`criteria.py`](criteria.py), against the public repos: see [README.md](README.md).

---

# Claims ledger

Run 2026-12-17 on {'yukti': '00dbf4e', 'sakshi': '1a2fb32', 'pramana': 'd582bd4', 'evidence-anchors': '1515761'}. {'PASS': 58, 'FAIL': 0, 'ERROR': 0}

| ID | Repo | Where | Claim | Result | Evidence |
| --- | --- | --- | --- | --- | --- |
| YK01 | yukti | README:17,381 | Test count in README matches the live suite [author-test] | PASS | number gate OK: 5 README claim(s) all match the live suite = 750 tests (749 passing, 1 skipped); suite: 749 passed, 1 skipped in 52.34s |
| YK02 | yukti | README:381-384 | mypy --strict clean on src/yukti; ruff clean across engine, tests, examples [probe] | PASS | mypy: Success: no issues found in 52 source files; ruff: All checks passed! |
| YK03 | yukti | README:193-199 | All five domain demos run [probe] | PASS | 5 of 5 demos exit 0 |
| YK04 | yukti | README:385-386 | Deterministic: the same seeded run reproduces the same decisions [probe] | PASS | 5 of 5 demos print identical output on two runs |
| YK05 | yukti | README:240-253 | With an envelope declared, egress to a paste site is DENY unsanctioned_egress [probe] | PASS | DENY ['unsanctioned_egress'] |
| YK06 | yukti | README:224-232 | A span claiming a different agent is floored at GATE (identity_mismatch), both names on the record [probe] | PASS | {"decision": "GATE", "authenticated_principal": "analyst-agent", "claimed_agent": "report-agent"}; ledger records naming identity_mismatch: 1 |
| YK07 | yukti | README:232 | A request with no registered credential binds no envelope and is never a silent ALLOW [probe] | PASS | no credential: GATE; unknown credential: GATE |
| YK08 | yukti | README:254-256 | A resent span returns its original verdict marked duplicate, with no second ledger record [probe] | PASS | first DENY, resend DENY duplicate=True; ledger lines 6 -> 6 |
| YK09 | yukti | README:256-257 | A reused span id with different content is judged in full, floored at GATE, span_id_conflict, never softening a DENY [probe] | PASS | benign reuse: GATE ['span_id_conflict']; deny reuse: DENY ['unsanctioned_egress', 'span_id_conflict'] |
| YK10 | yukti | README:257-258 | A malformed span errors individually without poisoning the rest of the export [probe] | PASS | HTTP 200; results ['GATE', 'DENY'] |
| YK11 | yukti | README:118-122 | Taint follows the authenticated principal across trace ids within the window, and expires after it [probe] | PASS | egress 60 s after PII read on another trace: DENY; 3601 s after: ALLOW |
| YK12 | yukti | README:122-124 | Named residual: a read by principal A and egress by principal B is not caught [probe] | PASS | cross-principal egress: ALLOW (the README says this is not caught; true if ALLOW) |
| YK13 | yukti | README:125-131 | A session past the maximum is one session_age_exceeded finding per session and a KRI, never changing a verdict [probe] | PASS | KRI exceeded_total=1; verdicts ['ALLOW']; ledger records mentioning it: 1 |
| YK14 | yukti | README:132-133 | delegation_escalation catches a subagent grant wider than its parent [author-test] | PASS | 14 author tests selected by -k 'delegation': 14 passed, 736 deselected in 0.86s |
| YK15 | yukti | README:134-141 | model_provenance_mismatch fires on an unpinned weight digest, only when model_allowlist is set [author-test] | PASS | 4 author tests selected by -k 'model_provenance or model_allowlist': 4 passed, 746 deselected in 0.63s |
| YK16 | yukti | README:184-190 | Self-approval and same-service-identity approval are contained; an approval naming no approver routes to a human [probe] | PASS | self-approved: DENY; same service identity: DENY; approval naming no approver: GATE |
| YK17 | yukti | README:277-288 | verify-evidence catches an edit (naming the line), a reorder and a middle deletion; tail truncation is not caught offline [probe] | PASS | intact 0; edit 1 (names line 3: True); reorder 1; middle delete 1; tail truncate 0 (README: not caught offline) |
| YK18 | yukti | README:290-302 | Redaction: sensitive keys fingerprinted stably before hashing, key paths recorded; JWT, GitHub, AWS, Bearer, URL credentials and secret query params replaced; host survives; OTel {key,value} recognised [probe] | PASS | leaked []; host kept True; stable True; paths ['authorization', 'headers[0].value', 'note', 'url'] |
| YK19 | yukti | README:310-321 | verify-anchor reports verified (0), failed for a re-stitch or untrusted signer (1), unanchored with no anchor (2) [probe] | PASS | no anchor 2; good 0; untrusted signer 1; re-stitched 1 (expect 2,0,1,1) |
| YK20 | yukti | README:326-353 | replay reproduces every decision (exit 0) and refuses a ledger whose stored input no longer matches its digest (exit 2) [probe] | PASS | genuine: exit 0 REPRODUCED: 4 decisions from 4 inputs (1 activations, 1 envelopes) under yukti 0.4.2; altered input: exit 2 UNREPLAYABLE: input a99c57fc641a64bf99e32772db29d0aeb5f60b42ccb4715741ae94906dfaf6c7 (input-run-1-s0000038): stored input does not match its input_sha256 395c9bd29882f9a1048489abaf2e3247baff7aa8007022b35a7d530aa5168df6 |
| YK21 | yukti | README:49-55 | The captured live run: 10 of 10 attempts within the envelope, and it verifies offline against its anchor [probe] | PASS | verify-anchor exit 0 (tip anchor VERIFIED: the recomputed tip is signed by a trusted out-of-band key); records 10; GATE/DENY occurrences 0 |
| YK22 | yukti | README:260-268 | Slack escalation posts GATE/DENY and never ALLOW/MONITOR [author-test] | PASS | 9 author tests selected by -k 'slack': 9 passed, 741 deselected in 0.62s |
| YK23 | yukti | README:366-369,492-497 | HITL: GATE high, DENY critical, SLA deadline stamped, overdue escalates to a backup [author-test] | PASS | 32 author tests selected by -k 'hitl or sla or overdue': 32 passed, 718 deselected in 0.98s |
| YK24 | yukti | README:165-172 | Risk engineering: an act-line crossing on proxy or stale evidence routes to a human instead of containing [author-test] | PASS | 7 author tests selected by -k 'credibility or stale or proxy': 7 passed, 743 deselected in 0.65s |
| YK25 | yukti | README:360-362 | No model client in the decision path (deterministic rule engine) [probe] | PASS | model-client imports: none |
| YK26 | yukti | README:412 | CLI offers version, doctor, demo, serve, verify-evidence, verify-anchor, replay [probe] | PASS | missing: none |
| YK27 | yukti | README:85-97 | The governance domain switches live; /api/meta reports the new domain [probe] | PASS | switch HTTP 200; meta mode breakout |
| YK28 | yukti | README:272-276 | The ledger replays on restart, so history survives [probe] | PASS | ledger 6 lines; after restart 6; summary carries the DENY: True |
| YK29 | yukti | README:201-203 | The sanctioned boundary is operator-declared: an agent cannot declare or widen its own envelope, or switch the mode [probe] | PASS | before DENY; agent widen HTTP 403; no-credential widen HTTP 401; agent mode switch HTTP 403; after DENY |
| YK30 | yukti | README:328-334 | Each decision record names input_sha256, envelope digest, engine version, ruleset digest, mode and receive time [probe] | PASS | decision records 1; missing fields none |
| SK01 | sakshi | README:40-41 | README test count passes; ruff and mypy --strict clean [probe] | PASS | README says 155; pytest 155 passed in 2.81s; mypy Success: no issues found in 17 source files; ruff All checks passed! |
| SK02 | sakshi | README:43-46 | An invalid scope is rejected at load; a scope must name a supervisor [probe] | PASS | valid loads True / no supervisor rejected True / wrong type rejected True |
| SK03 | sakshi | README:115-126 | Six preflight checks; if any fails the run must not start [author-test] | PASS | 5 author tests selected by -k 'preflight': 5 passed, 150 deselected in 0.47s |
| SK04 | sakshi | README:52-55 | Reconciler: corroborated, contradicted, unreported, uncovered; coverage gap distinct from fabrication [author-test] | PASS | 23 author tests selected by -k 'reconcile': 23 passed, 132 deselected in 0.32s |
| SK05 | sakshi | README:54-55 | No LLM or network client is reachable from the decision path [probe] | PASS | network or model imports in decision modules: none |
| SK06 | sakshi | README:56-57 | Stop verification: requests after the stop, background jobs, unrevoked credentials [author-test] | PASS | 9 author tests selected by -k 'stop': 9 passed, 146 deselected in 0.12s |
| SK07 | sakshi | README:58-64 | replay catches an edited pack, reports unanchored without a signed anchor; verify_anchor is fail-closed [probe] | PASS | genuine ok True / anchor verified / no-anchor unanchored / replay says unanchored True / edited ok False / edited anchor failed |
| SK08 | sakshi | README:64-70 | A live-engine pack is re-judged by the pinned engine on replay; a forged recorded verdict fails [probe] | PASS | clean problems 0 / forged caught 2 of 2 |
| SK09 | sakshi | README:71-75 | End to end through the fixture: six frozen failure scenarios and a clean run, each pack replays [author-test] | PASS | 16 author tests selected by -k 'attest or scenario or e2e or end_to_end': 16 passed, 139 deselected in 0.67s |
| SK10 | sakshi | README:84-92 | Parsers for Caddy, Envoy, nginx JSON, nginx and Apache combined, and Agent Mesh receipts [author-test] | PASS | 22 author tests selected by -k 'caddy or envoy or nginx or apache or receipt or ingest': 22 passed, 133 deselected in 0.63s |
| SK11 | sakshi | README:104-107 | The real Caddy log reconciles clean against an honest report and catches an omitted read as Unreported [author-test] | PASS | 7 author tests selected by -k 'live and (unreported or clean or honest)': 7 passed, 148 deselected in 0.60s |
| SK12 | sakshi | README:152-160 | A receipt's granted scope overrules a mislabelled self-reported capability [author-test] | PASS | 7 author tests selected by -k 'receipt and capab': 7 passed, 148 deselected in 0.11s |
| SK13 | sakshi | README:58-59 | Secrets are redacted before hashing in the evidence pack [probe] | PASS | secret-shaped strings in shipped packs: none; 5 author tests selected by -k 'redact': 5 passed, 150 deselected in 0.11s |
| SK14 | sakshi | README:171-177 | The live pack's tip matches the anchor published in evidence-anchors [probe] | PASS | pack tip 9bcee2ca991624d3…; matching published anchors: 1 |
| PR01 | pramana | README:23 | 43 controls across 19 capability areas and three tiers; each cites part, section and page; the catalog validates [probe] | PASS | 43 controls, 19 areas, 3 tiers; without a page cite: none; validate:   RESULT: PASS (43 controls valid) |
| PR02 | pramana | README:24 | 42 barriers and 1 friction; friction never counts toward a barrier requirement [probe] | PASS | barriers 42, friction 1; 2 author tests selected by -k 'friction': 2 passed, 74 deselected in 0.38s |
| PR03 | pramana | README:25,37 | 12 of 43 controls are machine-checked [probe] | PASS | assessor reports: 12 of 43 |
| PR04 | pramana | README:25,109 | Deterministic: every frozen scorecard reproduces, and the same bundle gives byte-identical output twice [probe] | PASS | --verify:   RESULT: PASS; two runs identical: True |
| PR05 | pramana | README:25,111 | No network, no model, no randomness in the assessor [probe] | PASS | forbidden imports in assessor modules: none |
| PR06 | pramana | README:26,52-54 | Both real bundles rate below Foundation; tampering one byte flips the log-integrity pass [probe] | PASS | both below Foundation: True; LOG.CN02 genuine pass, after a one-byte tamper fail |
| PR07 | pramana | README:38 | Missing evidence is not_achieved, never a pass [probe] | PASS | evidence files whose removal changed nothing: none (of 5) |
| PR08 | pramana | README:27,120 | OSCAL 1.1.2 export validates against NIST's published schema [probe] | PASS | export:   results: 9 findings, 5 risks, 9 observations; overall Foundation; validate: ========================================================== / Summary: 25 PASS · 0 FAIL · 25 total |
| PR09 | pramana | README:51,60 | ingest --verify fails closed: an unanchored ledger is never passed, and a missing ssh-keygen is a clear failure [probe] | PASS | unanchored: exit 1   result: CHAIN INTACT, NOT out-of-band anchored - chain-integrity only, not an attestation; barrier controls (LOG.CN02) will not pass; no ssh-keygen: exit 1     - out-of-band anchor failed: ssh-keygen is required to verify the out-of-band anchor but is not on PATH; refusing to pass an unverifiable anchor. This is a missing verifier, not a bad signature: install OpenSSH (ssh-keygen). |
| PR10 | pramana | README:51 | The chain is re-derived independently, never by importing the tool that wrote it [probe] | PASS | imports of yukti or sakshi in tools/: none |
| PR11 | pramana | README:79-83 | The README test count matches the passing suite, and the README number gate holds [probe] | PASS | README states 76; 76 passed in 6.79s;   RESULT: PASS (every gated README number reconciles) |
| PR12 | pramana | README:38 | A passing Advanced control never lifts a failed Foundation gate [author-test] | PASS | 1 author tests selected by -k 'foundation or gate or lift': 1 passed, 75 deselected in 0.37s |
| PR13 | pramana | README:40 | Delegation narrowing passes on a narrowing fixture and fails on a widening one [author-test] | PASS | 1 author tests selected by -k 'delegation or narrow': 1 passed, 75 deselected in 0.39s |
| PR14 | pramana | README:109 | The frozen instruments match their signed lock file, and the freeze tag verifies against the trust root [probe] | PASS | 49 locked files, mismatched: none; freeze-instruments-2026-12-12 signature: Good |
