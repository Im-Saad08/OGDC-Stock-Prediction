# OGDC Stock Price Prediction (PSX): Moving Average vs LSTM

A leakage-free, walk-forward evaluation comparing a **simple Moving Average** and a **PyTorch LSTM** network for next-day closing price prediction of **Oil & Gas Development Company Limited (PSX: OGDC)**.

> **Course:** CEN4101 + CEN4102 — Artificial Intelligence and Machine Learning (Theory + Lab)  
> **Activity:** Combined CEP / CEA, Batch 2023, Fall 2026 (7th Semester)  
> **Instructors:** Engr. Adeel Ijaz, Engr. Sobia Huma  
> **Submission:** December 2026

---

## Core Question & Key Finding

> **Can an LSTM predict OGDC's next-day closing price better than a simple moving average, and is that useful after trading costs?**

**Answer: No.** Using 268 trading days of price history (3 November 2025 – 30 November 2026), neither model demonstrated practical predictive value:

- **Accuracy:** On the final 54 held-out trading days, the LSTM achieved a lower RMSE than the moving average (**PKR 2.87** vs **PKR 3.44**), though the 95% confidence interval for the difference (PKR −1.20 to +0.10) includes zero.
- **No-change baseline:** Neither model beat the simplest guess (*"tomorrow = today"*, RMSE **PKR 2.81**).
- **Direction:** Held-out directional accuracy was **38.9%** (LSTM) and **55.6%** (Moving Average); both 95% confidence intervals include 50% (indistinguishable from chance at this sample size).
- **Trading after costs (0.5% per buy/sell):** The LSTM never predicted a rise above the 0.5% buy threshold (**0 trades, 0.00%**). The Moving Average rule made 16 trades and lost **1.82%** (vs **−3.85%** buy-and-hold on price alone, or **−0.40%** including dividends).
- **Recommendation:** Do **not** use either model to make buy/sell decisions for OGDC.

![Next-day error comparison](figures/error_comparison.png)

---

## Results Summary

### 1. Model Comparison

Selected settings (chosen strictly on the first 80% via 5-fold walk-forward validation):
- **Moving Average:** window `k = 3` days
- **LSTM:** single layer, `16` units, lookback `L = 10` days, dropout `0.2`, weight decay `0.0001`, Adam (`lr = 0.005`), early stopping (patience `15`, max `150` epochs), predictions averaged over `10` seeds for final results

| Model | Period | RMSE (PKR) | MAE (PKR) | Directional Accuracy |
| :--- | :--- | :---: | :---: | :---: |
| Moving Average (3 days) | Walk-forward (100 days) | 6.60 | 5.07 | 49.0% |
| LSTM (10 days, 16 units) | Walk-forward (100 days) | 4.99 | 3.95 | 49.0% |
| Simple guess: tomorrow = today | Walk-forward (100 days) | 5.00 | 3.90 | — |
| **Moving Average (3 days)** | **Held-out (54 days)** | **3.44** | **2.59** | **55.6%** |
| **LSTM (10 days, 16 units)** | **Held-out (54 days)** | **2.87** | **2.23** | **38.9%** |
| **Simple guess: tomorrow = today** | **Held-out (54 days)** | **2.81** | **2.17** | **—** |
| Moving Average (3 days) | Overall (154 days) | 5.69 | 4.20 | 51.3% |
| LSTM (10 days, 16 units) | Overall (154 days) | 4.36 | 3.34 | 45.5% |
| Simple guess: tomorrow = today | Overall (154 days) | 4.36 | 3.29 | — |

The LSTM learned to predict almost no daily change (average predicted move **0.05%**, max **0.13%**, vs actual average **0.70%**), effectively lagging today's closing price by one day.

![Held-out next-day forecasts](figures/heldout_forecasts.png)

### 2. Trading-Rule Backtest (54 Held-Out Days)

Fixed rule decided before viewing held-out results: **buy** at next day's open if predicted rise > **0.5%**; **sell** if predicted change < 0%; otherwise hold current position. Trading cost: **0.5%** on every buy and every sell (including buy-and-hold).

| Strategy | Return (Price Only) | Return (With Dividends) | Trades | Days Held | Largest Drawdown |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Moving Average rule | −1.82% | −1.82% | 16 | 20 | −4.69% |
| LSTM rule (main result) | 0.00% | 0.00% | 0 | 0 | 0.00% |
| Buy and hold | −3.85% | −0.40% | 2 | 54 | −6.70% |

Without trading costs, the Moving Average rule would have returned **+6.36%** — illustrating how ignoring transaction costs reverses the conclusion.

![Trading backtest value of PKR 100](figures/trading.png)

### 3. 10-Day Forecast & December 2026 Check

Both models were retrained on all data up to 30 November 2026 (last close: **PKR 307.86**) and recursively forecast the next 10 trading days (1–14 December 2026). Actual December prices were kept in a separate file (`data/ogdc_dec2026_actuals.csv`) and opened only after forecasts were saved.

- OGDC fell to **PKR 284.81** by 14 December 2026.
- Both point forecasts stayed nearly flat (**LSTM ~307.61–307.84**, **MA ~308.79–309.41**).
- 10-day RMSE: **LSTM PKR 12.53**, **MA PKR 13.55**, **No-change PKR 12.67**.
- All 10 actual prices remained inside the **95% historical-volatility band** (PKR 273–347 by 14 Dec).

![10-day forecast vs actual December prices](figures/december_check.png)

---

## Data & Validation

- **Period:** 3 November 2025 – 30 November 2026 (**268 trading days**), daily OHLCV (`PKR 240.15` to `PKR 348.72`).
- **Source:** [SCS Trade](https://www.scstrade.com/MarketStatistics/MS_HistoricalPrices.aspx) (Standard Capital Securities (Pvt.) Ltd., active PSX broker, TREC #112), used because the PSX historical portal did not finish loading and direct requests returned `404` on 27 December 2026.
- **Cross-checks:**
  - **10 random days** manually checked against the official [PSX portal](https://dps.psx.com.pk/historical): **10/10 exact close matches**.
  - **32 overlapping study days** (+ 18 December days) checked against [StockAnalysis](https://stockanalysis.com/quote/psx/OGDC/history/): **identical OHLCV** across all days.
- **Cleaning:** Sorted oldest-first; 0 duplicates, 0 missing/zero prices, 0 weekend rows; 13 market holidays left as gaps; 3 moves >7.5% retained as genuine market risk; **5 inferred ex-dividend dates** matched StockAnalysis dividend history (used only in the dividend-adjusted buy-and-hold comparison).

---

## Methodology & Leakage Controls

- **Target:** Next-day closing price (LSTM predicts daily return, converted back to price).
- **Split:** First 80% for 5 expanding-window walk-forward folds (20 test days each); final **20% (54 days, 15 Sep – 30 Nov 2026)** reserved and tested once (LSTM retrained every 20 days).
- **Leakage prevention:**
  - Strict chronological ordering (no shuffling).
  - Scalers fitted on training data of each fold only.
  - Early stopping uses the last 15% of each training split, never test days.
  - Hyperparameters, trading rule, and cost assumption fixed before viewing held-out results.
  - Automated check replacing future prices with dummy values confirmed forecasts did not change.

---

## Repository Structure

```text
.
├── OGDC_Stock_Prediction.ipynb                 # Complete reproducible notebook (end-to-end)
├── OGDC_Report.pdf / OGDC_Report.docx          # Final project report
├── OGDC_Presentation.pptx                      # Presentation slides
├── STRATEGY.md                                 # Project plan and fixed decisions
├── requirements.txt                            # Python dependencies
├── OGDC_Data_and_Scripts.zip                   # Archive of data and scripts
├── CEP-CEA-AIML-Batch2023-FINAL_v2_2026-12-06.pdf  # Course assignment brief
├── data/
│   ├── OGDC_Nov2025_Nov2026.csv / .xlsx        # Main study dataset (268 trading days)
│   ├── ogdc_clean.csv                          # Cleaned dataset used by notebook
│   ├── ogdc_dec2026_actuals.csv                # Separate Dec 2026 check file
│   ├── ogdc_dec_raw.csv                        # Raw parsed Dec 2026 prices
│   ├── inferred_dividends.csv                  # 5 ex-dividend dates (PKR/share)
│   ├── stockanalysis_check.csv                 # Cross-check dataset
│   └── scstrade_raw_*.json                     # Saved raw SCS Trade API responses
├── scripts/
│   ├── download_ogdc.py                        # Direct SCS Trade downloader
│   ├── fetch_raw.py                            # Fetches raw JSON response
│   ├── make_csv.py                             # Parses JSON to CSV & infers dividends
│   └── validate_data.py                        # Internal consistency checks
├── results/                                    # CSV summaries & cleaning log
├── figures/                                    # All generated plots (PNG)
└── viva_prep/
    └── Viva_Questions_and_Answers.docx         # Defense preparation notes
```

---

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/Im-Saad08/OGDC-Stock-Prediction.git
   cd OGDC-Stock-Prediction
   ```

2. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   # source .venv/bin/activate

   pip install -r requirements.txt
   ```

3. **Run the notebook**
   Open `OGDC_Stock_Prediction.ipynb` in Jupyter or VS Code and run all cells from top to bottom. No paid API keys are required. All figures and CSVs in `figures/` and `results/` are reproduced from the data in `data/`.

4. **Optional: Data scripts**
   - `python scripts/validate_data.py` — verifies `data/OGDC_Nov2025_Nov2026.csv` against the saved raw JSON.
   - `python scripts/make_csv.py` (or `python scripts/make_csv.py december`) — regenerates the CSVs from `data/scstrade_raw_*.json`.
   - `python scripts/download_ogdc.py` — downloads fresh data directly from SCS Trade.

---

## Group Members

| Name | Roll Number | Responsibility |
| :--- | :---: | :--- |
| Muhammad Saad | F22604018 | Problem analysis, data source, cleaning & verification (Sections 1–2) |
| Abdur Rehman | F23604001 | Technique survey & model design (Sections 3–4) |
| Samhan Mohammed | F23604057 | Walk-forward evaluation & failure analysis (Section 5) |
| Muhammad Sajidh | F23604060 | Trading test, 10-day forecast & recommendation (Sections 6–8) |

---

## Limitations & Future Work

- **Data source & length:** Broker-published data (cross-checked on 10 random dates against PSX and 50 days against StockAnalysis) covering ~1 year (small for deep learning; 54-day held-out test).
- **Features:** Price-only inputs; omits crude oil prices, KSE-100 index, USD/PKR exchange rate, earnings, and news.
- **Trading assumptions:** Ignores dividend taxes, reinvestment, slippage, and market impact.
- **Next steps:** Gather multi-year official PSX data, add exogenous macro/commodity features, implement **ARIMA** as a third benchmark, and focus on probabilistic/range forecasting rather than point estimates.

---

## References

1. W. Brock, J. Lakonishok, and B. LeBaron, *"Simple technical trading rules and the stochastic properties of stock returns,"* *The Journal of Finance*, vol. 47, no. 5, pp. 1731–1764, 1992.
2. A. A. Ariyo, A. O. Adewumi, and C. K. Ayo, *"Stock price prediction using the ARIMA model,"* *Proc. UKSim-AMSS 16th Int. Conf. on Computer Modelling and Simulation*, 2014, pp. 106–112.
3. S. Hochreiter and J. Schmidhuber, *"Long short-term memory,"* *Neural Computation*, vol. 9, no. 8, pp. 1735–1780, 1997.
4. T. Fischer and C. Krauss, *"Deep learning with long short-term memory networks for financial market predictions,"* *European Journal of Operational Research*, vol. 270, no. 2, pp. 654–669, 2018.
5. E. F. Fama, *"Efficient capital markets: A review of theory and empirical work,"* *The Journal of Finance*, vol. 25, no. 2, pp. 383–417, 1970.
6. SCS Trade, [Historical prices](https://www.scstrade.com/MarketStatistics/MS_HistoricalPrices.aspx) · PSX, [Historical data](https://dps.psx.com.pk/historical) · StockAnalysis, [OGDC price history](https://stockanalysis.com/quote/psx/OGDC/history/) & [dividend history](https://stockanalysis.com/quote/psx/OGDC/dividend/).

---

## Disclaimer & Disclosure

- **Academic study only** — this project is not financial or investment advice.
- **AI tool disclosure:** As documented in Section 9 of the report, Claude (Anthropic) assisted with planning, Python implementation/testing, source checks, figures, and drafting the report and slides. All reported results were generated directly by executing the submitted notebook on the submitted dataset.
