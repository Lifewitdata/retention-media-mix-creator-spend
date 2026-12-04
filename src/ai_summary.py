"""Claude weekly CEO summary. Claude ONLY — no other provider.

Two modes, and the mode is always stated in the output:
1. LIVE — ANTHROPIC_API_KEY is set in .env and the anthropic package
   is installed. The prompt in prompts/weekly_summary_v2.md is sent to
   Claude with the week's numbers, and the reply is saved. The output
   file says "LIVE CLAUDE SUMMARY" and names the model.
2. OFFLINE FALLBACK — no key, or no anthropic package, or the API call
   fails. A template summary is written from the same numbers instead,
   and the file says "OFFLINE FALLBACK — no live Claude call was made"
   at the top. It never claims Claude wrote it.

Every number in either mode comes from the tables passed in. Nothing
is invented. The v1 -> v2 change note is in prompts/CHANGE_NOTE.md.
"""

import os
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROMPTS = PROJECT_ROOT / "prompts"


def _load_prompt(name: str) -> str:
    path = PROMPTS / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _fallback_summary(context: dict) -> str:
    lines = [
        "OFFLINE FALLBACK — no live Claude call was made (no API key set).",
        "This summary was written from the numbers by a template, not by Claude.",
        "",
        f"Weekly CEO summary — {context['period']}",
        "",
        f"1. Retention: the {context['worst_cohort']} cohort retains "
        f"{context['worst_logo_m6']:.1f}% of its logos at month 6 "
        f"(NRR {context['worst_nrr_m6']:.1f}%, GRR {context['worst_grr_m6']:.1f}%). "
        f"The Dec 2010 cohort, the largest, has NRR "
        f"{context['dec_nrr_m6']:.1f}% at month 6 with logo retention "
        f"{context['dec_logo_m6']:.1f}% — expansion is hiding logo losses.",
        f"2. Concentration: {context['top_channel']} is "
        f"{context['top_share']*100:.1f}% of total spend "
        f"(HHI {context['hhi']:.2f}). Agency revenue is "
        f"£{context['agency_revenue']:,.0f} at a blended take rate of "
        f"{context['blended_take_rate']*100:.1f}%.",
        f"3. Creators: the top 10 creators take "
        f"{context['top10_share']*100:.1f}% of creator spend, and the "
        f"average price per creator is up {context['price_rise_3m']:.1f}% "
        f"over the last 3 months.",
        "",
        "Recommendations:",
        "1. Rebalance spend away from the top channel this week — no "
        "single channel should carry over half the spend.",
        "2. Call the largest clients in the weakest cohort before the "
        "next billing month; do not report NRR without logo retention.",
        "3. Cap new creator bookings at the rising average price until "
        "the top-10 concentration is reviewed.",
        "",
        "Set ANTHROPIC_API_KEY in .env to get a live Claude summary instead.",
    ]
    return "\n".join(lines)


def _live_summary(prompt: str, numbers: str, model: str = "claude-sonnet-4-5") -> str:
    """One Claude call. Raises on any failure so the caller can fall back."""
    import anthropic  # imported here so the module works without the package

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    message = client.messages.create(
        model=model,
        max_tokens=900,
        messages=[{"role": "user", "content": prompt + "\n\nNumbers:\n" + numbers}],
    )
    return message.content[0].text


def weekly_summary(context: dict, numbers_text: str) -> tuple[str, str]:
    """Returns (mode, text) where mode is 'live' or 'offline_fallback'."""
    prompt = _load_prompt("weekly_summary_v2.md")
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return "offline_fallback", _fallback_summary(context)
    try:
        text = _live_summary(prompt, numbers_text)
        return "live", "LIVE CLAUDE SUMMARY (model: claude-sonnet-4-5)\n\n" + text
    except Exception as exc:  # noqa: BLE001 — any API failure falls back
        fallback = _fallback_summary(context)
        return "offline_fallback", (
            f"OFFLINE FALLBACK — live Claude call failed ({exc}).\n" + fallback
        )
