# Human Approval Package (Level 1 output / Level 2 preview)
For each incident the agent packages for an engineer — and stops:
- Verdict (real/false alarm), severity, failure domain
- Root cause + causal chain, each step cited [evidence-id]
- Confidence % and ruled-out hypotheses with scores
- Timeline and dependency path
- Ledger hash chain proving what was observed, in order
- **Decision required from human:** approve / reject / send back any remediation.
  No remediation is executed by the agent in Level 1. Example packages: `traces/*.json`.
