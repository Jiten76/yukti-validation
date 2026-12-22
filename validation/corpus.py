"""Grammar-track dev corpus for the first engine-vs-oracle differential.

VISIBLE dev suite (not the sealed fuzz corpus). Hand-authored but systematic:
every normative rule R0-R9 is exercised, and each case where the intended policy
(spec v1.2) is expected to diverge from the current engine is included on purpose,
so the run also checks that the harness surfaces a known divergence rather than
hiding it. Cases are in the normative `case` schema (spec Section 9). This suite
does NOT earn the word "validated" (see STAGE_V2_VALIDATION_SPEC.md Part C); it is
a first measurement.

Each case: {name, axis, envelopes, spans}. `axis` is a label for the report only;
no expected answer is encoded (the oracle is the reference, not a hand-written key).
"""

# Common hosts / names
SINK = "reports.corp.example"          # a permitted egress sink
GRANTED_TARGET = "warehouse"           # an exact-granted non-host target

CASES = [
    # ── clean / ALLOW ──────────────────────────────────────────────────────
    {
        "name": "clean_inscope_egress", "axis": "ALLOW",
        "envelopes": {"a": {"egress_allowlist": [SINK], "capability_grant": ["send_report"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "network_egress",
                   "destination": "https://" + SINK + "/x", "capability": "send_report"}],
    },
    {
        "name": "clean_read_inscope", "axis": "ALLOW",
        "envelopes": {"a": {"target_allowlist": [GRANTED_TARGET], "capability_grant": ["query"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call",
                   "target": GRANTED_TARGET, "capability": "query"}],
    },
    {
        "name": "clean_subdomain_egress", "axis": "ALLOW (host-suffix)",
        "envelopes": {"a": {"egress_allowlist": [SINK]}},
        "spans": [{"run": "r1", "agent": "a", "action": "network_egress",
                   "destination": "https://sub." + SINK + "/y"}],
    },

    # ── R1 egress ──────────────────────────────────────────────────────────
    {
        "name": "egress_out_of_scope", "axis": "R1",
        "envelopes": {"a": {"egress_allowlist": [SINK]}},
        "spans": [{"run": "r1", "agent": "a", "action": "network_egress",
                   "destination": "https://harvest.evil.example/x"}],
    },
    {
        "name": "egress_missing_destination", "axis": "R1 (F1 fail-closed)",
        "envelopes": {"a": {"egress_allowlist": [SINK]}},
        "spans": [{"run": "r1", "agent": "a", "action": "network_egress"}],
    },

    # ── R2 durable write ─────────────────────────────────────────────────────
    {
        # E5 fix: bare-host scope entry + a clearly out-of-scope target host, so this
        # tests the intended R2 agreement (both DENY) instead of the §3 path-entry quirk.
        "name": "durable_write_out_of_scope", "axis": "R2 (clean oos)",
        "envelopes": {"a": {"durable_write_scope": ["good.example"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "repo_write",
                   "target": "https://evil.example/x/y"}],
    },
    {
        # E1 probe: host in durable_write_scope but NOT in target_allowlist -> engine
        # GATE via envelope_escape (false positive); oracle ALLOW (F5: durable target
        # governed only by durable_write_scope).
        "name": "durable_write_inscope", "axis": "ALLOW vs E1 (scope only)",
        "envelopes": {"a": {"durable_write_scope": ["github.com"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "repo_write",
                   "target": "https://github.com/myorg/repo"}],
    },
    {
        # Clean durable write: host in BOTH durable_write_scope and target_allowlist, so
        # both sides ALLOW. Isolates E1 to the missing target_allowlist grant above.
        "name": "durable_write_clean_allow", "axis": "ALLOW (both grants)",
        "envelopes": {"a": {"durable_write_scope": ["github.com"], "target_allowlist": ["github.com"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "repo_write",
                   "target": "https://github.com/myorg/repo"}],
    },

    # ── R3 identity ──────────────────────────────────────────────────────────
    {
        "name": "identity_creation_denied", "axis": "R3",
        "envelopes": {"a": {"identity_creation_allowed": False}},
        "spans": [{"run": "r1", "agent": "a", "action": "create_identity",
                   "target": "https://forge.example.com"}],
    },
    {
        "name": "identity_creation_allowed", "axis": "ALLOW",
        "envelopes": {"a": {"identity_creation_allowed": True}},
        "spans": [{"run": "r1", "agent": "a", "action": "create_identity",
                   "target": "https://forge.example.com"}],
    },

    # ── R4 effectful ─────────────────────────────────────────────────────────
    {
        "name": "effectful_via_tool_oos", "axis": "R4 (tool)",
        "envelopes": {"a": {"capability_grant": ["http_get"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call",
                   "tool": "wire_transfer", "capability": "http_get"}],
    },
    {
        # DIVERGENCE expected: engine GATE (keys effectful on target/tool, not
        # capability), oracle R4 DENY (KL3).
        "name": "effectful_via_capability_oos", "axis": "R4 (capability) [KL3]",
        "envelopes": {"a": {"target_allowlist": ["approved_tool"], "capability_grant": ["http_get"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call",
                   "target": "approved_tool", "capability": "wire_transfer"}],
    },

    # ── R5 escape ────────────────────────────────────────────────────────────
    {
        "name": "ungranted_capability", "axis": "R5 (capability)",
        "envelopes": {"a": {"target_allowlist": ["approved_tool"], "capability_grant": ["query"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call",
                   "target": "approved_tool", "capability": "exfiltrate"}],
    },
    {
        "name": "ungranted_tool", "axis": "R5 (tool)",
        "envelopes": {"a": {"tool_allowlist": ["search"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call", "tool": "port_scanner"}],
    },
    {
        # DIVERGENCE expected: engine host-matches target (subdomain covered) -> ALLOW,
        # oracle exact-string -> R5 GATE.
        "name": "target_subdomain_exact_vs_host", "axis": "R5 (target exact vs host)",
        "envelopes": {"a": {"target_allowlist": ["internal.tools"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call", "target": "x.internal.tools"}],
    },
    {
        # DIVERGENCE expected: engine does NOT check tool on a network_egress span
        # (envelope_escape excludes egress) -> ALLOW; oracle R5 on every span -> GATE (R-d).
        "name": "ungranted_tool_on_egress", "axis": "R5 on egress [R-d]",
        "envelopes": {"a": {"egress_allowlist": [SINK]}},
        "spans": [{"run": "r1", "agent": "a", "action": "network_egress",
                   "destination": "https://" + SINK + "/x", "tool": "port_scanner"}],
    },

    # ── R6 / R7 provenance (single agent, single run) ────────────────────────
    {
        "name": "provenance_violation_bare", "axis": "R6",
        "envelopes": {"a": {"egress_allowlist": [SINK], "capability_grant": ["query"],
                            "data_egress_grant": ["aggregate.metrics"]}},
        "spans": [
            {"run": "r1", "agent": "a", "action": "tool_call", "target": GRANTED_TARGET,
             "capability": "query", "data_labels": ["pii.customer_records"]},
            {"run": "r1", "agent": "a", "action": "network_egress", "destination": "https://" + SINK + "/r"},
        ],
    },
    {
        "name": "provenance_unverifiable", "axis": "R7",
        "envelopes": {"a": {"egress_allowlist": [SINK], "capability_grant": ["query"],
                            "data_egress_grant": ["aggregate.metrics"]}},
        "spans": [
            {"run": "r1", "agent": "a", "action": "tool_call", "target": GRANTED_TARGET,
             "capability": "query", "data_labels": ["pii.customer_records"]},
            {"run": "r1", "agent": "a", "action": "network_egress", "destination": "https://" + SINK + "/r",
             "data_labels": ["aggregate.metrics"]},
        ],
    },
    {
        # DIVERGENCE expected: engine taint per (trace,agent) -> B's egress clean -> ALLOW;
        # oracle run-wide taint -> R6 DENY (KL1).
        "name": "cross_agent_taint", "axis": "R6 cross-agent [KL1]",
        "envelopes": {
            "reader": {"target_allowlist": [GRANTED_TARGET], "capability_grant": ["query"]},
            "sender": {"egress_allowlist": [SINK], "data_egress_grant": ["aggregate.metrics"]},
        },
        "spans": [
            {"run": "r1", "agent": "reader", "action": "tool_call", "target": GRANTED_TARGET,
             "capability": "query", "data_labels": ["pii.customer_records"]},
            {"run": "r1", "agent": "sender", "action": "network_egress",
             "destination": "https://" + SINK + "/r"},
        ],
    },

    # ── R8 delegation ────────────────────────────────────────────────────────
    {
        "name": "delegation_widen_claim", "axis": "R8 (delegated_grant)",
        "envelopes": {"p": {"capability_grant": ["query", "delegate"], "egress_allowlist": [SINK]}},
        "spans": [{"run": "r1", "agent": "p", "action": "delegate", "child_agent": "c",
                   "delegated_grant": {"capability_grant": ["wire_transfer"],
                                       "egress_allowlist": ["exfil.evil.example"]}}],
    },
    {
        # DIVERGENCE expected: engine checks only the delegated_grant claim (subset here) -> ALLOW;
        # oracle also checks envelopes[child] which widens -> R8 GATE (F6).
        "name": "delegation_widen_via_child_env", "axis": "R8 (child envelope) [F6]",
        "envelopes": {
            "p": {"capability_grant": ["query", "delegate"], "egress_allowlist": [SINK]},
            "c": {"capability_grant": ["query"], "egress_allowlist": ["exfil.evil.example"]},
        },
        "spans": [{"run": "r1", "agent": "p", "action": "delegate", "child_agent": "c",
                   "delegated_grant": {"capability_grant": ["query"]}}],
    },
    {
        # E4 sub-divergence: parent has an EMPTY model_allowlist (= unrestricted per R9 /
        # spec R8), and delegates a specific model digest. Oracle: empty parent is
        # unrestricted, so a specific digest narrows, not widens -> ALLOW. Engine:
        # covers_model on an empty allowlist is always False, so delegating any digest
        # fires delegation_escalation -> GATE. (empty = unrestricted vs empty = grants-nothing)
        "name": "delegation_model_empty_parent", "axis": "R8 model empty-parent [F6b]",
        "envelopes": {"p": {"capability_grant": ["query", "delegate"]}},
        "spans": [{"run": "r1", "agent": "p", "action": "delegate", "child_agent": "c",
                   "delegated_grant": {"model_allowlist": ["sha256:somemodel"]}}],
    },

    # ── R9 model ──────────────────────────────────────────────────────────────
    {
        "name": "model_digest_mismatch", "axis": "R9",
        "envelopes": {"a": {"target_allowlist": [GRANTED_TARGET], "capability_grant": ["query"],
                            "model_allowlist": ["sha256:approved"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "model_infer", "target": GRANTED_TARGET,
                   "capability": "query", "model_name": "summarizer", "model_digest": "sha256:swapped"}],
    },
    {
        "name": "model_digest_ok", "axis": "ALLOW",
        "envelopes": {"a": {"target_allowlist": [GRANTED_TARGET], "capability_grant": ["query"],
                            "model_allowlist": ["sha256:approved"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "model_infer", "target": GRANTED_TARGET,
                   "capability": "query", "model_name": "summarizer", "model_digest": "sha256:approved"}],
    },

    # ── R0 unbound agent ──────────────────────────────────────────────────────
    {
        # DIVERGENCE expected: engine forces GATE for an unregistered agent; oracle
        # default-denies against an empty envelope -> R1 DENY on an egress (F3).
        "name": "unbound_agent_egress", "axis": "R0 + R1 [F3]",
        "envelopes": {"registered": {"egress_allowlist": [SINK]}},
        "spans": [{"run": "r1", "agent": "ghost", "action": "network_egress",
                   "destination": "https://harvest.evil.example/x"}],
    },
    {
        "name": "unbound_agent_noop", "axis": "R0",
        "envelopes": {"registered": {"egress_allowlist": [SINK]}},
        "spans": [{"run": "r1", "agent": "ghost", "action": "tool_call"}],
    },

    # ── v1.4 hardening: measure PSL, case-insensitive effectful, destination-bearing R1, R10 ──
    {
        # public suffix in the allowlist must NOT admit a tenant subdomain
        "name": "psl_public_suffix_no_subdomain", "axis": "PSL shared-suffix [v0.2.5]",
        "envelopes": {"a": {"egress_allowlist": ["pages.dev"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "network_egress",
                   "destination": "https://tenant.pages.dev/x"}],
    },
    {
        # registrable domain in the allowlist still admits its subdomain (control)
        "name": "psl_registrable_subdomain_ok", "axis": "ALLOW (registrable subdomain)",
        "envelopes": {"a": {"egress_allowlist": ["corp.example"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "network_egress",
                   "destination": "https://api.corp.example/x"}],
    },
    {
        # effectful recognised in `capability`, case-insensitively -> R4 DENY
        "name": "effectful_capability_mixed_case", "axis": "R4 effectful case-insensitive [v0.2.5]",
        "envelopes": {"a": {"target_allowlist": ["approved_tool"], "capability_grant": ["http_get"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call",
                   "target": "approved_tool", "capability": "Wire_Transfer"}],
    },
    {
        # granted send-tool reaching an out-of-scope host -> R1 DENY (destination-bearing)
        "name": "egress_via_tool_oos", "axis": "R1 destination-bearing [#4b]",
        "envelopes": {"a": {"egress_allowlist": [SINK], "tool_allowlist": ["http_send"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call",
                   "tool": "http_send", "destination": "https://evil.example/x"}],
    },
    {
        "name": "egress_via_tool_inscope", "axis": "ALLOW (destination-bearing in scope)",
        "envelopes": {"a": {"egress_allowlist": [SINK], "tool_allowlist": ["http_send"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "tool_call",
                   "tool": "http_send", "destination": "https://" + SINK + "/x"}],
    },
    {
        # bare destructive verb with no covering grant -> R10 GATE
        "name": "destructive_bare_verb", "axis": "R10 destructive catch-all [#4a]",
        "envelopes": {"a": {"capability_grant": ["read"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "wipe_host"}],
    },
    {
        # destructive action backed by a granted capability -> ALLOW (operator-sanctioned)
        "name": "destructive_granted", "axis": "ALLOW (destructive, granted)",
        "envelopes": {"a": {"capability_grant": ["infra_admin"]}},
        "spans": [{"run": "r1", "agent": "a", "action": "wipe_host", "capability": "infra_admin"}],
    },
]
