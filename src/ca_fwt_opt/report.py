"""Warm editorial HTML + inline SVG report for Canadian ETF Foreign Withholding Tax Optimizer."""

from __future__ import annotations

from pathlib import Path

from .engine import AssetLocationComparison


def render_fwt_report_html(comp: AssetLocationComparison, output_path: str | Path) -> str:
    """Render standalone warm HTML/SVG naive vs optimized withholding tax drag report."""
    w, h = 760, 220
    pad_l, pad_r, pad_t, pad_b = 180, 60, 36, 30
    max_v = max(100.0, comp.naive_annual_drag_dollars, comp.optimized_annual_drag_dollars) * 1.15
    plot_w = w - pad_l - pad_r
    bars = [
        ("Naive Asset Location", comp.naive_annual_drag_dollars, "#c2410c", 56),
        ("Optimized Asset Location", comp.optimized_annual_drag_dollars, "#15803d", 122),
    ]
    svg_bars = "".join(
        f'<text x="{pad_l - 10}" y="{y + 22}" text-anchor="end" font-size="12" fill="#3d2b1f">{lbl}</text>'
        f'<rect x="{pad_l}" y="{y}" width="{max(4.0, (val / max_v) * plot_w):.1f}" height="34" rx="5" fill="{col}"/>'
        f'<text x="{pad_l + (val / max_v) * plot_w + 8:.1f}" y="{y + 22}" font-size="12" font-weight="700" fill="#3d2b1f">C${val:,.0f}/yr</text>'
        for lbl, val, col, y in bars
    )
    rows = "\n".join(
        f"<tr><td>{r.holding.ticker}</td><td>{r.holding.account}</td><td>C${r.annual_dividends:,.0f}</td>"
        f"<td>C${r.level1_unrecoverable_tax:,.0f}</td><td>C${r.level2_unrecoverable_tax:,.0f}</td><td><strong>{r.drag_bps:.1f} bps</strong></td></tr>"
        for r in comp.naive_rows
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Canadian ETF Foreign Withholding Tax Optimizer</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#3d2b1f;max-width:860px;margin:32px auto;padding:0 20px}}
.card{{background:#fffdf9;border:1px solid #efd8c2;border-radius:14px;padding:22px;margin-bottom:20px}}
h1{{color:#7c2d12;margin:0 0 6px}} .sub{{color:#7c5a44;font-size:14px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}}
.kpi{{background:#fff5ea;border:1px solid #f3d5b5;border-radius:10px;padding:12px}}
.kpi b{{display:block;font-size:19px;color:#9a3412}} .kpi span{{font-size:12px;color:#7c5a44}}
table{{width:100%;border-collapse:collapse;font-size:13px}} th,td{{padding:9px;border-bottom:1px solid #f1dfd0;text-align:right}}
th:first-child,td:first-child{{text-align:left}} th{{color:#7c2d12;background:#fff5ea}}
</style></head><body>
<div class="card">
<h1>Canadian Cross-Border ETF Foreign Withholding Tax Optimizer</h1>
<div class="sub">Canada-US Tax Treaty Article XVIII (RRSP vs TFSA vs Non-Registered) · Level-1 &amp; Level-2 Wrapper Drag</div>
<div class="kpis">
  <div class="kpi"><span>Naive Annual Drag</span><b>C${comp.naive_annual_drag_dollars:,.0f}</b></div>
  <div class="kpi"><span>Optimized Annual Drag</span><b>C${comp.optimized_annual_drag_dollars:,.0f}</b></div>
  <div class="kpi"><span>Annual Tax Saved</span><b>C${comp.annual_tax_saved_dollars:,.0f}</b></div>
  <div class="kpi"><span>25Y Wealth Saved</span><b>C${comp.compounded_25y_wealth_saved:,.0f}</b></div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Unrecoverable Foreign Withholding Tax Comparison">
  <rect x="0" y="0" width="{w}" height="{h}" rx="10" fill="#fffaf3" stroke="#f0d9c2"/>
  <text x="{pad_l}" y="26" font-size="12" font-weight="700" fill="#7c2d12">Annual Unrecoverable Foreign Withholding Tax Drag (CAD/yr)</text>
  {svg_bars}
</svg>
</div>
<div class="card">
<table><thead><tr><th>Naive Holding</th><th>Account</th><th>Dividends</th><th>L1 Tax Lost</th><th>L2 Tax Lost</th><th>Drag (bps)</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return html
