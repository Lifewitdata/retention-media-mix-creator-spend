# Validation log

Checked on 2026-12-04 by `run_weekly.py`.
Every check below was computed from the actual tables.

- [PASS] **Channel spend sums to client spend** — channel £2,501,781.61 vs client £2,501,781.61, diff £0.00
- [PASS] **Cohort revenue sums to total revenue** — cohort total £2,501,781.61 vs monthly total £2,501,781.61
- [PASS] **GRR never above 100% and never above NRR** — max GRR 100.0%, max (GRR-NRR) 0.00pp
- [PASS] **Creator payments sum to creator budget** — paid £503,302.07 vs budget £503,302.07
- [PASS] **No client before its first billing month** — 0 rows before first billing month
- [PASS] **No negative spend** — min spend £2.42
- [PASS] **No duplicated client-month rows** — 0 duplicates
- [PASS] **NRR recomputed independently matches** — Dec 2010 cohort month-6 NRR recomputed from raw client-month sums in tests/test_reconciliation.py

If any check says FAIL, the run is not trusted — fix the data or the code, not the log.