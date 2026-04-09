import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

from expense_manager import (
    load_data,
    add_transaction,
    get_summary,
    get_data_by_category,
    delete_transaction
)
from chatbot import handle_query
from predictor import predict_next_month_expense

# --------------- PAGE CONFIG + STYLE ---------------
st.set_page_config(page_title="AI Expense Manager", layout="wide")
st.markdown("""
    <style>
        .main { background-color: #f9f9f9; }
        .block-container { padding-top: 2rem; }
        .stMetric { font-size: 18px !important; }
        .sidebar .sidebar-content { background-color: #f1f3f6; }
    </style>
""", unsafe_allow_html=True)

# --------------- SIDEBAR NAVIGATION ---------------
st.sidebar.title("💡 Expense Manager")
menu = st.sidebar.radio("Choose an option", ["Dashboard", "Add Transaction", "Chatbot", "Predict"])

# --------------- DASHBOARD ---------------
if menu == "Dashboard":
    st.title("📊 Financial Dashboard")
    df = load_data()

    if df.empty:
        st.info("No transactions yet.")
    else:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        df = df.dropna(subset=['Date'])

        income, expense = get_summary()
        balance = income - expense

        col1, col2, col3 = st.columns(3)
        col1.metric("💰 Total Income", f"₹{income:.2f}")
        col2.metric("💸 Total Expense", f"₹{expense:.2f}")
        col3.metric("🧾 Balance", f"₹{balance:.2f}")

        # Pie Chart
        st.subheader("📂 Expenses by Category")
        pie = get_data_by_category()
        if not pie.empty:
            fig1, ax1 = plt.subplots()
            pie.plot(kind='pie', autopct='%1.1f%%', ax=ax1, colormap='tab20')
            ax1.set_ylabel('')
            ax1.set_title("Expense Distribution")
            st.pyplot(fig1)
        else:
            st.info("No expenses available to plot pie chart.")

        # Monthly Expense Bar Chart
        st.subheader("📅 Monthly Expense Trend")
        try:
            monthly_expense = df[df['Type'] == 'Expense'].groupby(df['Date'].dt.to_period("M"))['Amount'].sum()

            if not monthly_expense.empty:
                monthly_expense.index = monthly_expense.index.astype(str)
                fig2, ax2 = plt.subplots()
                monthly_expense.plot(kind='bar', color='#ff6f61', ax=ax2)
                ax2.set_title("Monthly Expenses")
                ax2.set_xlabel("Month")
                ax2.set_ylabel("Amount (₹)")
                st.pyplot(fig2)
            else:
                st.info("No monthly expenses to display.")
        except Exception as e:
            st.error(f"Could not generate monthly expense chart: {e}")

        # Smart AI Suggestions
        st.subheader("🧠 Smart Suggestions")
        try:
            food_spending = df[(df['Type'] == 'Expense') & (df['Category'].str.lower() == 'food')]['Amount'].sum()
            if food_spending > 2000:
                st.info(f"You spent ₹{food_spending:.0f} on food this month. Consider home cooking to save up to ₹{food_spending * 0.3:.0f}.")
            elif expense > income:
                st.warning("Your expenses exceed your income. Try reviewing your subscriptions and unnecessary spends.")
        except:
            pass

        # Data Table
        st.subheader("📋 All Transactions")
        st.dataframe(df)

        # Delete Option
        st.subheader("🗑️ Delete a Transaction")
        delete_idx = st.selectbox(
            "Select a transaction to delete",
            df.index,
            format_func=lambda i: f"{df.loc[i, 'Date'].date()} | {df.loc[i, 'Type']} | ₹{df.loc[i, 'Amount']} | {df.loc[i, 'Category']}"
        )
        if st.button("Delete Selected Transaction"):
            if delete_transaction(delete_idx):
                st.success("Transaction deleted successfully!")
                st.rerun()
            else:
                st.error("Failed to delete the transaction.")

# --------------- ADD TRANSACTION ---------------
elif menu == "Add Transaction":
    st.title("➕ Add a New Transaction")
    with st.form("entry_form"):
        date = st.date_input("Date")
        type_ = st.selectbox("Type", ["Income", "Expense"])
        category = st.text_input("Category")
        amount = st.number_input("Amount", min_value=0.0)
        notes = st.text_input("Notes")
        submitted = st.form_submit_button("Add")
        if submitted:
            add_transaction(date, type_, category, amount, notes)
            st.success("Transaction added successfully!")

# --------------- CHATBOT ---------------
elif menu == "Chatbot":
    st.title("🤖 Ask SynBot")
    with st.expander("📚 Sample Questions You Can Ask"):
        st.markdown("""
        - What is my total expense?
        - How much income this month?
        - Show my expenses by category
        - What’s my current balance?
        - How much did I spend on food?
        """)
    query = st.text_input("Ask something about your transactions")
    if st.button("Ask"):
        if query:
            response = handle_query(query)
            st.success(response)

# --------------- PREDICTION ---------------
elif menu == "Predict":
    st.title("🔮 Expense Prediction")
    result = predict_next_month_expense()
    st.info(result)

#to run the code
#streamlit run app.py

 