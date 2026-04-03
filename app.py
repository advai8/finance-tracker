import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# ------------------ DATABASE ------------------
conn = sqlite3.connect("finance.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    type TEXT,
    amount REAL,
    category TEXT,
    date TEXT
)
""")

# ------------------ UI ------------------
st.set_page_config(page_title="Finance Tracker", layout="wide")

st.title("💰 Personal Finance Tracker")
st.markdown("### Track your income and expenses easily 🚀")

# ------------------ INPUT SECTION ------------------
col1, col2, col3, col4 = st.columns(4)

type_ = col1.selectbox("Type", ["Income", "Expense"])
amount = col2.number_input("Amount", min_value=0.0, format="%.2f")
category = col3.text_input("Category")
date = col4.date_input("Date", datetime.today())

if st.button("Add Transaction"):
    c.execute(
        "INSERT INTO transactions VALUES (?, ?, ?, ?)",
        (type_, amount, category, str(date))
    )
    conn.commit()
    st.success("Transaction Added!")

# ------------------ DATA DISPLAY ------------------
df = pd.read_sql("SELECT * FROM transactions", conn)

st.subheader("📊 Transactions")
st.dataframe(df, use_container_width=True)

# ------------------ SUMMARY ------------------
total_income = df[df["type"] == "Income"]["amount"].sum()
total_expense = df[df["type"] == "Expense"]["amount"].sum()
balance = total_income - total_expense

st.subheader("💵 Summary")

col1, col2, col3 = st.columns(3)
col1.metric("💰 Income", f"₹{total_income:.2f}")
col2.metric("💸 Expense", f"₹{total_expense:.2f}")
col3.metric("💵 Balance", f"₹{balance:.2f}")

# ------------------ CHART ------------------
st.subheader("📈 Expense Breakdown")

if not df.empty:
    expense_df = df[df["type"] == "Expense"]

    if not expense_df.empty:
        category_sum = expense_df.groupby("category")["amount"].sum()

        fig, ax = plt.subplots()
        ax.pie(category_sum, labels=category_sum.index, autopct='%1.1f%%')
        ax.set_title("Expenses by Category")

        st.pyplot(fig)
    else:
        st.info("No expenses to display")

# ------------------ CLEAR BUTTON ------------------
st.subheader("⚙️ Options")

if st.button("🗑️ Clear All Data"):
    c.execute("DELETE FROM transactions")
    conn.commit()
    st.success("All data cleared!")

# ------------------ MONTHLY ANALYSIS ------------------
st.subheader("📅 Monthly Analysis")

if not df.empty:
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M")

    monthly = df.groupby(["month", "type"])["amount"].sum().unstack().fillna(0)

    st.line_chart(monthly)