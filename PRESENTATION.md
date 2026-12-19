# Presentation — Incident Intelligence Agent (Level 1)
1. **Problem** — Abnormal signal, engineer digs alerts/logs/configs/deploys by hand.
2. **Thesis** — Advisor, never operator. Read-only by construction; no write tool exists.
3. **Architecture** — Simulator → 5 read-only tools → hypothesis-scoring diagnosis → SHA-256 ledger → dashboard.
4. **Live walkthrough** — schema_drift: rows -62% → log schema_mismatch → deploy rename → cited root cause, 100% support.
5. **False alarm** — 3-min spike self-recovered; agent says no fault, no action. Most teams skip this.
6. **Scoring** — 4/4 seeded scenarios correct vs ground truth, incl. false alarm; every claim cited.
7. **Safety** — PermissionError on any non-registry tool; tamper-evident ledger; human approval gate.
8. **Level 2** — Remediation recommendation (risk/impact/validation/rollback) + approval package, still no execution.
Team Mayank Sen: R Mayank Sen + Akshay. Demo: `python3 server.py` → localhost:8000.
