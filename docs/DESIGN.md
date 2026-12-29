# Design Document
## Problem
On-call engineers manually dig through alerts, logs, configs and deploys to find why a data
platform signal went abnormal. Slow, inconsistent, and an autonomous agent that can *act* is dangerous.
## Thesis
Advisor, never operator. Read-only by construction (no write tool exists to call), every claim
cited to retrieved evidence, investigation itself tamper-evident via hash-chained ledger.
Same thesis as team lead's SentinelAI (pre-execution policy gate for AI agents), from the other side.
## Components
1. Simulator: deterministic pipeline + 4 seeded incidents with ground truth (incl. false alarm) so
   diagnosis quality is measurable, not vibes.
2. Read-only tool layer: 5 read tools; registry assertion + PermissionError on any other tool.
3. Diagnosis: dependency walk from alerting node, gather metrics/logs/config/deploys, score
   hypotheses by discriminating-evidence support, rule out unsupported ones, confidence = support %.
   Deterministic first; an LLM may only rephrase from cited evidence IDs (not required to run).
4. Evidence ledger: append-only SHA-256 chain over alert, tool calls, diagnosis; verify() replays it.
5. Dashboard: verdict, causal chain with citations, hypothesis table, timeline, ledger status.
## Safety
No mutation path, no credentials, simulated data only, human approval gate before any remediation.
## Limitations (honest)
Simulator is synthetic; hypothesis rules are hand-authored templates, not learned; confidence is
evidence-support ratio, not calibrated probability. Level 2: remediation recommendation + approval
package + live demo on a fresh problem.
