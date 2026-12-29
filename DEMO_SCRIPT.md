# Demo video script — 3 to 5 minutes (target ~4:00)
Record screen + voice. Commands verified 25 Dec 2026. Do not claim anything not shown.

**0:00-0:30 — Hook**
"I'm Mayank, with Akshay. Level 1 we ranked 1. This is our Incident Intelligence
Agent: advisor, never operator. It investigates an abnormal signal with read-only
tools only, diagnoses root cause with cited evidence, and recommends a fix a human
must approve. It cannot execute anything: there is no write tool."

**0:30-1:15 — Dashboard**
Run: `python3 server.py` → open http://localhost:8000
Show the 4 scenarios. Say: "Synthetic pipeline: ingestion, transform, warehouse,
dashboard. Four seeded incidents, including a false alarm."

**1:15-2:15 — Real incident**
Run: `python3 agent.py package schema_drift`
Point at, in order: row count -62%, schema_mismatch log, deploy renaming
customer_id to cust_id, citations, ruled-out list.
Say: "Diagnosis scores evidence patterns, not scenario names, and never reads
ground truth, so a hidden incident in this class still diagnoses."

**2:15-3:00 — Approval package (Level 2)**
Scroll the same output: fix (alias/mapping + schema-contract test + replay),
risks, blast radius, validation, rollback, then the gate.
Say: "STOP: approve, reject, or send back. Nothing executes without a human."

**3:00-3:35 — False alarm**
Run: `python3 agent.py package false_alarm`
Say: "Spike self-recovered, SLOs green. Correct action is no action, and the
package says exactly that."

**3:35-4:00 — Proof + close**
Run: `python3 -m unittest discover -s tests -v`  (8/8)
Say: "Eight tests pass, including an unseen incident and a weak-evidence case
that returns inconclusive instead of guessing. AI usage is declared in the repo.
Thank you."
