"""CLI entrypoint for Canadian ETF Foreign Withholding Tax Optimizer."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import compare_asset_locations, norberts_gambit_breakeven, sample_canadian_portfolio
from .lm_studio import generate_asset_location_memo
from .report import render_fwt_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ca-fwt-opt", description="Canadian ETF Foreign Withholding Tax Optimizer.")
    parser.add_argument("--horizon", type=int, default=25)
    parser.add_argument("--report", default=None)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    args = parser.parse_args(argv)

    naive, opt = sample_canadian_portfolio()
    comp = compare_asset_locations(naive, opt, horizon_years=args.horizon)
    bank_fx, gambit_fx, fx_sav = norberts_gambit_breakeven(50_000.0)
    print(
        f"CA FWT Opt: NaiveDrag=C${comp.naive_annual_drag_dollars:,.0f}/yr -> Opt=C${comp.optimized_annual_drag_dollars:,.0f}/yr "
        f"(25Y Saved=C${comp.compounded_25y_wealth_saved:,.0f}, Norbert50kSaved=C${fx_sav:,.0f})"
    )
    if args.lm_studio:
        memo = generate_asset_location_memo(comp, base_url=args.lm_studio_url, model=args.model)
        print(f"\n[{memo.source} | {memo.model}]\n{memo.memo}")
    if args.report:
        render_fwt_report_html(comp, args.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
