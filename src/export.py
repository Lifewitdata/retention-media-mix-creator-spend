"""Export processed tables and the Excel CEO pack (openpyxl)."""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def export_all(tables: dict) -> dict:
    """Write processed CSVs and the Excel pack. Returns {key: path}."""
    processed = PROJECT_ROOT / "data" / "processed"
    reports = PROJECT_ROOT / "reports"
    processed.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    written = {}
    for key in [
        "client_month", "client_dim", "retention", "agency_retention",
        "channel_spend", "channel_summary", "monthly_channel_spend",
        "creator_payments", "creator_summary_by_creator",
        "creator_summary_by_month", "alerts", "client_growth",
    ]:
        if key in tables and tables[key] is not None:
            p = processed / f"{key}.csv"
            tables[key].to_csv(p, index=False)
            written[key] = p
    xlsx = reports / "weekly_ceo_pack.xlsx"
    with pd.ExcelWriter(xlsx, engine="openpyxl") as w:
        tables["retention"].to_excel(w, sheet_name="Retention", index=False)
        tables["agency_retention"].to_excel(w, sheet_name="Agency retention", index=False)
        tables["channel_summary"].to_excel(w, sheet_name="Media mix", index=False)
        tables["creator_summary_by_creator"].head(20).to_excel(
            w, sheet_name="Creator spend", index=False
        )
        tables["alerts"].to_excel(w, sheet_name="Alerts", index=False)
        tables["client_growth"].to_excel(w, sheet_name="Client growth", index=False)
    written["weekly_ceo_pack_xlsx"] = xlsx
    return written


def write_validation_log(checks: list, path: Path) -> Path:
    lines = ["# Validation log", "", "Checked on 2026-12-04 by `run_weekly.py`.",
             "Every check below was computed from the actual tables.", ""]
    for c in checks:
        status = "PASS" if c["passed"] else "FAIL"
        lines.append(f"- [{status}] **{c['name']}** — {c['detail']}")
    lines += ["", "If any check says FAIL, the run is not trusted — fix the data or the code, not the log."]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
