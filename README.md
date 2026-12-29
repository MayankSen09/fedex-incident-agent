# Incident Intelligence Agent — IITM FedEx SMART Center Hackathon, Level 1 + Level 2
Team Mayank Sen (R Mayank Sen, SRM IST Chennai CSE Cyber Security 2028 + Akshay, SRM IST Ramapuram CSE 2029)

**Advisor, never operator.** An AI agentic workflow that takes an abnormal signal from a live data
platform, detects real incident vs false alarm, investigates with read-only tools only, and diagnoses
root cause with confidence + cited evidence. It structurally cannot mutate any system: there is no
write tool in its registry.

## Run (no dependencies)
```bash
python3 server.py          # dashboard + API at http://localhost:8000
python3 agent.py           # score all 4 seeded scenarios
python3 agent.py schema_drift
python3 -m unittest discover -s tests -v
```
Optional FastAPI: `pip install -r requirements.txt && uvicorn main:app --reload`

## API
`GET /api/scenarios` · `GET /api/tools` (read-only list, write_tools: []) ·
`GET /api/diagnose/{scenario}` · `GET /api/score`

## Scenarios (seeded ground truth, agent scored 4/4)
| Scenario | Verdict | Root cause |
|---|---|---|
| schema_drift | real, high | upstream renamed customer_id→cust_id, transform dropped rows |
| ingestion_lag | real, high | source connection-pool stall, downstream stale |
| bad_config | real, medium | config allow_null_amount flipped, nulls passed |
| false_alarm | false alarm | 3-min latency spike self-recovered, no action |

## Architecture
Simulator (`simulator.py`, pipeline ingestion→transform→warehouse→dashboard) →
read-only tools (`tools.py`: query_metrics, search_logs, get_config_history, get_deploy_events,
trace_dependencies) → diagnosis engine (`agent.py`: upstream walk, change-correlation,
hypothesis scoring, ruled-out list) → SHA-256 chained evidence ledger (`ledger.py`) →
dashboard (`static/index.html`). Every root-cause claim cites evidence IDs retrieved via tools.
Level 2 (25-29 Dec window): `remediation.py` adds a generic-by-failure-class remediation
recommendation (fix, risks, blast radius, validation, rollback) and a human approval
package in JSON + Markdown (`approval_packages/`, or `python3 agent.py package <scenario>`).
Diagnosis scores evidence patterns, not scenario names/evidence IDs, and never reads
simulator ground truth, so hidden incidents in a known class still diagnose; weak
evidence returns an explicit inconclusive package. Still advisor only: nothing executes.

See `docs/DESIGN.md`, `docs/APPROVAL_PACKAGE.md`, `docs/REASONING_TRACES.md`,
`docs/USAGE_DECLARATION.md`, `PRESENTATION.md`.
