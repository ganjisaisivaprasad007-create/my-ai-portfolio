import streamlit as st
import pandas as pd
from groq import Groq

st.set_page_config(
    page_title="Supplier Performance Evaluator",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Supplier Performance Evaluator")
st.caption("AI-powered supplier evaluation and procurement analytics")

st.sidebar.header("Configuration")
api_key = st.sidebar.text_input("Groq API Key", type="password")
uploaded = st.sidebar.file_uploader("Upload CSV", type=["csv"])

try:
    df = pd.read_csv(
        uploaded if uploaded else "data/purchase_orders.csv"
    )
except Exception as e:
    st.error(str(e))
    st.stop()

df["expected_date"] = pd.to_datetime(df["expected_date"])
df["received_date"] = pd.to_datetime(df["received_date"])

df["on_time"] = (
    df["received_date"] <= df["expected_date"]
).where(df["received_date"].notna())

df["spend"] = df["units_ordered"] * df["unit_price"]

result = df.groupby("supplier").agg(
    orders=("po_id", "count"),
    on_time=("on_time", "mean"),
    ordered=("units_ordered", "sum"),
    rejected=("units_rejected", "sum"),
    price=("unit_price", "mean"),
    spend=("spend", "sum")
).reset_index()

result["Delivery %"] = result["on_time"].fillna(0) * 100
result["Quality %"] = (
    1 - result["rejected"] / result["ordered"]
) * 100

result["Cost %"] = (
    result["price"].min() / result["price"]
) * 100

result["Score"] = (
    result["Delivery %"] * 0.4
    + result["Quality %"] * 0.4
    + result["Cost %"] * 0.2
)

result = result.sort_values("Score", ascending=False)
result = result.reset_index(drop=True)
result.index += 1

a, b, c, d = st.columns(4)

a.metric("Suppliers", len(result))
b.metric("Purchase Orders", len(df))
c.metric("Average Score", f"{result['Score'].mean():.1f}")
d.metric("Total Spend", f"{df['spend'].sum():,.2f}")

st.success(
    f"🏆 Top Supplier: {result.iloc[0]['supplier']}"
)

st.subheader("Supplier Leaderboard")

display = result[
    ["supplier", "orders", "Delivery %",
     "Quality %", "Cost %", "Score"]
].round(2)

st.dataframe(display, use_container_width=True)

st.subheader("Performance Analytics")

left, right = st.columns(2)

with left:
    st.bar_chart(result.set_index("supplier")["Score"])

with right:
    st.bar_chart(
        result.set_index("supplier")[
            ["Delivery %", "Quality %", "Cost %"]
        ]
    )

st.subheader("🤖 AI Supplier Insights")

supplier = st.selectbox(
    "Select Supplier", result["supplier"]
)

if st.button("Generate AI Evaluation"):
    if not api_key:
        st.warning("Enter your Groq API key in the sidebar.")
    else:
        selected = result[
            result["supplier"] == supplier
        ].to_string(index=False)

        try:
            with st.spinner("Analyzing supplier..."):
                client = Groq(api_key=api_key)

                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[{
                        "role": "user",
                        "content": (
                            "Evaluate this supplier using the "
                            "provided calculated metrics. "
                            "Explain strengths, weaknesses, risks "
                            "and improvement recommendations. "
                            "Do not change calculated scores.\n"
                            + selected
                        )
                    }]
                )

                st.markdown(
                    response.choices[0].message.content
                )
        except Exception as e:
            st.error(str(e))

st.download_button(
    "Download Supplier Report",
    display.to_csv(index=False),
    "supplier_report.csv",
    "text/csv"
)

with st.expander("View Purchase Order Data"):
    st.dataframe(df, use_container_width=True)