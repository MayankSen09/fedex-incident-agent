"""Simulated live data platform: ingestion -> transform -> warehouse -> dashboard.
Deterministic, seeded incidents with known ground truth for scoring."""
from dataclasses import dataclass, asdict

DEPENDENCIES={"dashboard":["warehouse"],"warehouse":["transform"],"transform":["ingestion"],"ingestion":["source_api"],"source_api":[]}

@dataclass
class Evidence:
    id:str; kind:str; node:str; ts:str; summary:str; value:object=None

SCENARIOS={
 "schema_drift":{
  "alert":{"node":"warehouse","signal":"row_count_drop","severity":"high","onset":"10:42","detail":"Warehouse rows -62% vs 7d baseline"},
  "ground_truth":"Upstream source_api renamed column customer_id -> cust_id; transform silently dropped rows failing schema check.",
  "evidence":[
   Evidence("ev-sd-1","metric","warehouse","10:42","row_count 3800 vs baseline 10000 (-62%)",-62),
   Evidence("ev-sd-2","log","transform","10:31","WARN schema_mismatch: expected customer_id, got cust_id; 6200 rows quarantined"),
   Evidence("ev-sd-3","deploy","source_api","10:28","Deploy v482: rename customer_id to cust_id (no migration notice)"),
   Evidence("ev-sd-4","metric","ingestion","10:42","ingested_rows normal (10000), so source volume is healthy",0),
   Evidence("ev-sd-5","config","transform","09:00","No transform config change in last 24h")]},
 "ingestion_lag":{
  "alert":{"node":"dashboard","signal":"freshness_slo_breach","severity":"high","onset":"11:15","detail":"Dashboard data 94 min stale, SLO 15 min"},
  "ground_truth":"source_api stalled (connection pool exhausted); ingestion received no new batches, downstream went stale.",
  "evidence":[
   Evidence("ev-il-1","metric","dashboard","11:15","freshness lag 94 min vs SLO 15 min",94),
   Evidence("ev-il-2","metric","ingestion","10:20","ingested_rows = 0 since 10:20",0),
   Evidence("ev-il-3","log","source_api","10:19","ERROR connection pool exhausted (50/50), requests queuing"),
   Evidence("ev-il-4","metric","transform","11:15","transform idle, no errors; waiting on input"),
   Evidence("ev-il-5","deploy","dashboard","08:00","No dashboard deploy today")]},
 "bad_config":{
  "alert":{"node":"warehouse","signal":"null_rate_spike","severity":"medium","onset":"14:40","detail":"Null rate in orders.amount 0.2% -> 18%"},
  "ground_truth":"Config deploy at 14:00 lowered validation threshold / enabled allow_null_amount, letting null amounts through transform.",
  "evidence":[
   Evidence("ev-bc-1","metric","warehouse","14:40","null_rate orders.amount 18% vs 0.2% baseline",18),
   Evidence("ev-bc-2","config","transform","14:00","Config v91: allow_null_amount=false -> true"),
   Evidence("ev-bc-3","log","transform","14:01","INFO validation relaxed: null amount rows passing"),
   Evidence("ev-bc-4","metric","ingestion","14:40","source null rate unchanged 0.2%",0.2),
   Evidence("ev-bc-5","deploy","source_api","09:30","No source deploy in window")]},
 "false_alarm":{
  "alert":{"node":"dashboard","signal":"latency_spike","severity":"low","onset":"16:05","detail":"Dashboard p95 latency 2.1s vs 400ms for 3 minutes"},
  "ground_truth":"One-off latency spike self-recovered in 3 minutes; no fault. Correct verdict: false alarm, no action.",
  "evidence":[
   Evidence("ev-fa-1","metric","dashboard","16:05","p95 latency 2100ms for 3 min, then 410ms",2100),
   Evidence("ev-fa-2","metric","warehouse","16:08","query latency back to baseline, error rate 0%"),
   Evidence("ev-fa-3","log","ingestion","16:00","No errors, no lag, row counts normal"),
   Evidence("ev-fa-4","config","transform","16:00","No config/deploy change in preceding 2h"),
   Evidence("ev-fa-5","metric","dashboard","16:10","All SLOs green for 5 consecutive minutes")]},
}

def list_scenarios(): return list(SCENARIOS)
def get_alert(s): return SCENARIOS[s]["alert"]
def get_evidence(s,kind=None,node=None):
    ev=SCENARIOS[s]["evidence"]
    return [asdict(e) for e in ev if (kind is None or e.kind==kind) and (node is None or e.node==node)]
def ground_truth(s): return SCENARIOS[s]["ground_truth"]
