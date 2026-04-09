import cohere
import datetime
import pandas as pd
import dateparser
from expense_manager import load_data

API_KEY = "DRUs8Xn2Rv8dkEMOHY7zf9XkBiK7ZnI31Qxw5Knj"
co = cohere.Client(API_KEY)

# Get financial tips
def get_financial_tips():
    return [
        "💡 Track every rupee you spend for a week.",
        "💡 Set a monthly budget and monitor it weekly.",
        "💡 Try the 50/30/20 rule: 50% needs, 30% wants, 20% savings.",
        "💡 Avoid buying on impulse. Wait 24 hours before big purchases.",
        "💡 Review and cancel unused subscriptions regularly.",
    ]

# Filter data by a parsed timeframe
def filter_by_timeframe(df, user_input):
    user_input = user_input.lower()
    today = pd.Timestamp.today()

    if "last week" in user_input:
        return df[df["Date"] >= today - pd.Timedelta(days=7)]

    elif "this month" in user_input:
        return df[df["Date"].dt.month == today.month]

    elif "last month" in user_input:
        last_month = today.month - 1 or 12
        return df[df["Date"].dt.month == last_month]

    else:
        parsed = dateparser.parse(user_input)
        if parsed:
            return df[df["Date"].dt.month == parsed.month]
    return df

# Main handler
def handle_query(user_input):
    df = load_data()
    if df.empty:
        return "❌ No transactions available to answer your question."

    user_input = user_input.lower()
    df["Date"] = pd.to_datetime(df["Date"], errors='coerce')

    # Total expense
    if "total expense" in user_input:
        total_exp = df[df["Type"] == "Expense"]["Amount"].sum()
        return f"💸 Your total expense is ₹{total_exp:.2f}"

    # Total income
    elif "total income" in user_input:
        total_inc = df[df["Type"] == "Income"]["Amount"].sum()
        return f"💰 Your total income is ₹{total_inc:.2f}"

    # Balance
    elif "balance" in user_input:
        income = df[df["Type"] == "Income"]["Amount"].sum()
        expense = df[df["Type"] == "Expense"]["Amount"].sum()
        return f"🔄 Your current balance is ₹{income - expense:.2f}"

    # This month expense/income
    elif "this month" in user_input:
        this_month = df[df["Date"].dt.month == datetime.datetime.now().month]
        if "expense" in user_input:
            exp = this_month[this_month["Type"] == "Expense"]["Amount"].sum()
            return f"📅 This month's expenses: ₹{exp:.2f}"
        elif "income" in user_input:
            inc = this_month[this_month["Type"] == "Income"]["Amount"].sum()
            return f"📅 This month's income: ₹{inc:.2f}"

    # Category-wise expense
    elif "category" in user_input or "spend on" in user_input:
        cat_data = df[df["Type"] == "Expense"].groupby("Category")["Amount"].sum().sort_values(ascending=False)
        response = "📊 Expenses by Category:\n"
        for cat, amt in cat_data.items():
            response += f"- {cat}: ₹{amt:.2f}\n"
        return response

    # Last X transactions
    elif "last" in user_input and "transactions" in user_input:
        words = user_input.split()
        count = 5
        for word in words:
            if word.isdigit():
                count = int(word)
                break
        recent = df.sort_values(by="Date", ascending=False).head(count)
        return f"🧾 Last {count} transactions:\n\n{recent.to_string(index=False)}"

    # Filter by date
    elif any(k in user_input for k in ["week", "month", "january", "february", "march", "april",
                                       "may", "june", "july", "august", "september", "october",
                                       "november", "december"]):
        filtered = filter_by_timeframe(df, user_input)
        total_exp = filtered[filtered["Type"] == "Expense"]["Amount"].sum()
        total_inc = filtered[filtered["Type"] == "Income"]["Amount"].sum()
        return f"🗓️ For that period:\nIncome: ₹{total_inc:.2f}\nExpense: ₹{total_exp:.2f}"

    # Ask for tips
    elif "tip" in user_input or "advice" in user_input:
        tips = get_financial_tips()
        return "\n".join(tips)

    # Fallback to Cohere LLM
    else:
        cohere_response = co.generate(
            model="command-light",
            prompt=f"You are a smart finance assistant. Answer this user question politely:\n{user_input}",
            max_tokens=80
        )
        return f"🤖 {cohere_response.generations[0].text.strip()}"
