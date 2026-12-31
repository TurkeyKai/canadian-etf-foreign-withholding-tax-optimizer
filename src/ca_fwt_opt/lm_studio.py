"""Zero-dependency local LM Studio Canadian ETF Asset-Location & FWT Advisor."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import AssetLocationComparison


@dataclass(frozen=True)
class AssetLocationMemo:
    """Structured Canadian cross-border ETF tax memo from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(comp: AssetLocationComparison) -> str:
    return (
        f"Canadian ETF Foreign Withholding Tax & Asset-Location Brief (Deterministic Offline Fallback)\n"
        f"- Annual Tax Leak Reduction: Cuts unrecoverable foreign withholding drag from C${comp.naive_annual_drag_dollars:,.0f}/yr "
        f"to C${comp.optimized_annual_drag_dollars:,.0f}/yr (saving C${comp.annual_tax_saved_dollars:,.0f}/yr).\n"
        f"- 25-Year Compounding Impact: Eliminating silent L1/L2 withholding drag preserves ~C${comp.compounded_25y_wealth_saved:,.0f} "
        f"in long-term retirement wealth.\n"
        f"- Golden Rule (Article XVIII): Hold US-listed ETFs (VTI/VOO) inside your RRSP via Norbert's Gambit (0% IRS drag), "
        f"and keep Canadian equities (XIC/VCN) inside your TFSA.\n"
        f"- Wrapper Trap: Never hold US-listed International ETFs inside a Canadian wrapper in registered accounts (double L1+L2 drag)."
    )


def generate_asset_location_memo(
    comp: AssetLocationComparison,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> AssetLocationMemo:
    """Query local LM Studio for a Canadian ETF asset-location & treaty brief."""
    url = base_url.rstrip("/") + "/chat/completions"
    prompt = (
        "You are a Canadian Tax-Efficient ETF Portfolio Advisor (CFP/CFA). Write a concise 4-bullet asset-location memo:\n"
        f"Naive FWT Drag=C${comp.naive_annual_drag_dollars:,.0f}/yr, Optimized=C${comp.optimized_annual_drag_dollars:,.0f}/yr\n"
        f"Annual Tax Saved=C${comp.annual_tax_saved_dollars:,.0f}/yr, 25Y Compounded Wealth Saved=C${comp.compounded_25y_wealth_saved:,.0f}"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a Canadian Cross-Border ETF Tax & Asset-Location Specialist."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return AssetLocationMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return AssetLocationMemo(source="offline_fallback", model="deterministic-ca-etf", memo=_offline_fallback(comp))
