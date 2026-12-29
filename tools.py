"""Read-only tool layer. There is deliberately NO write/mutate tool.
The agent is an advisor, never an operator — enforced by construction."""
import simulator
READ_ONLY_TOOLS={
 "query_metrics":lambda s,node=None: simulator.get_evidence(s,"metric",node),
 "search_logs":lambda s,node=None: simulator.get_evidence(s,"log",node),
 "get_config_history":lambda s,node=None: simulator.get_evidence(s,"config",node),
 "get_deploy_events":lambda s,node=None: simulator.get_evidence(s,"deploy",node),
 "trace_dependencies":lambda s,node=None: {"node":node,"upstream":simulator.DEPENDENCIES.get(node,[]),"graph":simulator.DEPENDENCIES},
}
FORBIDDEN=("write","update","delete","deploy","restart","apply","mutate","execute","rollback")
assert not any(name.split("_")[0] in FORBIDDEN for name in READ_ONLY_TOOLS), "write tool leaked into registry"
def call(tool,scenario,node=None,ledger=None):
    if tool not in READ_ONLY_TOOLS: raise PermissionError(f"Tool '{tool}' not in read-only registry. Agent cannot mutate systems.")
    result=READ_ONLY_TOOLS[tool](scenario,node)
    if ledger: ledger.append("tool_call",{"tool":tool,"scenario":scenario,"node":node,"evidence_ids":[r["id"] for r in result] if isinstance(result,list) else []})
    return result
