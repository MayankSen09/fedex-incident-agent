# Approval package: bad_config (real_incident, severity medium)

**Root cause:** Recent config change relaxed validation. Evidence: INFO validation relaxed: null amount rows passing; null_rate orders.amount 18% vs 0.2% baseline; source null rate unchanged 0.2%
**Evidence support:** 100% (Evidence-support ratio, not a calibrated probability.)
**Citations:** ev-bc-3, ev-bc-1, ev-bc-4

## Causal chain
- INFO validation relaxed: null amount rows passing
- null_rate orders.amount 18% vs 0.2% baseline
- source null rate unchanged 0.2%

## Ruled out
- Upstream schema change broke transform
- Warehouse itself failing
- Dashboard layer bug
- Source/ingestion stall starved downstream
- Transient spike, self-recovered, no fault

## Recommended remediation (not executed)
- **Fix:** Revert the validation-relaxing config change, then backfill or quarantine rows that passed under it.
- **Risks:** Revert may reject legitimate rows the change was meant to allow; backfill cost on large windows.
- **Blast radius (downstream):** dashboard, warehouse
- **Validation:** Null/invalid rate returns to baseline, quarantined rows are accounted for, config version is the reverted one.
- **Rollback:** Re-applying the config is possible but not recommended without a data-quality guardrail; state that to the approver.

**Gate:** STOP: advisor only. A human engineer must approve, reject, or send back this package. The agent executes nothing.
**Decision required:** approve / reject / send_back
