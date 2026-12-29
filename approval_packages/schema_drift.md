# Approval package: schema_drift (real_incident, severity high)

**Root cause:** Upstream schema change broke transform. Evidence: WARN schema_mismatch: expected customer_id, got cust_id; 6200 rows quarantined; row_count 3800 vs baseline 10000 (-62%); Deploy v482: rename customer_id to cust_id (no migration notice)
**Evidence support:** 100% (Evidence-support ratio, not a calibrated probability.)
**Citations:** ev-sd-2, ev-sd-1, ev-sd-3

## Causal chain
- WARN schema_mismatch: expected customer_id, got cust_id; 6200 rows quarantined
- row_count 3800 vs baseline 10000 (-62%)
- Deploy v482: rename customer_id to cust_id (no migration notice)

## Ruled out
- Recent config change relaxed validation
- Warehouse itself failing
- Dashboard layer bug
- Source/ingestion stall starved downstream
- Transient spike, self-recovered, no fault

## Recommended remediation (not executed)
- **Fix:** Add a backward-compatible alias/mapping for the renamed field in the transform, add an upstream schema-contract test, and replay quarantined rows in order.
- **Risks:** Alias may mask a second breaking change; replay can double-count if rows were partially loaded.
- **Blast radius (downstream):** dashboard, ingestion, transform, warehouse
- **Validation:** Row counts return to baseline, quarantine drains to zero, contract test passes on the new schema.
- **Rollback:** Remove the alias and re-quarantine replayed rows by ingestion batch id.

**Gate:** STOP: advisor only. A human engineer must approve, reject, or send back this package. The agent executes nothing.
**Decision required:** approve / reject / send_back
