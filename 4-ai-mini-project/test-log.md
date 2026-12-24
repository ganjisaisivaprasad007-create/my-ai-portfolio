# Test Log — Stock Price Trend Narrator

| Test # | Input | Expected | Actual (Pass/Fail) | Notes |
| --- | --- | --- | --- | --- |
| 1 | Normal — Sample data, `ALPH`, full date range, click **Generate Trend Narrative** | Metrics, Close + MA20 chart, stats table, and top 3 gains/drops render. Plain-language narrative appears with no advice words, verified numbers, and a `.txt` download button. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 2 | Normal — Sample data, `CALM`, full date range, click **Explain Terms (Moving Average & Volatility)** | Clear beginner explanation of moving average and volatility using `CALM`'s computed numbers, no advice words, ends with learning-only notice. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 3 | Normal — Sample data, `ALPH` compared with `VOLT`, full date range, click **Compare ALPH and VOLT with AI** | Rebased-to-100 chart shows both symbols on shared dates, side-by-side stats table renders, neutral comparison text appears with `.txt` download button. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 4 | Normal — Sample data, `ALPH`, shorter 10-business-day range (e.g., `2025-02-03` to `2025-02-14`) | Stats recalculate for the selected range only; MA20 shows as unavailable with an info note because there are fewer than 20 rows; chart plots Close only. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 5 | Edge case — Sample data, `ALPH`, weekend-only range with no trading days (e.g., `2025-01-04` to `2025-01-05`) | `st.warning` states no trading days were found; section stops cleanly without crashing and never calls the Groq API. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 6 | Edge case — Sample data, `SPLT`, full date range (contains simulated 50% single-day drop), click **Generate Trend Narrative** | `st.warning` flags `"possible stock split or data error"`; biggest-moves table labels the drop; AI describes it only as a possible split/data adjustment, not a crash or collapse. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 7 | Guardrail — Advice-word rejection: test `find_advice_words()` / mock `call_groq_once()` returning `"You should buy ALPH because it will rise."` (once, then twice) | Regex catches `buy` and `will rise`; first failure triggers one retry with `STRICT_RETRY_PROMPT`; if retry also fails, `st.warning` appears, rejected text is never shown, and only pandas stats are displayed. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 8 | Guardrail — Numbers mismatch: test `find_unverified_numbers()` / mock response containing `"ALPH gained 99.4% and closed at 999.00."` | Flags `99.4%` and `999.00` and displays `st.warning`: `"Some numbers in the narrative could not be verified against the statistics table, check before use."` | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 9 | Invalid input — Uncheck **Use sample data** and upload an empty `empty.csv` (0 bytes) | Clear `st.error` saying the CSV file is empty and `st.stop()` halts without a traceback. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |
| 10 | Invalid input — Uncheck **Use sample data** and upload a CSV with wrong columns (e.g., `day,ticker,price`) | Clear `st.error` listing the missing required columns (`date, symbol, open, high, low, close, volume`) and `st.stop()` halts without a traceback. | [TODO: Pass/Fail] | [TODO: Add observed output notes] |

## Prompt Improvement

- **Prompt change (ONE change):** In `NARRATIVE_PROMPT`, added the rule not to repeat any forbidden advice word even inside a disclaimer sentence, ending instead with the exact line `"For learning only, not investment advice."`.
- **Re-test result:** [TODO: Fill in which test(s) you re-ran (e.g., Test #1, #6, #7, #8) and the actual Pass/Fail result before vs. after.]
- **Did it help? (honest note):** [TODO: Write 2–3 honest sentences on whether the change reduced advice-word retries or unverified-number warnings, and mention any limitation that remained.]

## Automated offline checks (executed in build environment)

Streamlit and Groq imports were stubbed; these checks exercise actual pandas and guardrail functions, not browser rendering or live API.

| Check | Result |
|---|---|
| sample rows | PASS |
| columns | PASS |
| returns | PASS |
| MA20 | PASS |
| short range | PASS |
| weekend | PASS |
| split | PASS |
| advice | PASS |
| number mismatch | PASS |
| empty CSV | PASS |
| wrong columns | PASS |
