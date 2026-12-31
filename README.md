# Canadian Cross-Border ETF Foreign Withholding Tax Optimizer

[![CI](https://github.com/TurkeyKai/canadian-etf-foreign-withholding-tax-optimizer/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/canadian-etf-foreign-withholding-tax-optimizer/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Canada-US Tax Treaty Article XVIII (RRSP vs. TFSA/FHSA vs. Non-Reg), L1/L2 Wrapper Drag, Norbert's Gambit & Local LM Studio Advisor (English + 中文详解)**  
> Pure-Python Canadian asset-location optimizer quantifying **Level-1 (15% IRS)** and **Level-2 (wrapper-of-wrapper)** unrecoverable foreign dividend withholding tax across **RRSP, TFSA, FHSA, and Non-Registered** accounts, **Norbert's Gambit** FX savings, 25-year compounded wealth recovery, and local **LM Studio** tax briefs.  
> 零第三方依赖加拿大跨境 ETF 股息预扣税与资产摆放位置优化器：基于加美税收协定第 18 条，精准对比美股/国际 ETF 在 RRSP、TFSA、FHSA 与应税账户中的一级/二级不可退回预扣税损耗及 Norbert's Gambit 换汇省费，并支持本地 LM Studio 顾问简报。

---

## Beginner-Friendly Step-by-Step Guide (EN + 中文详解)

1. **Step 1 — Know Why RRSP Saves 15% on US-Listed ETFs Only (理解美股 ETF 放 RRSP 免税条件)**  
   Under the Canada-US Tax Treaty, holding **US-listed** ETFs (`VTI`/`VOO`) in an **RRSP** incurs **0%** IRS withholding, whereas holding CAD-listed `VFV.TO` in an RRSP still suffers 15% internal withholding!
2. **Step 2 — Avoid Double-Layer International Wrapper Drag (规避国际 ETF 双层预扣税)**  
   Holding a US-listed International ETF wrapped inside a Canadian ETF inside a TFSA loses **both** Level-1 foreign tax (~12%) and Level-2 US tax (15%).
3. **Step 3 — Run CLI, SVG Chart & Local LM Studio Advisor (生成对比报告与简报)**
   ```bash
   PYTHONPATH=src python3 -m ca_fwt_opt --horizon 25 --lm-studio --report docs/sample_report.html
   PYTHONPATH=src python3 -m unittest discover -s tests -v
   ```
