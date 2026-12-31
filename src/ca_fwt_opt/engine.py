"""Pure-Python Canadian Cross-Border ETF Foreign Withholding Tax (L1/L2) & Asset-Location Engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class HoldingSpec:
    """ETF holding with wrapper structure & target Canadian account."""

    ticker: str
    market_value: float
    dividend_yield: float
    asset_region: str        # "CA", "US", "INTL"
    wrapper_structure: str   # "US_LISTED_US", "CAD_LISTED_US", "CAD_DIRECT_INTL", "CAD_WRAPPER_INTL", "CAD_CA"
    account: str             # "RRSP", "TFSA", "FHSA", "NON_REG"


@dataclass(frozen=True)
class ETFDragRow:
    """Exact unrecoverable Level-1 and Level-2 foreign withholding tax drag for one holding."""

    holding: HoldingSpec
    annual_dividends: float
    level1_unrecoverable_tax: float
    level2_unrecoverable_tax: float
    total_unrecoverable_drag_dollars: float
    drag_bps: float


@dataclass(frozen=True)
class AssetLocationComparison:
    """Comparison of Naive vs Tax-Optimized Asset Location & 25-year compounding impact."""

    naive_rows: list[ETFDragRow]
    optimized_rows: list[ETFDragRow]
    naive_annual_drag_dollars: float
    optimized_annual_drag_dollars: float
    annual_tax_saved_dollars: float
    compounded_25y_wealth_saved: float


def compute_etf_withholding_drag(h: HoldingSpec) -> ETFDragRow:
    """Compute exact unrecoverable Foreign Withholding Tax under Canada-US Treaty Article XVIII.

    Rules modeled (Justin Bender / PWL Capital methodology):
    - US-listed US ETF (e.g. VTI/VOO):
        * RRSP: 0% unrecoverable (Treaty exempt!)
        * TFSA/FHSA: 15% Level-1 IRS withholding permanently lost
        * Non-Reg: 0% unrecoverable (15% recoverable via CRA Foreign Tax Credit Line 40500)
    - CAD-listed US ETF (e.g. VFV/XUU):
        * RRSP & TFSA/FHSA: 15% Level-1 IRS withholding lost inside the Canadian fund trust!
        * Non-Reg: 0% unrecoverable (FTC slip issued on T3)
    - CAD-listed Direct-Hold International ETF (e.g. XEF/VIU):
        * RRSP & TFSA/FHSA: ~12% Level-1 foreign withholding lost (no treaty exemption for non-US)
        * Non-Reg: 0% unrecoverable (FTC recoverable)
    - CAD-listed US-Wrapper International ETF (e.g. XAW international sleeve via IEFA):
        * RRSP & TFSA/FHSA: ~12% L1 (foreign -> US) + 15% L2 (US -> CA) = 27% double-layer drag!
        * Non-Reg: ~12% L1 still permanently lost; only 15% L2 recoverable via FTC!
    - Canadian Equity ETF (e.g. XIC/VCN): 0% foreign withholding in all accounts.
    """
    if h.market_value < 0 or h.dividend_yield < 0:
        raise ValueError("market_value and dividend_yield must be non-negative.")
    div = h.market_value * h.dividend_yield
    l1_rate, l2_rate = 0.0, 0.0

    if h.wrapper_structure == "CAD_CA":
        l1_rate, l2_rate = 0.0, 0.0
    elif h.wrapper_structure == "US_LISTED_US":
        if h.account in ("TFSA", "FHSA"):
            l1_rate = 0.15
    elif h.wrapper_structure == "CAD_LISTED_US":
        if h.account in ("RRSP", "TFSA", "FHSA"):
            l1_rate = 0.15
    elif h.wrapper_structure == "CAD_DIRECT_INTL":
        if h.account in ("RRSP", "TFSA", "FHSA"):
            l1_rate = 0.12
    elif h.wrapper_structure == "CAD_WRAPPER_INTL":
        if h.account in ("RRSP", "TFSA", "FHSA"):
            l1_rate, l2_rate = 0.12, 0.15
        else:
            l1_rate, l2_rate = 0.12, 0.0
    else:
        raise ValueError(f"Unknown wrapper_structure: {h.wrapper_structure}")

    l1 = div * l1_rate
    l2 = div * l2_rate
    tot = l1 + l2
    bps = (tot / max(1.0, h.market_value)) * 10_000.0
    return ETFDragRow(
        holding=h,
        annual_dividends=round(div, 2),
        level1_unrecoverable_tax=round(l1, 2),
        level2_unrecoverable_tax=round(l2, 2),
        total_unrecoverable_drag_dollars=round(tot, 2),
        drag_bps=round(bps, 2),
    )


def compare_asset_locations(
    naive_holdings: Sequence[HoldingSpec],
    optimized_holdings: Sequence[HoldingSpec],
    expected_return: float = 0.07,
    horizon_years: int = 25,
) -> AssetLocationComparison:
    """Compare unrecoverable annual FWT drag and 25-year compounded wealth impact."""
    if not naive_holdings or not optimized_holdings:
        raise ValueError("Holding lists cannot be empty.")
    n_rows = [compute_etf_withholding_drag(h) for h in naive_holdings]
    o_rows = [compute_etf_withholding_drag(h) for h in optimized_holdings]
    n_drag = sum(r.total_unrecoverable_drag_dollars for r in n_rows)
    o_drag = sum(r.total_unrecoverable_drag_dollars for r in o_rows)
    saved = n_drag - o_drag
    # Future value of annual savings growing at expected_return over horizon_years
    fv_factor = (((1.0 + expected_return) ** horizon_years) - 1.0) / max(1e-6, expected_return)
    wealth_saved = saved * fv_factor
    return AssetLocationComparison(
        naive_rows=n_rows,
        optimized_rows=o_rows,
        naive_annual_drag_dollars=round(n_drag, 2),
        optimized_annual_drag_dollars=round(o_drag, 2),
        annual_tax_saved_dollars=round(saved, 2),
        compounded_25y_wealth_saved=round(wealth_saved, 2),
    )


def norberts_gambit_breakeven(
    conversion_amount_cad: float = 50_000.0,
    bank_fx_spread_pct: float = 0.015,
    gambit_commission_cad: float = 20.0,
    gambit_bid_ask_pct: float = 0.001,
) -> tuple[float, float, float]:
    """Compare 1.5% retail brokerage FX fee vs DLR.TO/DLR.U.TO Norbert's Gambit cost."""
    if conversion_amount_cad <= 0:
        raise ValueError("conversion_amount_cad must be positive.")
    bank_cost = conversion_amount_cad * bank_fx_spread_pct
    gambit_cost = gambit_commission_cad + conversion_amount_cad * gambit_bid_ask_pct
    return round(bank_cost, 2), round(gambit_cost, 2), round(bank_cost - gambit_cost, 2)


def sample_canadian_portfolio() -> tuple[list[HoldingSpec], list[HoldingSpec]]:
    """Illustrative C$300k Canadian portfolio: Naive (CAD wrappers in RRSP/TFSA) vs Optimal Asset Location."""
    naive = [
        HoldingSpec("VFV.TO (US in TFSA)", 120_000.0, 0.014, "US", "CAD_LISTED_US", "TFSA"),
        HoldingSpec("VFV.TO (US in RRSP)", 100_000.0, 0.014, "US", "CAD_LISTED_US", "RRSP"),
        HoldingSpec("XAW-Intl (Wrap in TFSA)", 80_000.0, 0.031, "INTL", "CAD_WRAPPER_INTL", "TFSA"),
    ]
    optimized = [
        HoldingSpec("VTI (US-Listed in RRSP)", 120_000.0, 0.014, "US", "US_LISTED_US", "RRSP"),
        HoldingSpec("XIC.TO (CA Equity in TFSA)", 100_000.0, 0.031, "CA", "CAD_CA", "TFSA"),
        HoldingSpec("XEF.TO (Direct Intl in NonReg)", 80_000.0, 0.031, "INTL", "CAD_DIRECT_INTL", "NON_REG"),
    ]
    return naive, optimized
