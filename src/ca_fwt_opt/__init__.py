"""Canadian Cross-Border ETF Foreign Withholding Tax & Asset-Location Optimizer."""

from .engine import (
    AssetLocationComparison,
    ETFDragRow,
    HoldingSpec,
    compare_asset_locations,
    compute_etf_withholding_drag,
    norberts_gambit_breakeven,
    sample_canadian_portfolio,
)
from .lm_studio import AssetLocationMemo, generate_asset_location_memo
from .report import render_fwt_report_html

__all__ = [
    "HoldingSpec",
    "ETFDragRow",
    "AssetLocationComparison",
    "compute_etf_withholding_drag",
    "compare_asset_locations",
    "norberts_gambit_breakeven",
    "sample_canadian_portfolio",
    "AssetLocationMemo",
    "generate_asset_location_memo",
    "render_fwt_report_html",
]
