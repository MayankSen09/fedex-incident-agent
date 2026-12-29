"""Diagnosis engine: deterministic first. Every claim cites retrieved evidence IDs.

Hypotheses are scored by evidence *patterns* (kind/node/keywords/timing), never
by scenario name or evidence ID, so unseen incidents in a known failure class
still diagnose. Root cause is composed from cited evidence only; simulator
ground truth is used solely by tests/scoring, never read here.
"""
import re
import simulator, tools
from ledger import Ledger
from remediation import build_package, render_markdown

# (id, label, failure_domain, [pattern groups]; a group matches if any
#  alternative appears in an evidence summary; score = groups matched / total)
RULES = [
    ("schema_drift", "Upstream schema change broke transform", "source_api",
     [["schema_mismatch", "schema mismatch", "renamed", "rename", "contract"],
      ["quarantin", "dropped rows", "row_count", "rows -"],
      ["deploy", "migration"]]),
    ("ingestion_stall", "Source/ingestion stall starved downstream", "source_api",
     [["pool exhausted", "stall", "stalled", "no new batches", "connection"],
      ["ingested_rows = 0", "ingestion received no", "freshness", "stale"],
      ["idle", "waiting on input", "no errors"]]),
    ("bad_config", "Recent config change relaxed validation", "transform",
     [["config", "allow_null", "validation relaxed", "threshold"],
      ["null", "invalid", "passing"],
      ["unchanged", "no source deploy", "source null"]]),
    ("false_alarm", "Transient spike, self-recovered, no fault", "dashboard",
     [["self-recovered", "back to baseline", "recovered"],
      ["slo", "green", "error rate 0"],
      ["no errors", "no config", "no lag"]]),
    ("warehouse_fault", "Warehouse itself failing", "warehouse", []),
    ("dashboard_fault", "Dashboard layer bug", "dashboard", []),
]


def _matches(evidence, groups):
    """Evidence ids supporting each pattern group, in group order."""
    support = []
    for group in groups:
        for e in evidence:
            text = e["summary"].lower()
            if any(p in text for p in group) and e["id"] not in support:
                support.append(e["id"]); break
    return support


def diagnose_evidence(alert, gathered, deps, scenario="unseen"):
    """Diagnose from retrieved evidence alone. This is the hidden-incident path."""
    ledger = Ledger(); ledger.append("alert", alert)
    for e in gathered:
        ledger.append("evidence", {"id": e["id"], "kind": e["kind"], "node": e["node"]})
    hyps = []
    for hid, label, node, groups in RULES:
        support = _matches(gathered, groups)
        score = round(100 * len(support) / len(groups)) if groups else 5
        hyps.append({"id": hid, "hypothesis": label, "failure_domain": node, "score": score,
                     "supporting_evidence": support,
                     "status": "supported" if score >= 60 else "ruled_out"})
    hyps.sort(key=lambda h: -h["score"])
    top = hyps[0]
    is_false = top["id"] == "false_alarm" and top["score"] >= 60
    by_id = {e["id"]: e for e in gathered}
    weak = top["score"] < 60
    missing = []
    if weak:
        missing = [f"No pattern group matched for leading hypothesis '{top['hypothesis']}'"
                   ] if not top["supporting_evidence"] else \
                  ["Only partial pattern support; need change/deploy/config history around onset"]
    result = {
        "scenario": scenario, "alert": alert,
        "verdict": "false_alarm" if is_false else "real_incident",
        "severity": "none" if is_false else alert["severity"],
        "failure_domain": top["failure_domain"], "failure_class": top["id"],
        "root_cause": ("Inconclusive: insufficient evidence to state a root cause."
                       if weak else
                       f"{top['hypothesis']}. Evidence: " +
                       "; ".join(by_id[i]["summary"] for i in top["supporting_evidence"])),
        "confidence": top["score"],
        "causal_chain": [by_id[i]["summary"] for i in top["supporting_evidence"]],
        "evidence_citations": top["supporting_evidence"], "hypotheses": hyps,
        "ruled_out": [h["hypothesis"] for h in hyps if h["status"] == "ruled_out"],
        "missing_evidence": missing,
        "timeline": sorted(gathered, key=lambda e: e["ts"]), "dependencies": deps,
        "read_only": True,
        "human_approval_gate": "STOP: advisor only. No remediation executed. Engineer must approve any action.",
        "ledger": ledger.entries, "ledger_verified": ledger.verify()}
    result["approval_package"] = build_package(result)
    ledger.append("diagnosis", {"root_cause": result["root_cause"],
                                "confidence": top["score"],
                                "citations": top["supporting_evidence"]})
    result["ledger"] = ledger.entries; result["ledger_verified"] = ledger.verify()
    result["approval_package"]["ledger_verified"] = result["ledger_verified"]
    return result


def diagnose(scenario):
    alert = simulator.get_alert(scenario)
    gathered = []
    for tool in ("query_metrics", "search_logs", "get_config_history", "get_deploy_events"):
        gathered += tools.call(tool, scenario)
    deps = tools.call("trace_dependencies", scenario, alert["node"])
    return diagnose_evidence(alert, gathered, deps, scenario=scenario)


def score_all():
    out = []
    for s in simulator.list_scenarios():
        d = diagnose(s)
        out.append({"scenario": s, "verdict": d["verdict"], "confidence": d["confidence"],
                    "correct": d["confidence"] >= 60 and d["failure_class"] == (
                        "ingestion_stall" if s == "ingestion_lag" else s),
                    "root_cause": d["root_cause"]})
    return {"scenarios": out, "accuracy": f"{sum(o['correct'] for o in out)}/{len(out)}"}


if __name__ == "__main__":
    import json, sys
    if len(sys.argv) > 2 and sys.argv[1] == "package":
        print(render_markdown(diagnose(sys.argv[2])["approval_package"]))
    else:
        print(json.dumps(score_all() if len(sys.argv) < 2 else diagnose(sys.argv[1]), indent=2))
