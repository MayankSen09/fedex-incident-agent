# Reasoning Traces
Full machine-readable traces (alert → tool calls → hypotheses → diagnosis → ledger) in `traces/`:
schema_drift.json, ingestion_lag.json, bad_config.json, false_alarm.json.
Regenerate: `python3 -c "import json,agent;print(json.dumps(agent.diagnose('schema_drift'),indent=2))"`
Each trace lists every read-only tool call in the ledger with evidence IDs returned, hypothesis
scores, ruled-out hypotheses, and final cited root cause.
