"""Level 2: remediation recommendation + human approval package.

Generic by failure class (never by scenario name), so hidden incidents in a
known class still get a package, and an unknown/weak-evidence incident gets
an explicit "insufficient evidence" package instead of a confident guess.
Advisor only: this module recommends, it executes nothing.
"""

# failure_class -> (proposed fix, risks, validation, rollback)
PLAYBOOK = {
    "schema_drift": (
        "Add a backward-compatible alias/mapping for the renamed field in the transform, "
        "add an upstream schema-contract test, and replay quarantined rows in order.",
        "Alias may mask a second breaking change; replay can double-count if rows were partially loaded.",
        "Row counts return to baseline, quarantine drains to zero, contract test passes on the new schema.",
        "Remove the alias and re-quarantine replayed rows by ingestion batch id."),
    "ingestion_stall": (
        "Relieve the stalled source/ingestion bottleneck (e.g. connection-pool limit or stuck consumer), "
        "then replay missed batches in original order.",
        "Raising limits can overload the source; out-of-order replay can corrupt aggregates.",
        "Ingested rows resume, freshness lag returns under SLO, no duplicate batch ids.",
        "Restore previous pool/consumer config; replay is idempotent by batch id, so no data rollback needed."),
    "bad_config": (
        "Revert the validation-relaxing config change, then backfill or quarantine rows that passed under it.",
        "Revert may reject legitimate rows the change was meant to allow; backfill cost on large windows.",
        "Null/invalid rate returns to baseline, quarantined rows are accounted for, config version is the reverted one.",
        "Re-applying the config is possible but not recommended without a data-quality guardrail; state that to the approver."),
    "false_alarm": (
        "No remediation. Doing nothing is the correct action; keep monitoring for recurrence.",
        "Acting on a self-recovered spike risks causing the outage it claims to fix.",
        "SLOs stay green for the agreed observation window; no error-rate or lag recurrence.",
        "Not applicable: nothing was changed."),
}
UNKNOWN = (
    "No remediation proposed: evidence is too weak to recommend a safe fix. "
    "Collect the missing evidence listed in this package first.",
    "Acting on weak evidence can worsen the incident and destroy diagnostic state.",
    "Re-run diagnosis once missing evidence is available; only then propose a fix.",
    "Not applicable: nothing was changed.")


def downstream_of(node, graph):
    """Nodes that depend (transitively) on `node`: the blast radius."""
    hit, frontier = [], [node]
    while frontier:
        cur = frontier.pop()
        for child, parents in graph.items():
            if cur in parents and child not in hit and child != node:
                hit.append(child); frontier.append(child)
    return sorted(hit)


def build_package(diagnosis):
    """Approval package (JSON-able dict) from a diagnosis dict."""
    cls = diagnosis.get("failure_class") or "unknown"
    weak = diagnosis["confidence"] < 60
    fix, risks, validation, rollback = UNKNOWN if weak else PLAYBOOK.get(cls, UNKNOWN)
    graph = (diagnosis.get("dependencies") or {}).get("graph", {})
    blast = downstream_of(diagnosis["failure_domain"], graph)
    return {
        "verdict": diagnosis["verdict"],
        "severity": diagnosis["severity"],
        "failure_class": cls,
        "failure_domain": diagnosis["failure_domain"],
        "root_cause": diagnosis["root_cause"],
        "confidence_evidence_support_pct": diagnosis["confidence"],
        "confidence_note": "Evidence-support ratio, not a calibrated probability.",
        "evidence_citations": diagnosis["evidence_citations"],
        "causal_chain": diagnosis["causal_chain"],
        "ruled_out": diagnosis["ruled_out"],
        "missing_evidence": diagnosis.get("missing_evidence", []),
        "remediation_recommendation": {
            "proposed_fix": fix,
            "risks": risks,
            "impact_blast_radius_downstream": blast,
            "validation": validation,
            "rollback": rollback,
            "executed_by_agent": False,
        },
        "human_approval_gate": "STOP: advisor only. A human engineer must approve, reject, or send back this package. The agent executes nothing.",
        "decision_required": ["approve", "reject", "send_back"],
        "ledger_verified": diagnosis["ledger_verified"],
    }


def render_markdown(pkg):
    r = pkg["remediation_recommendation"]
    lines = [
        f"# Approval package: {pkg['failure_class']} ({pkg['verdict']}, severity {pkg['severity']})",
        "",
        f"**Root cause:** {pkg['root_cause']}",
        f"**Evidence support:** {pkg['confidence_evidence_support_pct']}% ({pkg['confidence_note']})",
        f"**Citations:** {', '.join(pkg['evidence_citations']) or 'none'}",
        "",
        "## Causal chain",
        *[f"- {step}" for step in pkg["causal_chain"]],
        "",
        "## Ruled out",
        *[f"- {h}" for h in pkg["ruled_out"]],
    ]
    if pkg["missing_evidence"]:
        lines += ["", "## Missing evidence", *[f"- {m}" for m in pkg["missing_evidence"]]]
    lines += [
        "",
        "## Recommended remediation (not executed)",
        f"- **Fix:** {r['proposed_fix']}",
        f"- **Risks:** {r['risks']}",
        f"- **Blast radius (downstream):** {', '.join(r['impact_blast_radius_downstream']) or 'none'}",
        f"- **Validation:** {r['validation']}",
        f"- **Rollback:** {r['rollback']}",
        "",
        f"**Gate:** {pkg['human_approval_gate']}",
        f"**Decision required:** {' / '.join(pkg['decision_required'])}",
    ]
    return "\n".join(lines) + "\n"
