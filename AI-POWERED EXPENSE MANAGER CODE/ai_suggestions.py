import pandas as pd

def generate_suggestions(df):
    if df.empty or 'Date' not in df.columns:
        return "No data available for suggestions."

    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df = df.dropna(subset=['Date'])

    recent_month = df['Date'].dt.to_period("M").max()
    last_month_data = df[df['Date'].dt.to_period("M") == recent_month]
    category_spending = last_month_data[last_month_data['Type'] == 'Expense'].groupby('Category')['Amount'].sum()

    if category_spending.empty:
        return "Not enough expense data to generate suggestions."

    max_category = category_spending.idxmax()
    amount_spent = category_spending.max()

    # Sample suggestion templates
    suggestions = {
        'Food': f"You spent ₹{amount_spent:.0f} on food last month. Consider cooking at home to save ₹{int(amount_spent * 0.3)}.",
        'Transport': f"₹{amount_spent:.0f} went into transport. Using public transport could save you around ₹{int(amount_spent * 0.25)}.",
        'Entertainment': f"You spent ₹{amount_spent:.0f} on entertainment. Limiting subscriptions could save ₹{int(amount_spent * 0.4)}.",
        'Shopping': f"₹{amount_spent:.0f} on shopping! Maybe avoid impulse buys to save ₹{int(amount_spent * 0.35)}.",
    }

    return suggestions.get(max_category, f"You spent ₹{amount_spent:.0f} on {max_category}. Try reducing it next month to save more.")
