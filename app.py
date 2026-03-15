import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import requests
import streamlit as st
from pathlib import Path

st.set_page_config(page_title="Apple Financial Dashboard", layout="wide")

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 11

# ---------- Helper functions ----------
def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(col).strip().lower().replace(" ", "_") for col in df.columns]
    return df


def format_money(value):
    if pd.isna(value):
        return "N/A"
    value = float(value)
    if abs(value) >= 1_000_000_000_000:
        return f"${value / 1_000_000_000_000:.2f}T"
    elif abs(value) >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    elif abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    elif abs(value) >= 1_000:
        return f"${value / 1_000:.2f}K"
    return f"${value:,.2f}"


def add_moving_average(df: pd.DataFrame, column: str = "close", window: int = 30) -> pd.DataFrame:
    df = df.copy()
    df[f"{column}_ma_{window}"] = df[column].rolling(window=window).mean()
    return df


def latest_value(df: pd.DataFrame, metric_name: str):
    x = df[df["metric"] == metric_name].sort_values("date")
    if x.empty:
        return np.nan
    return x["value"].iloc[-1]


def get_metric(df: pd.DataFrame, metric_name: str) -> pd.DataFrame:
    x = df[df["metric"] == metric_name].sort_values("date").copy()
    return x[["date", "value"]]


def classify_price_zone(price):
    if price < 100:
        return "Low"
    elif price < 200:
        return "Medium"
    return "High"


class AppleDataLoader:
    def __init__(self, hist_path, income_path, balance_path):
        self.hist_path = hist_path
        self.income_path = income_path
        self.balance_path = balance_path

    def load_data(self):
        hist = pd.read_csv(self.hist_path)
        income = pd.read_csv(self.income_path)
        balance = pd.read_csv(self.balance_path)
        return hist, income, balance

    def prepare_historical(self, hist_df: pd.DataFrame) -> pd.DataFrame:
        hist_df = clean_columns(hist_df)
        hist_df["date"] = pd.to_datetime(hist_df["date"], errors="coerce", utc=True)
        hist_df["date"] = hist_df["date"].dt.tz_localize(None)

        numeric_cols = ["open", "high", "low", "close", "volume", "dividends", "stock_splits"]
        for col in numeric_cols:
            if col in hist_df.columns:
                hist_df[col] = pd.to_numeric(hist_df[col], errors="coerce")

        hist_df = hist_df.dropna(subset=["date"]).sort_values("date")
        hist_df["year_month"] = hist_df["date"].dt.to_period("M").astype(str)
        hist_df["price_zone"] = hist_df["close"].apply(classify_price_zone)
        return hist_df

    def prepare_statement(self, df: pd.DataFrame) -> pd.DataFrame:
        df = clean_columns(df)

        first_col = df.columns[0]
        df = df.rename(columns={first_col: "metric"})

        long_df = df.melt(id_vars="metric", var_name="date", value_name="value")
        long_df["date"] = pd.to_datetime(long_df["date"], errors="coerce")
        long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce")
        long_df = long_df.dropna(subset=["date"]).sort_values(["metric", "date"])
        return long_df


@st.cache_data
def load_and_prepare_data():
    loader = AppleDataLoader(
        "AAPL_Historical.csv",
        "AAPL_Income_Statement.csv",
        "AAPL_Balance_Sheet.csv",
    )
    hist_raw, income_raw, balance_raw = loader.load_data()
    hist_clean = loader.prepare_historical(hist_raw)
    income_long = loader.prepare_statement(income_raw)
    balance_long = loader.prepare_statement(balance_raw)
    return hist_clean, income_long, balance_long


def fetch_latest_aapl_quote():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=5d&interval=1d"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        result = data["chart"]["result"][0]
        meta = result.get("meta", {})
        closes = result.get("indicators", {}).get("quote", [{}])[0].get("close", [])

        latest_close = None
        for val in reversed(closes):
            if val is not None:
                latest_close = float(val)
                break

        return {
            "symbol": meta.get("symbol", "AAPL"),
            "currency": meta.get("currency", "USD"),
            "current_price": meta.get("regularMarketPrice", latest_close),
            "previous_close": meta.get("chartPreviousClose", np.nan),
            "exchange": meta.get("exchangeName", "N/A"),
            "error": None,
        }
    except requests.exceptions.Timeout:
        return {"error": "API request timed out."}
    except requests.exceptions.RequestException as e:
        return {"error": f"API request failed: {e}"}
    except (KeyError, IndexError, ValueError, TypeError):
        return {"error": "Unexpected API response format."}


# ---------- Page ----------
st.title("Apple Financial Dashboard")
st.caption("Converted from your Jupyter notebook into a Streamlit app.")

required_files = [
    Path("AAPL_Historical.csv"),
    Path("AAPL_Income_Statement.csv"),
    Path("AAPL_Balance_Sheet.csv"),
]
missing_files = [str(f) for f in required_files if not f.exists()]

if missing_files:
    st.error("Missing CSV files. Put these files in the same folder as app.py before deployment:")
    for f in missing_files:
        st.write(f"- {f}")
    st.stop()

hist_clean, income_long, balance_long = load_and_prepare_data()

# ---------- Latest metrics ----------
latest_revenue = latest_value(income_long, "Total Revenue")
latest_gross_profit = latest_value(income_long, "Gross Profit")
latest_operating_income = latest_value(income_long, "Operating Income")
latest_net_income = latest_value(income_long, "Net Income")
latest_assets = latest_value(balance_long, "Total Assets")
latest_liabilities = latest_value(balance_long, "Total Liabilities Net Minority Interest")
latest_debt = latest_value(balance_long, "Total Debt")
latest_equity = latest_value(balance_long, "Stockholders Equity")
latest_cash = latest_value(balance_long, "Cash And Cash Equivalents")
if pd.isna(latest_cash):
    latest_cash = latest_value(balance_long, "Cash Cash Equivalents And Short Term Investments")

roa = (latest_net_income / latest_assets * 100) if pd.notna(latest_assets) and latest_assets != 0 else np.nan
roe = (latest_net_income / latest_equity * 100) if pd.notna(latest_equity) and latest_equity != 0 else np.nan
operating_margin = (latest_operating_income / latest_revenue * 100) if pd.notna(latest_revenue) and latest_revenue != 0 else np.nan

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", format_money(latest_revenue))
c2.metric("Net Income", format_money(latest_net_income))
c3.metric("ROA", f"{roa:.2f}%" if pd.notna(roa) else "N/A")
c4.metric("ROE", f"{roe:.2f}%" if pd.notna(roe) else "N/A")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Assets", format_money(latest_assets))
c6.metric("Liabilities", format_money(latest_liabilities))
c7.metric("Debt", format_money(latest_debt))
c8.metric("Operating Margin", f"{operating_margin:.2f}%" if pd.notna(operating_margin) else "N/A")

# ---------- Market quote ----------
with st.expander("Latest AAPL market quote"):
    api_result = fetch_latest_aapl_quote()
    if api_result.get("error") is None:
        a1, a2, a3 = st.columns(3)
        a1.metric("Current Price", f"${api_result['current_price']:.2f}" if pd.notna(api_result["current_price"]) else "N/A")
        a2.metric("Previous Close", f"${api_result['previous_close']:.2f}" if pd.notna(api_result["previous_close"]) else "N/A")
        a3.metric("Exchange", api_result["exchange"])
    else:
        st.warning(api_result["error"])

# ---------- Tabs ----------
tab1, tab2, tab3, tab4 = st.tabs(["Price", "Income Statement", "Balance Sheet", "Data Preview"])

with tab1:
    st.subheader("Apple Closing Price Over Time")
    fig, ax = plt.subplots()
    ax.plot(hist_clean["date"], hist_clean["close"])
    ax.set_xlabel("Date")
    ax.set_ylabel("Closing Price (USD)")
    ax.grid(True)
    st.pyplot(fig)

    st.subheader("Monthly Trading Volume")
    monthly_volume = hist_clean.groupby("year_month", as_index=False)["volume"].sum()
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.bar(monthly_volume["year_month"], monthly_volume["volume"])
    ax.set_xlabel("Year-Month")
    ax.set_ylabel("Total Volume")
    plt.xticks(rotation=90)
    plt.tight_layout()
    st.pyplot(fig)

    st.subheader("Closing Price vs 30-Day Moving Average")
    hist_ma = add_moving_average(hist_clean, column="close", window=30)
    fig, ax = plt.subplots()
    ax.plot(hist_ma["date"], hist_ma["close"], label="Close Price")
    ax.plot(hist_ma["date"], hist_ma["close_ma_30"], label="30-Day Moving Average")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.legend()
    ax.grid(True)
    st.pyplot(fig)

with tab2:
    st.subheader("Revenue and Expenses with Operating Margin")
    revenue_trend = get_metric(income_long, "Total Revenue")
    expense_trend = get_metric(income_long, "Total Expenses")
    op_income_trend = get_metric(income_long, "Operating Income")

    if not revenue_trend.empty and not expense_trend.empty and not op_income_trend.empty:
        combined = pd.DataFrame({
            "date": revenue_trend["date"].values,
            "revenue": revenue_trend["value"].values,
            "expenses": expense_trend["value"].values if len(expense_trend) == len(revenue_trend) else np.nan,
            "operating_income": op_income_trend["value"].values if len(op_income_trend) == len(revenue_trend) else np.nan,
        })
        combined["operating_margin"] = np.where(
            combined["revenue"] != 0,
            combined["operating_income"] / combined["revenue"] * 100,
            np.nan,
        )

        fig, ax1 = plt.subplots()
        x = np.arange(len(combined))
        width = 0.35
        ax1.bar(x - width/2, combined["revenue"], width=width, label="Revenue")
        ax1.bar(x + width/2, combined["expenses"], width=width, label="Expenses")
        ax1.set_xticks(x)
        ax1.set_xticklabels(combined["date"].dt.year.astype(str))
        ax1.set_ylabel("Amount (USD)")
        ax1.legend(loc="upper left")
        ax2 = ax1.twinx()
        ax2.plot(x, combined["operating_margin"], marker="o")
        ax2.set_ylabel("Operating Margin (%)")
        plt.tight_layout()
        st.pyplot(fig)

    st.subheader("Gross Profit and Gross Margin Trend")
    gross_profit_trend = get_metric(income_long, "Gross Profit")
    revenue_trend = get_metric(income_long, "Total Revenue")
    if not gross_profit_trend.empty and not revenue_trend.empty:
        gross_margin = np.where(
            revenue_trend["value"] != 0,
            gross_profit_trend["value"].values / revenue_trend["value"].values * 100,
            np.nan,
        )
        fig, ax1 = plt.subplots()
        x = gross_profit_trend["date"].dt.year.astype(str)
        ax1.plot(x, gross_profit_trend["value"], marker="o")
        ax1.set_ylabel("Gross Profit (USD)")
        ax2 = ax1.twinx()
        ax2.plot(x, gross_margin, marker="s")
        ax2.set_ylabel("Gross Margin (%)")
        plt.tight_layout()
        st.pyplot(fig)

    st.subheader("Expense Breakdown")
    expense_metrics = [
        "Research And Development",
        "Selling General And Administration",
        "Interest Expense",
        "Tax Provision",
    ]
    expense_labels, expense_values = [], []
    for metric in expense_metrics:
        val = latest_value(income_long, metric)
        if pd.notna(val):
            expense_labels.append(metric)
            expense_values.append(val)
    if expense_values:
        fig, ax = plt.subplots(figsize=(8, 8))
        ax.pie(expense_values, labels=expense_labels, autopct="%1.1f%%")
        st.pyplot(fig)
    else:
        st.info("Expense breakdown metrics not available in dataset.")

with tab3:
    st.subheader("Assets vs Liabilities")
    assets_trend = get_metric(balance_long, "Total Assets")
    liabilities_trend = get_metric(balance_long, "Total Liabilities Net Minority Interest")
    if not assets_trend.empty and not liabilities_trend.empty:
        fig, ax = plt.subplots()
        x = np.arange(len(assets_trend))
        width = 0.35
        ax.bar(x - width/2, assets_trend["value"], width=width, label="Assets")
        ax.bar(x + width/2, liabilities_trend["value"], width=width, label="Liabilities")
        ax.set_xticks(x)
        ax.set_xticklabels(assets_trend["date"].dt.year.astype(str))
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)

    st.subheader("Debt vs Equity Trend")
    debt_trend = get_metric(balance_long, "Total Debt")
    equity_trend = get_metric(balance_long, "Stockholders Equity")
    if not debt_trend.empty and not equity_trend.empty:
        fig, ax = plt.subplots()
        ax.plot(debt_trend["date"].dt.year.astype(str), debt_trend["value"], marker="o", label="Debt")
        ax.plot(equity_trend["date"].dt.year.astype(str), equity_trend["value"], marker="s", label="Equity")
        ax.legend()
        ax.grid(True)
        plt.tight_layout()
        st.pyplot(fig)

with tab4:
    st.subheader("Historical Data")
    st.dataframe(hist_clean.head())

    st.subheader("Income Statement (long format)")
    st.dataframe(income_long.head())

    st.subheader("Balance Sheet (long format)")
    st.dataframe(balance_long.head())

    summary_df = pd.DataFrame({
        "Metric": [
            "Latest Revenue", "Latest Gross Profit", "Latest Operating Income", "Latest Net Income",
            "Latest Total Assets", "Latest Total Liabilities", "Latest Total Debt", "Latest Equity",
            "ROA", "ROE", "Operating Margin"
        ],
        "Value": [
            format_money(latest_revenue), format_money(latest_gross_profit), format_money(latest_operating_income),
            format_money(latest_net_income), format_money(latest_assets), format_money(latest_liabilities),
            format_money(latest_debt), format_money(latest_equity),
            f"{roa:.2f}%" if pd.notna(roa) else "N/A",
            f"{roe:.2f}%" if pd.notna(roe) else "N/A",
            f"{operating_margin:.2f}%" if pd.notna(operating_margin) else "N/A",
        ],
    })
    st.subheader("Summary Table")
    st.dataframe(summary_df, use_container_width=True)

st.markdown("---")
st.write(
    "This app was adapted from your notebook. For Streamlit Cloud deployment, upload `app.py`, `requirements.txt`, and the three CSV files to the same GitHub repository."
)
