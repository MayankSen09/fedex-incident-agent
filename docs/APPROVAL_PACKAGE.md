# Human Approval Package (Level 2)
For each incident the agent packages for an engineer — and stops:
- Verdict (real/false alarm), severity, failure domain
- Root cause + causal chain, each step cited [evidence-id]
- Confidence % and ruled-out hypotheses with scores
- Timeline and dependency path
- Ledger hash chain proving what was observed, in order
- **Decision required from human:** approve / reject / send back any remediation.
  No remediation is executed by the agent. Packages: `approval_packages/*.json` + `*.md`
  (fix, risks, blast radius, validation, rollback, approve/reject/send-back gate).
