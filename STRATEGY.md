# OGDC Stock Prediction: Project Strategy

Course: CEN4101 + CEN4102 (AI & ML), combined CEP/CEA, 20 marks. Closes 31 December 2026.
Question to answer: **can an LSTM predict OGDC's next-day closing price better than a simple moving average, and is that useful after trading costs?**

## 1. Fixed decisions

| Item | Decision | Why |
|---|---|---|
| Company | OGDC (Oil & Gas Development Company Ltd) | Your selection; must be registered on the Google Form |
| Data | Daily OHLCV, 1 Nov 2025 to 30 Nov 2026 | Meets the "at least one full year" rule |
| Source | SCS Trade, unless the instructor's CSV is received | PSX portal could not be used (section 7); the rubric lists an unofficial source under "Poor", so instructor approval matters |
| Target | Closing price of the next trading day, same for both models | Required for a fair comparison |
| Final held-out period | Last 20% (about 50 trading days, roughly mid-September to 30 November) | Required; used once |
| 10-day forecast | First 10 trading days after 30 Nov 2026 (expected 1 to 14 December) | Already happened, so we can also check the forecast against real prices |
| Trading cost | 0.5% on each buy and each sell | The PDF's own example |
| Tools | Python, pandas, Keras or PyTorch, Jupyter/Colab | All free; no API keys |

December prices are kept in a **separate file** and opened only after the forecast is saved. They are never used for training or tuning.

## 2. Method

**Step 1: Prepare data.** Sort by date; check duplicates, missing values, bad prices (e.g. low above high) and unusual jumps; record every cleaning step. Market holidays are left as gaps, not filled with invented prices. Dividend dates are noted because the price normally drops on them.

**Step 2: Survey three techniques.** Moving average, ARIMA and LSTM, with real, checked references. ARIMA is surveyed only; the PDF asks for exactly two to be implemented.

**Step 3: Build the models.**
- *Moving average:* forecast = average of the last k closes. Try k = 3, 5, 10, 20.
- *LSTM:* one small layer (try 16 or 32 units), looking back 10 or 20 days, with dropout and early stopping. It predicts the daily return, which is converted back to a price. Repeated with several random seeds, because results on small data vary between runs.
- *Reference line:* "tomorrow = today". Not a third model, only a check on whether either model has learned anything.

**Step 4: Walk-forward evaluation.** All settings are chosen on the first 80% only.

```
First 80% (choose settings)                         | Last 20% (used once)
[ train ........ ][test]                            |
[ train .............. ][test]                      |
[ train .................... ][test]  ... 5 folds   | [ final held-out test ]
```

No shuffling. Scaling is fitted on the training part of each fold only. Early stopping uses the end of the training part, never the test part.

**Step 5: Compare.** One table with RMSE, MAE and directional accuracy, for walk-forward overall and for held-out, plus an analysis of where each model fails.

**Step 6: Trading test.** Hold OGDC when the forecast rise is larger than the cost threshold, otherwise hold cash. Decide after the close, trade at the next day's open. Compare with buy-and-hold over the same held-out days, after costs, on price alone and with inferred dividends. The rule is fixed before looking at held-out results.

**Step 7: 10-day forecast.** Retrain on all data to 30 November with the chosen settings, then forecast 10 days, feeding each prediction into the next. Plot against recent prices, then add the real December prices as an extra check.

**Step 8: Recommendation.** State plainly whether the model has practical value.

## 3. What results to expect

"Perfect" accuracy is not realistic, and the PDF forbids claiming more than the evidence supports. About 270 days is little data for an LSTM. It is quite possible that:
- the LSTM only matches, or loses to, the simple methods;
- directional accuracy is near 50%;
- the trading rule loses to buy-and-hold after costs;
- the 10-day forecast is close to a flat line, as errors build up.

Any of these is a valid result and does not by itself cost marks. The marks are for sound evaluation and explanation. A result that looks too good would be checked for leakage first.

## 4. Marks and where they are earned

| Criterion | Marks | Evidence |
|---|---|---|
| Problem analysis and data | 3 | Task definition, stakeholders, cleaning log |
| Technique survey | 3 | Three techniques, pros/cons, references |
| Model implementation | 5 | Both models, settings justified by our own experiments |
| Walk-forward comparison | 4 | One comparison table, failure analysis |
| Trading test and recommendation | 3 | Costed test, 10-day plot, decision |
| Report, management, presentation | 2 | Report, slides, demonstration |

## 5. Files to produce

- `data/OGDC_Nov2025_Nov2026.csv` (model data) and `data/ogdc_dec2026_actuals.csv` (check only)
- `OGDC_Stock_Prediction.ipynb` (complete code, runs from top to bottom)
- `figures/` (every figure produced by the notebook)
- `OGDC_Report.docx` (sections follow deliverables a to h)
- `OGDC_Presentation.pptx` (about 10 to 12 slides)

## 6. Order of work tonight

1. Download the data from SCS Trade and validate it. **You:** ask the instructor for the CSV or approval.
2. Clean and check the data.
3. Models, walk-forward evaluation, held-out test.
4. Trading test, 10-day forecast, December check.
5. Report, then slides.
6. **You:** read everything, run the notebook once yourself, practise explaining it.

If time runs short, cut the number of settings tried, never the walk-forward evaluation, costs or honesty checks.

## 7. Data source and the reason for it

Order of preference: (1) instructor's CSV, (2) PSX portal, (3) SCS Trade.

Wording for the report and slides, valid only while no instructor CSV has been received:

> The PDF names two sources: the PSX data portal, or a CSV from the instructor if the portal cannot be accessed. On 27 December 2026 the portal's pages took about 10 to 25 seconds or more to respond, its historical page did not finish loading in our browser, and direct data requests returned "404 not found". No instructor CSV was available to us. We therefore used SCS Trade (Standard Capital Securities), a third-party website that publishes PSX prices. It is not an official PSX source, which is a limitation of this study.

To support this source, a group member compared ten random dates by hand with prices on the PSX portal: all ten closing prices matched exactly. If the instructor's CSV arrives, it replaces this file and the notebook is run again.

## 8. Items to settle

- **Registration:** confirm OGDC is registered to your group on the Google Form.
- **Group work:** the PDF requires groups of 3 to 4 and a record of each member's contribution. That record must be true. Members can still take on real work (checking data, reviewing the report, presenting a section); otherwise ask the instructor about submitting alone.
- **Forecast dates:** the PDF does not give dates for the "next 10 trading days". We read it as the 10 days after the data ends.
