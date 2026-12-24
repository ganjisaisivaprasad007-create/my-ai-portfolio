# Stock Price Trend Narrator

> For learning only, not investment advice.

## Problem and Dataset Source

- **Problem:** Raw daily price tables are difficult for beginners to interpret. This app computes historical statistics and explains them in plain language without investment advice.
- **Dataset source:** Synthetic daily stock data generated locally by `generate_data.py` into `data/stock_prices.csv` (4 synthetic symbols: `CALM`, `ALPH`, `VOLT`, `SPLT`; 260 business days each, 1,040 rows total; fixed seed `42`; `SPLT` includes a simulated 50% single-day drop). Columns: `date, symbol, open, high, low, close, volume`.
- **Custom uploads:** Synthetic sample only; public CSV uploads are supported.

## AI Workflow and Prompts

- All metrics (`daily_return`, `ma20`, daily and annualized volatility, `period_return`, highest/lowest close, average volume, top 3 gains/drops, split flag) are computed in `pandas`.
- Only the computed summary JSON is sent to the model — never the raw CSV or full rows.
- Three AI actions: Trend Narrative (`NARRATIVE_PROMPT`), Explain Terms (`TERMS_PROMPT`), and Compare Two Symbols (`COMPARE_PROMPT`), plus `STRICT_RETRY_PROMPT` on advice-word rejection.
- Full prompt text lives in `prompts/prompts.md` and as named constants at the top of `app.py`.

## Model Used (openai/gpt-oss-20b via Groq API)

- **Provider:** Groq API (`groq` Python SDK)
- **Model:** `openai/gpt-oss-20b`
- **Settings:** `temperature=0.2`, `max_completion_tokens=2048`
- **API key handling:** Loaded via `st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")`; never hardcoded.

## Test Results

- See `test-log.md` for the 10-case test table (4 normal, 2 edge cases, 2 guardrail checks, 2 invalid inputs).
- **Summary:** [TODO: e.g., X / 10 passed on initial run, plus brief observations.]

## Improvement and Re-test

- [TODO: Summarize the single prompt change from `test-log.md`, the re-test outcome, and an honest assessment of whether it helped.]

## Responsible AI Checks

- **No investment advice or predictions:** Enforced in every prompt and verified with a case-insensitive, word-boundary regex against `ADVICE_WORDS`. Rejected text is never displayed; after one strict retry fails, the app falls back to pandas statistics only.
- **Number verification:** Every date, number, and percentage in the AI output is checked against the stats JSON (allowing 1–2 decimal rounding), showing a warning if any value cannot be verified.
- **Split / anomaly handling:** Single-day moves `<= -40%` or `>= +80%` are flagged as `"possible stock split or data error"` so the AI does not label them as a crash or collapse.
- **Data privacy & transparency:** Top and bottom disclaimers plus a Responsible AI note remind users to use synthetic or public data only and verify figures against the table.

## Live App Link

- [TODO: Paste your deployed Streamlit Community Cloud URL here.]

## Run locally

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For AI, create `.streamlit/secrets.toml` containing `GROQ_API_KEY = "your_new_key"`. Never commit that file. Analytics work without a key.
