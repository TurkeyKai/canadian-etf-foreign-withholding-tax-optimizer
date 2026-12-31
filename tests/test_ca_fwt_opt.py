"""Unit tests for Canadian ETF Foreign Withholding Tax Optimizer."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from ca_fwt_opt import (
    HoldingSpec,
    compare_asset_locations,
    compute_etf_withholding_drag,
    generate_asset_location_memo,
    norberts_gambit_breakeven,
    render_fwt_report_html,
    sample_canadian_portfolio,
)
from ca_fwt_opt.cli import main as cli_main


class TestCAFWT(unittest.TestCase):
    def test_us_listed_etf_in_rrsp_has_zero_withholding_drag(self) -> None:
        r = compute_etf_withholding_drag(HoldingSpec("VTI", 100_000.0, 0.015, "US", "US_LISTED_US", "RRSP"))
        self.assertAlmostEqual(r.total_unrecoverable_drag_dollars, 0.0, places=2)

    def test_us_listed_etf_in_tfsa_loses_15_percent_of_dividends(self) -> None:
        r = compute_etf_withholding_drag(HoldingSpec("VTI", 100_000.0, 0.015, "US", "US_LISTED_US", "TFSA"))
        self.assertAlmostEqual(r.total_unrecoverable_drag_dollars, 225.0, places=2)

    def test_cad_wrapper_intl_in_tfsa_suffers_double_layer_l1_and_l2_drag(self) -> None:
        r = compute_etf_withholding_drag(HoldingSpec("XAW-I", 100_000.0, 0.03, "INTL", "CAD_WRAPPER_INTL", "TFSA"))
        self.assertGreater(r.level1_unrecoverable_tax, 0.0)
        self.assertGreater(r.level2_unrecoverable_tax, 0.0)
        self.assertAlmostEqual(r.total_unrecoverable_drag_dollars, 810.0, places=2)

    def test_optimized_portfolio_eliminates_withholding_drag(self) -> None:
        naive, opt = sample_canadian_portfolio()
        comp = compare_asset_locations(naive, opt)
        self.assertGreater(comp.naive_annual_drag_dollars, 900.0)
        self.assertAlmostEqual(comp.optimized_annual_drag_dollars, 0.0, places=2)
        self.assertGreater(comp.compounded_25y_wealth_saved, 50_000.0)

    def test_norberts_gambit_beats_bank_fx_on_50k(self) -> None:
        bank, gambit, saved = norberts_gambit_breakeven(50_000.0)
        self.assertGreater(bank, gambit)
        self.assertGreater(saved, 600.0)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_etf_withholding_drag(HoldingSpec("BAD", 1000.0, 0.02, "US", "UNKNOWN", "TFSA"))

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        comp = compare_asset_locations(*sample_canadian_portfolio())
        fake = MagicMock()
        fake.__enter__.return_value = fake
        fake.read.return_value = json.dumps(
            {"model": "qwen2.5-14b", "choices": [{"message": {"content": "Move VTI into RRSP under Article XVIII."}}]}
        ).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=fake):
            live = generate_asset_location_memo(comp)
        self.assertEqual(live.source, "lm_studio")
        self.assertIn("RRSP", live.memo)
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            off = generate_asset_location_memo(comp, base_url="http://127.0.0.1:9/v1")
        self.assertEqual(off.source, "offline_fallback")
        self.assertIn("Article XVIII", off.memo)

    def test_report_and_cli_with_lm_studio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "fwt.html"
            with patch("urllib.request.urlopen", side_effect=OSError("offline")):
                rc = cli_main(["--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            html = out.read_text(encoding="utf-8")
            self.assertIn("<svg", html)
            self.assertIn("Article XVIII", html)


if __name__ == "__main__":
    unittest.main()
