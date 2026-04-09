import pandas as pd
import os

DATA_FILE = 'data/transactions.csv'

def load_data():
    try:
        return pd.read_csv(DATA_FILE, parse_dates=['Date'])
    except FileNotFoundError:
        return pd.DataFrame(columns=["Date", "Type", "Category", "Amount", "Notes"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

def add_transaction(date, type_, category, amount, notes):
    df = load_data()
    new = pd.DataFrame([[date, type_, category, amount, notes]],
                       columns=["Date", "Type", "Category", "Amount", "Notes"])
    df = pd.concat([df, new], ignore_index=True)
    save_data(df)

def delete_transaction(index):
    df = load_data()
    if 0 <= index < len(df):
        df = df.drop(index).reset_index(drop=True)
        save_data(df)
        return True
    return False

def get_summary():
    df = load_data()
    income = df[df["Type"] == "Income"]["Amount"].sum()
    expense = df[df["Type"] == "Expense"]["Amount"].sum()
    return income, expense

def get_data_by_category():
    df = load_data()
    return df[df["Type"] == "Expense"].groupby("Category")["Amount"].sum()
