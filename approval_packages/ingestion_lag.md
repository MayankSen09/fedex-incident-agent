# Approval package: ingestion_stall (real_incident, severity high)

**Root cause:** Source/ingestion stall starved downstream. Evidence: ERROR connection pool exhausted (50/50), requests queuing; freshness lag 94 min vs SLO 15 min; transform idle, no errors; waiting on input
**Evidence support:** 100% (Evidence-support ratio, not a calibrated probability.)
**Citations:** ev-il-3, ev-il-1, ev-il-4

## Causal chain
- ERROR connection pool exhausted (50/50), requests queuing
- freshness lag 94 min vs SLO 15 min
- transform idle, no errors; waiting on input

## Ruled out
- Upstream schema change broke transform
- Warehouse itself failing
- Dashboard layer bug
- Recent config change relaxed validation

## Recommended remediation (not executed)
- **Fix:** Relieve the stalled source/ingestion bottleneck (e.g. connection-pool limit or stuck consumer), then replay missed batches in original order.
- **Risks:** Raising limits can overload the source; out-of-order replay can corrupt aggregates.
- **Blast radius (downstream):** dashboard, ingestion, transform, warehouse
- **Validation:** Ingested rows resume, freshness lag returns under SLO, no duplicate batch ids.
- **Rollback:** Restore previous pool/consumer config; replay is idempotent by batch id, so no data rollback needed.

**Gate:** STOP: advisor only. A human engineer must approve, reject, or send back this package. The agent executes nothing.
**Decision required:** approve / reject / send_back
