import pandas as pd
from sklearn.linear_model import LinearRegression
from expense_manager import load_data

def _parse_dates_robust(series: pd.Series) -> pd.Series:
    """Parse dates even if formats are mixed."""
    # Pandas ≥ 2.2 supports format="mixed"; fall back if not available
    try:
        return pd.to_datetime(series, format="mixed", errors="coerce")
    except TypeError:
        # For older pandas: best-effort parse
        return pd.to_datetime(series, errors="coerce")

def prepare_monthly_data() -> pd.DataFrame:
    df = load_data().copy()

    # Robust date parsing
    df["Date"] = _parse_dates_robust(df["Date"])
    df = df.dropna(subset=["Date"])

    # Ensure numeric amounts
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df = df.dropna(subset=["Amount"])

    # Keep only expenses and aggregate monthly
    expenses = df[df["Type"] == "Expense"].copy()
    if expenses.empty:
        return pd.DataFrame(columns=["Date", "Amount", "t"])

    monthly = (
        expenses.set_index("Date")
        .resample("M")["Amount"]
        .sum()
        .reset_index()
        .sort_values("Date")
        .reset_index(drop=True)
    )

    # Time index for regression
    monthly["t"] = range(1, len(monthly) + 1)
    return monthly

def predict_next_month_expense() -> str:
    data = prepare_monthly_data()
    if len(data) < 2:
        return "📉 Not enough monthly expense data to predict. Add more transactions across at least 2 months."

    X = data[["t"]]
    y = data["Amount"]

    model = LinearRegression().fit(X, y)
    next_t = data["t"].iloc[-1] + 1
    pred = model.predict([[next_t]])[0]

    # Build a friendly next-month label
    last_month_period = data["Date"].iloc[-1].to_period("M")
    next_month_label = (last_month_period + 1).strftime("%Y-%m")

    return f"🔮 Predicted expense for {next_month_label}: ₹{pred:.2f}"
