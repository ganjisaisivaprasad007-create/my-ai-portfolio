import json
import os
import re

import pandas as pd
import streamlit as st
from groq import Groq

# App constants
MODEL_NAME = "openai/gpt-oss-20b"
SAMPLE_DATA_PATH = os.path.join("data", "stock_prices.csv")
REQUIRED_COLUMNS = ["date", "symbol", "open", "high", "low", "close", "volume"]
NUMERIC_COLUMNS = ["open", "high", "low", "close", "volume"]
SPLIT_DROP_THRESHOLD = -0.40
SPLIT_GAIN_THRESHOLD = 0.80
SPLIT_LABEL = "possible stock split or data error"

DISCLAIMER = "For learning only, not investment advice."
RESPONSIBLE_AI_NOTE = (
    "Statistics are computed by pandas, AI writes text only. "
    "The app gives no investment advice and makes no predictions. "
    "Verify the narrative's numbers against the statistics table. "
    "Use synthetic or public data only, no personal or confidential data."
)
UNVERIFIED_NUMBERS_WARNING = (
    "Some numbers in the narrative could not be verified against the "
    "statistics table, check before use."
)

# Forbidden advice and prediction words (scanned with word boundaries, case-insensitive)
ADVICE_WORDS = [
    "buy",
    "sell",
    "hold",
    "target",
    "will rise",
    "will fall",
    "should invest",
    "recommend",
    "forecast",
    "predict",
    "expected to",
    "going to rise",
    "going to fall",
    "price target",
]

NARRATIVE_PROMPT = """You are a calm, beginner-friendly financial data educator.
Write a short, plain-language summary (two to three short paragraphs, or short bullet points using hyphens, never numbered lists) of the historical stock price statistics provided below as JSON.

STRICT RULES:
- This app is for learning only. NEVER give buy, sell, or hold advice, and NEVER predict future prices or future direction.
- Do NOT use any of these words or phrases anywhere in your reply, not even inside a disclaimer: buy, sell, hold, target, will rise, will fall, should invest, recommend, forecast, predict, expected to, going to rise, going to fall, price target.
- Explain the overall period return, volatility, highest and lowest closing prices (with dates), and the biggest daily gains and drops.
- If split_flag is true, describe any flagged move in split_events ONLY as a possible stock split or data adjustment. Do NOT call it a crash, collapse, panic, or surge, and do NOT guess a split ratio (such as two-for-one).
- Use ONLY the exact numbers and YYYY-MM-DD dates in the JSON. Do NOT calculate new numbers (no price differences, ratios, or extra averages). Do NOT abbreviate volume (write the exact full number). Spell out small counting words like "three" instead of digits.
- End with this exact sentence: For learning only, not investment advice.

Statistics JSON:
{stats_json}
"""

TERMS_PROMPT = """You are a patient teacher helping a complete beginner learn stock data basics.
Explain two terms in simple, everyday language: "moving average" and "volatility".
Use the selected stock's computed statistics in the JSON below as a concrete example when available (if ma20_available is false, mention that the 20-day moving average is unavailable because there are fewer than 20 trading days in the selected range).

STRICT RULES:
- This app is for learning only. NEVER give buy, sell, or hold advice, and NEVER predict future prices or future direction.
- Do NOT use any of these words or phrases anywhere in your reply, not even inside a disclaimer: buy, sell, hold, target, will rise, will fall, should invest, recommend, forecast, predict, expected to, going to rise, going to fall, price target.
- Use short paragraphs or hyphen bullets, never numbered lists.
- Use ONLY numbers that appear in the JSON below (no made-up example prices, no extra calculations, no abbreviated numbers). Spell out small counting words like "two" in letters.
- End with this exact sentence: For learning only, not investment advice.

Statistics JSON:
{stats_json}
"""

COMPARE_PROMPT = """You are a calm, beginner-friendly financial data educator.
Compare the two stocks over their shared trading dates using ONLY the side-by-side statistics JSON below.
Cover overall period return, daily and annualized volatility, highest and lowest closes (with dates), and notable daily moves in two to three short paragraphs (or hyphen bullets, never numbered lists).

STRICT RULES:
- This app is for learning only. NEVER give buy, sell, or hold advice, NEVER say which stock is better to own, and NEVER predict future prices.
- Do NOT use any of these words or phrases anywhere in your reply, not even inside a disclaimer: buy, sell, hold, target, will rise, will fall, should invest, recommend, forecast, predict, expected to, going to rise, going to fall, price target.
- If either stock has split_flag set to true, describe the flagged move ONLY as a possible stock split or data adjustment, not as a crash or collapse, and note that it affects the raw period return and volatility comparison. Do NOT guess a split ratio.
- Use ONLY the exact numbers and YYYY-MM-DD dates in the JSON. Do NOT compute differences, gaps, or ratios between the two stocks. Do NOT abbreviate volume. Spell out small counting words in letters.
- End with this exact sentence: For learning only, not investment advice.

Comparison Statistics JSON:
{stats_json}
"""

STRICT_RETRY_PROMPT = """Your previous draft was rejected because it contained forbidden advice or prediction wording: {matched_words}.
Rewrite the answer from scratch using strictly neutral, past-tense, educational language about the historical data only.

MANDATORY RULES:
- NEVER give investment advice or predict future prices.
- Do NOT write ANY of these exact words or phrases anywhere, even in a negative sentence or disclaimer: {forbidden_list}.
- Do NOT use numbered lists, and do NOT invent or calculate any number outside the JSON.
- If split_flag is true, call the flagged move only a possible stock split or data adjustment, never a crash or collapse.
- End with this exact sentence: For learning only, not investment advice.

Original task:
{original_prompt}
"""


def get_api_key():
    # Read GROQ_API_KEY from Streamlit secrets first, then environment variables.
    try:
        key = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")
    except Exception:
        key = os.getenv("GROQ_API_KEY")
    return key.strip() if isinstance(key, str) else ""


def render_footer():
    # Always show the Responsible AI note and learning-only disclaimer at the bottom.
    st.divider()
    st.info(f"**Responsible AI note:** {RESPONSIBLE_AI_NOTE}")
    st.caption(DISCLAIMER)


def load_and_validate_csv(source):
    # Read CSV and fail cleanly on empty or unreadable files.
    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError:
        st.error("The CSV file is empty. Please upload a file with header and data rows.")
        st.stop()
    except Exception as exc:
        st.error(f"Could not read the CSV file: {exc}")
        st.stop()

    if df.empty:
        st.error("The CSV file contains no data rows.")
        st.stop()

    # Check required columns exactly (ignoring accidental outer whitespace).
    df.columns = [str(col).strip() for col in df.columns]
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        st.error(
            f"Missing required column(s): {', '.join(missing)}. "
            f"Expected: {', '.join(REQUIRED_COLUMNS)}."
        )
        st.stop()

    df = df[REQUIRED_COLUMNS].copy()

    # Clean symbol values and drop missing symbols.
    bad_symbol_mask = df["symbol"].isna() | (df["symbol"].astype(str).str.strip().isin(["", "nan", "None", "<NA>"]))
    if bad_symbol_mask.any():
        st.warning(f"Dropped {int(bad_symbol_mask.sum())} row(s) with missing symbol.")
        df = df.loc[~bad_symbol_mask].copy()
    df["symbol"] = df["symbol"].astype(str).str.strip()

    # Parse dates safely and drop unparseable rows.
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    bad_dates = int(df["date"].isna().sum())
    if bad_dates > 0:
        st.warning(f"Dropped {bad_dates} row(s) with unparseable dates.")
        df = df.dropna(subset=["date"]).copy()

    # Coerce price and volume columns to numeric and drop invalid rows.
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    bad_numeric_mask = (
        df[NUMERIC_COLUMNS].isna().any(axis=1)
        | (df["close"] <= 0)
        | (df["open"] <= 0)
        | (df["high"] <= 0)
        | (df["low"] <= 0)
        | (df["volume"] < 0)
    )
    bad_numeric = int(bad_numeric_mask.sum())
    if bad_numeric > 0:
        st.warning(f"Dropped {bad_numeric} row(s) with missing or invalid price/volume values.")
        df = df.loc[~bad_numeric_mask].copy()

    # Normalize to midnight timestamps, remove duplicate symbol-date rows, and sort.
    df["date"] = df["date"].dt.normalize()
    dup_count = int(df.duplicated(subset=["symbol", "date"]).sum())
    if dup_count > 0:
        st.warning(f"Dropped {dup_count} duplicate (symbol, date) row(s), keeping the last entry.")
        df = df.drop_duplicates(subset=["symbol", "date"], keep="last").copy()

    if df.empty:
        st.error("No valid rows remain after cleaning the CSV file.")
        st.stop()

    return df.sort_values(["date", "symbol"]).reset_index(drop=True)


def compute_stats(sub_df, symbol):
    # Compute every statistic in pandas (never in the AI).
    data = sub_df.sort_values("date").reset_index(drop=True).copy()
    data["daily_return"] = data["close"].pct_change()
    data["ma20"] = data["close"].rolling(20).mean()

    first_close = float(data["close"].iloc[0])
    last_close = float(data["close"].iloc[-1])
    period_return = last_close / first_close - 1.0

    daily_vol = data["daily_return"].std()
    has_vol = pd.notna(daily_vol)
    daily_vol_pct = round(float(daily_vol) * 100.0, 2) if has_vol else None
    annual_vol_pct = round(float(daily_vol) * (252 ** 0.5) * 100.0, 2) if has_vol else None

    high_idx = data["close"].idxmax()
    low_idx = data["close"].idxmin()
    highest_close = round(float(data.loc[high_idx, "close"]), 2)
    highest_close_date = data.loc[high_idx, "date"].strftime("%Y-%m-%d")
    lowest_close = round(float(data.loc[low_idx, "close"]), 2)
    lowest_close_date = data.loc[low_idx, "date"].strftime("%Y-%m-%d")
    avg_volume = int(round(float(data["volume"].mean())))

    ma20_available = len(data) >= 20
    latest_ma20 = round(float(data["ma20"].iloc[-1]), 2) if ma20_available else None

    # Flag extreme single-day moves as possible stock splits or data errors.
    valid_returns = data.dropna(subset=["daily_return"]).copy()
    valid_returns["is_split"] = (
        (valid_returns["daily_return"] <= SPLIT_DROP_THRESHOLD)
        | (valid_returns["daily_return"] >= SPLIT_GAIN_THRESHOLD)
    )

    split_events = [
        {
            "date": row["date"].strftime("%Y-%m-%d"),
            "return_pct": round(float(row["daily_return"]) * 100.0, 2),
            "note": SPLIT_LABEL,
        }
        for _, row in valid_returns[valid_returns["is_split"]].iterrows()
    ]

    def format_moves(frame):
        return [
            {
                "date": row["date"].strftime("%Y-%m-%d"),
                "return_pct": round(float(row["daily_return"]) * 100.0, 2),
                "note": SPLIT_LABEL if bool(row["is_split"]) else "",
            }
            for _, row in frame.iterrows()
        ]

    gains_df = valid_returns[valid_returns["daily_return"] > 0].nlargest(3, "daily_return")
    drops_df = valid_returns[valid_returns["daily_return"] < 0].nsmallest(3, "daily_return")

    stats = {
        "symbol": symbol,
        "start_date": data["date"].iloc[0].strftime("%Y-%m-%d"),
        "end_date": data["date"].iloc[-1].strftime("%Y-%m-%d"),
        "trading_days": int(len(data)),
        "first_close": round(first_close, 2),
        "last_close": round(last_close, 2),
        "period_return_pct": round(period_return * 100.0, 2),
        "daily_volatility_pct": daily_vol_pct,
        "annualized_volatility_pct": annual_vol_pct,
        "ma_window_days": 20,
        "ma20_available": ma20_available,
        "latest_ma20": latest_ma20,
        "highest_close": highest_close,
        "highest_close_date": highest_close_date,
        "lowest_close": lowest_close,
        "lowest_close_date": lowest_close_date,
        "average_volume": avg_volume,
        "top_3_gains": format_moves(gains_df),
        "top_3_drops": format_moves(drops_df),
        "split_flag": len(split_events) > 0,
        "split_events": split_events,
    }
    return data, stats


def build_stats_table(stats):
    # Format summary stats for display with st.dataframe.
    vol_daily = f"{stats['daily_volatility_pct']:.2f}%" if stats["daily_volatility_pct"] is not None else "Unavailable"
    vol_annual = f"{stats['annualized_volatility_pct']:.2f}%" if stats["annualized_volatility_pct"] is not None else "Unavailable"
    ma20_text = f"{stats['latest_ma20']:.2f}" if stats["ma20_available"] else "Unavailable (< 20 rows)"
    rows = [
        ("Symbol", stats["symbol"]),
        ("Date range", f"{stats['start_date']} to {stats['end_date']}"),
        ("Trading days", str(stats["trading_days"])),
        ("First close", f"{stats['first_close']:.2f}"),
        ("Last close", f"{stats['last_close']:.2f}"),
        ("Period return", f"{stats['period_return_pct']:+.2f}%"),
        ("Daily volatility (std)", vol_daily),
        ("Annualized volatility", vol_annual),
        ("Latest MA20", ma20_text),
        ("Highest close", f"{stats['highest_close']:.2f} ({stats['highest_close_date']})"),
        ("Lowest close", f"{stats['lowest_close']:.2f} ({stats['lowest_close_date']})"),
        ("Average volume", f"{stats['average_volume']:,}"),
        ("Possible split / data error", "Yes" if stats["split_flag"] else "No"),
    ]
    return pd.DataFrame(rows, columns=["Metric", "Value"])


def build_moves_table(stats):
    # Combine top 3 gains and top 3 drops into one readable table.
    rows = []
    for item in stats["top_3_gains"]:
        rows.append({"Type": "Gain", "Date": item["date"], "Return %": f"{item['return_pct']:+.2f}%", "Flag": item["note"]})
    for item in stats["top_3_drops"]:
        rows.append({"Type": "Drop", "Date": item["date"], "Return %": f"{item['return_pct']:+.2f}%", "Flag": item["note"]})
    return pd.DataFrame(rows, columns=["Type", "Date", "Return %", "Flag"])


def find_advice_words(text):
    # Scan AI output for forbidden advice/prediction phrases using word boundaries.
    found = []
    for phrase in ADVICE_WORDS:
        pattern = r"\b" + r"\s+".join(re.escape(part) for part in phrase.split()) + r"\b"
        if re.search(pattern, text, flags=re.IGNORECASE):
            found.append(phrase)
    return found


def collect_allowed_values(obj, nums, pcts, dates, key_name=""):
    # Recursively gather numbers, percentages, and ISO dates from the stats payload.
    if isinstance(obj, dict):
        for k, v in obj.items():
            collect_allowed_values(v, nums, pcts, dates, str(k))
    elif isinstance(obj, list):
        for item in obj:
            collect_allowed_values(item, nums, pcts, dates, key_name)
    elif isinstance(obj, bool) or obj is None:
        return
    elif isinstance(obj, (int, float)):
        val = float(obj)
        if key_name.endswith("_pct"):
            pcts.append(val)
        else:
            nums.append(val)
    elif isinstance(obj, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", obj):
        dates.add(obj)


def matches_with_rounding(value, sign, decimals, candidates):
    # Match exact value or rounding to 1 or 2 decimals (allowing unsigned magnitudes for drops).
    for cand in candidates:
        if sign == "-" and cand > 0:
            continue
        if sign == "+" and cand < 0:
            continue
        target = cand if sign in ("-", "+") else abs(cand)
        if (
            abs(value - target) <= 1e-6
            or abs(value - round(target, 1)) <= 1e-6
            or abs(value - round(target, 2)) <= 1e-6
        ):
            return True
        # Cover standard half-up rounding differences at 1 or 2 decimals.
        if decimals == 1 and abs(value - target) <= 0.050001:
            return True
        if decimals == 2 and abs(value - target) <= 0.005001:
            return True
    return False


def find_unverified_numbers(text, stats_payload):
    # Extract dates, numbers, and percentages from AI text and check them against stats_payload.
    nums, pcts, dates = [], [], set()
    collect_allowed_values(stats_payload, nums, pcts, dates)
    unverified = []

    date_pattern = r"\b\d{4}-\d{2}-\d{2}\b"
    for found_date in re.findall(date_pattern, text):
        if found_date not in dates:
            unverified.append(found_date)
    cleaned = re.sub(date_pattern, " ", text)

    num_pattern = r"(?<![A-Za-z0-9_])([-+]?)(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(\s*%|\s+percent\b)?"
    for match in re.finditer(num_pattern, cleaned, flags=re.IGNORECASE):
        sign, raw_num, pct_suffix = match.group(1), match.group(2), match.group(3)
        plain = raw_num.replace(",", "")
        decimals = len(plain.split(".")[1]) if "." in plain else 0
        try:
            value = float(sign + plain) if sign in ("-", "+") else float(plain)
        except ValueError:
            continue

        candidates = pcts if pct_suffix else nums
        if not matches_with_rounding(value, sign, decimals, candidates):
            unverified.append(match.group(0).strip())

    return unverified


def call_groq_once(client, prompt):
    # Wrap the Groq API request so network, rate-limit, and empty-output errors never crash the app.
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": "You explain historical stock statistics for beginners. Never give investment advice or predict prices.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_completion_tokens=2048,
        )
    except Exception as exc:
        return None, f"Groq API error: {exc}"

    if not response or not getattr(response, "choices", None):
        return None, "Groq returned an empty response."

    content = getattr(response.choices[0].message, "content", None)
    if not isinstance(content, str) or not content.strip():
        return None, "Groq returned blank or invalid text."

    return content.strip(), None


def generate_safe_text(client, prompt, stats_payload):
    # Call Groq, enforce ADVICE_WORDS with one strict retry, then verify all numbers.
    if client is None:
        return {"status": "error", "message": "Configure GROQ_API_KEY to enable AI.", "text": None, "unverified": []}
    text, error = call_groq_once(client, prompt)
    if error:
        return {"status": "error", "message": error, "text": None, "unverified": []}

    matched = find_advice_words(text)
    retried = False
    if matched:
        retried = True
        retry_prompt = STRICT_RETRY_PROMPT.format(
            matched_words=", ".join(matched),
            forbidden_list=", ".join(ADVICE_WORDS),
            original_prompt=prompt,
        )
        text, error = call_groq_once(client, retry_prompt)
        if error:
            return {"status": "error", "message": error, "text": None, "unverified": []}

        # Never return or display rejected text if the retry also fails.
        if find_advice_words(text):
            return {
                "status": "rejected",
                "message": (
                    "The AI response was blocked because it contained advice or prediction "
                    "language even after retrying. Showing only the pandas statistics instead."
                ),
                "text": None,
                "unverified": [],
            }

    unverified = find_unverified_numbers(text, stats_payload)
    return {
        "status": "ok",
        "message": "Passed safety check after one stricter retry." if retried else "",
        "text": text,
        "unverified": unverified,
    }


def render_ai_result(result, fallback_df, download_label=None, download_filename=None):
    # Display a verified AI response, warnings, or pandas-only fallback.
    if result["status"] == "error":
        st.error(result["message"])
        return
    if result["status"] == "rejected":
        st.warning(result["message"])
        st.dataframe(fallback_df, hide_index=True)
        return

    if result["message"]:
        st.caption(result["message"])
    if result["unverified"]:
        st.warning(UNVERIFIED_NUMBERS_WARNING)
        st.caption(f"Unverified token(s): {', '.join(result['unverified'])}")

    st.markdown(result["text"])
    if download_label and download_filename:
        st.download_button(
            label=download_label,
            data=result["text"],
            file_name=download_filename,
            mime="text/plain",
        )


def main():
    st.set_page_config(page_title="Stock Price Trend Narrator", layout="wide")
    st.title("Stock Price Trend Narrator")
    st.warning(DISCLAIMER)

    api_key = get_api_key()
    client = Groq(api_key=api_key) if api_key else None
    if not client:
        st.info("Analytics work without a key. Configure GROQ_API_KEY in Streamlit secrets to enable AI explanations.")

    # Data upload and sample-data toggle.
    st.sidebar.header("Data & Filters")
    use_sample = st.sidebar.checkbox("Use sample data", value=True)
    uploaded_file = st.sidebar.file_uploader("Upload stock_prices.csv", type=["csv"])

    if use_sample:
        if uploaded_file is not None:
            st.sidebar.caption("Uncheck 'Use sample data' to use your uploaded file.")
        if not os.path.exists(SAMPLE_DATA_PATH):
            st.error(f"Sample file '{SAMPLE_DATA_PATH}' not found. Run `python generate_data.py` first.")
            render_footer()
            st.stop()
        df = load_and_validate_csv(SAMPLE_DATA_PATH)
    elif uploaded_file is not None:
        df = load_and_validate_csv(uploaded_file)
    else:
        st.info("Upload a CSV file or check 'Use sample data' in the sidebar to begin.")
        render_footer()
        st.stop()

    with st.expander(f"Preview cleaned data ({len(df):,} rows)", expanded=False):
        preview = df.copy()
        preview["date"] = preview["date"].dt.strftime("%Y-%m-%d")
        st.dataframe(preview.head(50), hide_index=True)

    # Sidebar selection controls.
    symbols = sorted(df["symbol"].unique().tolist())
    selected_symbol = st.sidebar.selectbox("Select symbol", symbols)

    min_date = df["date"].min().date()
    max_date = df["date"].max().date()
    date_selection = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    other_symbols = ["None"] + [s for s in symbols if s != selected_symbol]
    compare_symbol = st.sidebar.selectbox("Compare with second symbol", other_symbols)

    if not isinstance(date_selection, (tuple, list)) or len(date_selection) != 2:
        st.info("Please select both a start date and an end date.")
        render_footer()
        st.stop()

    start_date, end_date = date_selection
    if start_date > end_date:
        st.warning("Start date must be on or before end date.")
        render_footer()
        st.stop()

    start_ts = pd.Timestamp(start_date)
    end_ts = pd.Timestamp(end_date)

    # Filter data for the primary symbol and date range.
    st.header(f"{selected_symbol} Overview")
    symbol_df = df[
        (df["symbol"] == selected_symbol)
        & (df["date"] >= start_ts)
        & (df["date"] <= end_ts)
    ].copy()

    if symbol_df.empty:
        # Edge case (a): no trading days in range; stop this section and never call the AI.
        st.warning(f"No trading days found for {selected_symbol} between {start_date} and {end_date}.")
    else:
        calc_df, stats = compute_stats(symbol_df, selected_symbol)

        # Edge case (c): warn about possible stock split or data error.
        if stats["split_flag"]:
            flagged = ", ".join(f"{e['date']} ({e['return_pct']:+.2f}%)" for e in stats["split_events"])
            st.warning(f"Detected {SPLIT_LABEL} for {selected_symbol}: {flagged}.")

        # Edge case (b): fewer than 20 rows means MA20 is unavailable.
        if not stats["ma20_available"]:
            st.info(
                f"Only {stats['trading_days']} trading day(s) in range. "
                "The 20-day moving average (MA20) is unavailable (needs at least 20 rows)."
            )

        # Key metrics row.
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Period Return", f"{stats['period_return_pct']:+.2f}%")
        c2.metric(
            "Daily Volatility",
            f"{stats['daily_volatility_pct']:.2f}%" if stats["daily_volatility_pct"] is not None else "N/A",
        )
        c3.metric(
            "Annualized Volatility",
            f"{stats['annualized_volatility_pct']:.2f}%" if stats["annualized_volatility_pct"] is not None else "N/A",
        )
        c4.metric("Last Close", f"{stats['last_close']:.2f}")
        c5.metric("Avg Volume", f"{stats['average_volume']:,}")

        # Line chart of close and MA20 using st.line_chart only.
        st.subheader("Close Price and 20-Day Moving Average")
        chart_cols = ["close", "ma20"] if stats["ma20_available"] else ["close"]
        chart_df = calc_df.set_index("date")[chart_cols].rename(
            columns={"close": "Close", "ma20": "MA20"}
        )
        st.line_chart(chart_df)

        # Statistics and biggest-moves tables.
        stats_table = build_stats_table(stats)
        moves_table = build_moves_table(stats)
        left, right = st.columns(2)
        with left:
            st.subheader("Statistics")
            st.dataframe(stats_table, hide_index=True)
        with right:
            st.subheader("Biggest Moves (Top 3 Gains & Drops)")
            if moves_table.empty:
                st.info("Not enough trading days to compute daily moves.")
            else:
                st.dataframe(moves_table, hide_index=True)

        # AI buttons (a) and (b) — send only computed summary stats.
        st.subheader("AI Explanations")
        selection_key = f"{selected_symbol}|{stats['start_date']}|{stats['end_date']}|{stats['trading_days']}"
        b1, b2 = st.columns(2)

        if b1.button("Generate Trend Narrative", type="primary"):
            prompt = NARRATIVE_PROMPT.format(stats_json=json.dumps(stats, indent=2))
            with st.spinner("Writing trend narrative..."):
                st.session_state["narrative_key"] = selection_key
                st.session_state["narrative_result"] = generate_safe_text(client, prompt, stats)

        if b2.button("Explain Terms (Moving Average & Volatility)"):
            terms_payload = {
                "symbol": stats["symbol"],
                "trading_days": stats["trading_days"],
                "ma_window_days": 20,
                "trading_days_per_year": 252,
                "ma20_available": stats["ma20_available"],
                "latest_ma20": stats["latest_ma20"],
                "last_close": stats["last_close"],
                "daily_volatility_pct": stats["daily_volatility_pct"],
                "annualized_volatility_pct": stats["annualized_volatility_pct"],
            }
            prompt = TERMS_PROMPT.format(stats_json=json.dumps(terms_payload, indent=2))
            with st.spinner("Explaining terms..."):
                st.session_state["terms_key"] = selection_key
                st.session_state["terms_result"] = generate_safe_text(client, prompt, terms_payload)

        if st.session_state.get("narrative_key") == selection_key and "narrative_result" in st.session_state:
            st.markdown("#### Trend Narrative")
            render_ai_result(
                st.session_state["narrative_result"],
                stats_table,
                download_label="Download narrative (.txt)",
                download_filename=f"{selected_symbol}_{stats['start_date']}_{stats['end_date']}_narrative.txt",
            )

        if st.session_state.get("terms_key") == selection_key and "terms_result" in st.session_state:
            st.markdown("#### Term Explanations")
            render_ai_result(st.session_state["terms_result"], stats_table)

    # Comparison mode (Rule 7, 8d, 9c, 14).
    if compare_symbol != "None":
        st.divider()
        st.header(f"Comparison: {selected_symbol} vs {compare_symbol}")

        df_a = df[(df["symbol"] == selected_symbol) & (df["date"] >= start_ts) & (df["date"] <= end_ts)]
        df_b = df[(df["symbol"] == compare_symbol) & (df["date"] >= start_ts) & (df["date"] <= end_ts)]
        common_dates = sorted(set(df_a["date"]).intersection(set(df_b["date"])))

        if not common_dates:
            st.warning(
                f"No overlapping trading dates for {selected_symbol} and {compare_symbol} "
                f"between {start_date} and {end_date}."
            )
            render_footer()
            st.stop()

        df_a = df_a[df_a["date"].isin(common_dates)].sort_values("date").reset_index(drop=True)
        df_b = df_b[df_b["date"].isin(common_dates)].sort_values("date").reset_index(drop=True)
        _, stats_a = compute_stats(df_a, selected_symbol)
        _, stats_b = compute_stats(df_b, compare_symbol)

        st.caption(
            f"Using {len(common_dates)} shared trading day(s): "
            f"{stats_a['start_date']} to {stats_a['end_date']}."
        )

        if stats_a["split_flag"] or stats_b["split_flag"]:
            st.warning(
                f"At least one symbol has a {SPLIT_LABEL} in the shared range. "
                "Raw returns and volatility may reflect a split or data adjustment."
            )

        # Rebase both closing-price series to 100 on the first shared trading day.
        rebased = pd.DataFrame(
            {
                selected_symbol: (df_a["close"].values / float(df_a["close"].iloc[0])) * 100.0,
                compare_symbol: (df_b["close"].values / float(df_b["close"].iloc[0])) * 100.0,
            },
            index=df_a["date"],
        )
        st.subheader("Rebased Close Prices (Start = 100)")
        st.line_chart(rebased)

        table_a = build_stats_table(stats_a).rename(columns={"Value": selected_symbol})
        table_b = build_stats_table(stats_b).rename(columns={"Value": compare_symbol})
        side_by_side = table_a.merge(table_b, on="Metric")
        st.dataframe(side_by_side, hide_index=True)

        compare_key = f"{selected_symbol}|{compare_symbol}|{stats_a['start_date']}|{stats_a['end_date']}|{len(common_dates)}"
        if st.button(f"Compare {selected_symbol} and {compare_symbol} with AI"):
            compare_payload = {
                "shared_trading_days": len(common_dates),
                "rebase_start": 100,
                "symbol_a": stats_a,
                "symbol_b": stats_b,
            }
            prompt = COMPARE_PROMPT.format(stats_json=json.dumps(compare_payload, indent=2))
            with st.spinner("Comparing symbols..."):
                st.session_state["compare_key"] = compare_key
                st.session_state["compare_result"] = generate_safe_text(client, prompt, compare_payload)

        if st.session_state.get("compare_key") == compare_key and "compare_result" in st.session_state:
            st.markdown("#### Comparison Narrative")
            render_ai_result(
                st.session_state["compare_result"],
                side_by_side,
                download_label="Download comparison (.txt)",
                download_filename=(
                    f"{selected_symbol}_vs_{compare_symbol}_"
                    f"{stats_a['start_date']}_{stats_a['end_date']}_comparison.txt"
                ),
            )

    render_footer()


if __name__ == "__main__":
    main()
