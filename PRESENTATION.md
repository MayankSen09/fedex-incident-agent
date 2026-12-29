# Presentation — Incident Intelligence Agent (Level 2, Complete Solution)
Team Mayank Sen: R Mayank Sen + Akshay. Level 1: Shortlisted, Rank 1, score 5.
Level 2 submit by 29 Dec 2026, 11:59 PM IST: GitHub repo link + Presentation link.
Demo video (3-5 min) linked inside this presentation / repo. Final: 5 Jan 2027, IIT Madras.

1. **Problem** — Abnormal signal on a live data platform; an engineer digs alerts, logs,
   configs and deploys by hand while dashboards go stale.
2. **Thesis** — Advisor, never operator. Read-only by construction: no write tool exists
   in the registry, so the agent structurally cannot mutate any system.
3. **Architecture** — Simulator (ingestion → transform → warehouse → dashboard) → 5
   read-only tools → hypothesis-scoring diagnosis → remediation + approval package →
   SHA-256 chained evidence ledger → dashboard.
4. **Diagnosis** — Scores evidence patterns, not scenario names or evidence IDs, and
   never reads simulator ground truth. Every root-cause claim cites evidence IDs;
   ruled-out hypotheses are listed. Weak evidence returns explicit "inconclusive"
   with the missing evidence named, instead of guessing.
5. **Live walkthrough: schema_drift** — Rows -62% → log `schema_mismatch`
   (expected customer_id, got cust_id) → deploy renamed the field → cited root cause.
6. **Approval package (Level 2)** — For each incident: recommended fix, risks,
   downstream blast radius, validation checks, rollback plan, in JSON + Markdown.
   Gate: STOP. A human must approve / reject / send back. The agent executes nothing.
7. **False alarm** — 3-minute spike self-recovered; package says no fault, no action.
   Knowing when to do nothing is part of the solution.
8. **Proof** — Seeded scenarios 4/4; tests 8/8 including an unseen schema-drift
   incident (new IDs/wording) and a weak-evidence inconclusive case.
   Run: `python3 -m unittest discover -s tests -v`
9. **Safety** — Synthetic data only, no proprietary FedEx data/systems, open tools
   only, AI usage declared in `docs/USAGE_DECLARATION.md`, tamper-evident ledger.
10. **Ask** — Judge the complete loop: detect → diagnose with citations → recommend
    remediation → human approval gate. Demo: `python3 server.py` → localhost:8000,
    or `python3 agent.py package schema_drift`.
