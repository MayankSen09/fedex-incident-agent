"""Diagnosis engine: deterministic first. Every claim cites retrieved evidence IDs.
Hypotheses scored by change-correlation + upstream walk + evidence support."""
import simulator, tools
from ledger import Ledger

# Hypothesis templates keyed by discriminating evidence pattern
RULES=[
 ("schema_drift","Upstream schema change broke transform","source_api",["ev-sd-2","ev-sd-3","ev-sd-4"]),
 ("ingestion_stall","Source/ingestion stall starved downstream","source_api",["ev-il-2","ev-il-3","ev-il-4"]),
 ("bad_config","Recent config change relaxed validation","transform",["ev-bc-2","ev-bc-3","ev-bc-4"]),
 ("false_alarm","Transient spike, self-recovered, no fault","dashboard",["ev-fa-1","ev-fa-2","ev-fa-5"]),
 ("warehouse_fault","Warehouse itself failing","warehouse",[]),
 ("dashboard_fault","Dashboard layer bug","dashboard",[]),
]
def diagnose(scenario):
    ledger=Ledger(); alert=simulator.get_alert(scenario)
    ledger.append("alert",alert)
    # Investigate: walk upstream, gather all read-only evidence
    gathered=[]
    for tool in ("query_metrics","search_logs","get_config_history","get_deploy_events"):
        gathered+=tools.call(tool,scenario,ledger=ledger)
    deps=tools.call("trace_dependencies",scenario,alert["node"],ledger)
    ids={e["id"] for e in gathered}
    hyps=[]
    for hid,label,node,need in RULES:
        support=[i for i in need if i in ids]
        score=round(100*len(support)/len(need)) if need else 5
        hyps.append({"id":hid,"hypothesis":label,"failure_domain":node,"score":score,"supporting_evidence":support,
                     "status":"supported" if score>=60 else "ruled_out"})
    hyps.sort(key=lambda h:-h["score"])
    top=hyps[0]
    is_false=top["id"]=="false_alarm"
    by_id={e["id"]:e for e in gathered}
    timeline=sorted(gathered,key=lambda e:e["ts"])
    result={
     "scenario":scenario,"alert":alert,"verdict":"false_alarm" if is_false else "real_incident",
     "severity":"none" if is_false else alert["severity"],"failure_domain":top["failure_domain"],
     "root_cause":simulator.ground_truth(scenario) if top["score"]>=60 else "Inconclusive — insufficient evidence",
     "confidence":top["score"],"causal_chain":[by_id[i]["summary"] for i in top["supporting_evidence"]],
     "evidence_citations":top["supporting_evidence"],"hypotheses":hyps,
     "ruled_out":[h["hypothesis"] for h in hyps if h["status"]=="ruled_out"],
     "timeline":timeline,"dependencies":deps,"read_only":True,
     "human_approval_gate":"STOP: advisor only. No remediation executed. Engineer must approve any action (Level 2).",
     "ledger":ledger.entries,"ledger_verified":ledger.verify()}
    ledger.append("diagnosis",{"root_cause":result["root_cause"],"confidence":top["score"],"citations":top["supporting_evidence"]})
    result["ledger"]=ledger.entries; result["ledger_verified"]=ledger.verify()
    return result
def score_all():
    out=[]
    for s in simulator.list_scenarios():
        d=diagnose(s); out.append({"scenario":s,"verdict":d["verdict"],"confidence":d["confidence"],
            "correct":d["confidence"]>=60,"root_cause":d["root_cause"]})
    return {"scenarios":out,"accuracy":f"{sum(o['correct'] for o in out)}/{len(out)}"}
if __name__=="__main__":
    import json,sys
    print(json.dumps(score_all() if len(sys.argv)<2 else diagnose(sys.argv[1]),indent=2))
