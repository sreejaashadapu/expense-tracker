import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

st.title("💰 Personal Expense Tracker")
st.info("You can either upload a CSV file OR add expenses manually.")

file_path = "expenses.csv"

# ---------------- SESSION STATE INIT ----------------
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(columns=["Date", "Category", "Amount", "Payment_Mode"])
    st.session_state.use_uploaded = False

# ---------------- UPLOAD ----------------
st.write("## 📂 Upload Your Expense File (Optional)")
uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

# ⭐ FIX: Load file only ONCE
if uploaded_file is not None and not st.session_state.use_uploaded:
    st.session_state.df = pd.read_csv(uploaded_file)
    st.session_state.df["Date"] = pd.to_datetime(st.session_state.df["Date"])
    st.session_state.use_uploaded = True

# ---------------- ADD EXPENSE ----------------
st.write("## ➕ Add New Expense")

with st.form("expense_form"):
    date = st.date_input("Select Date")
    category = st.selectbox("Category", ["Food", "Travel", "Shopping", "Bills"])
    amount = st.number_input("Amount", min_value=0)
    payment = st.selectbox("Payment Mode", ["UPI", "Cash", "Card"])

    submit = st.form_submit_button("Add Expense")

    if submit:
        new_data = pd.DataFrame({
            "Date": [pd.to_datetime(date)],
            "Category": [category],
            "Amount": [amount],
            "Payment_Mode": [payment]
        })

        st.session_state.df = pd.concat([st.session_state.df, new_data], ignore_index=True)

        st.success("✅ Expense Added Successfully!")
        st.rerun()

# ---------------- DELETE ----------------
st.write("## 🗑️ Delete Expense")

if not st.session_state.df.empty:
    row_to_delete = st.selectbox("Select row index to delete", st.session_state.df.index)

    if st.button("Delete Selected Expense"):
        st.session_state.df = st.session_state.df.drop(row_to_delete).reset_index(drop=True)

        st.success("✅ Expense deleted successfully!")
        st.rerun()

# ---------------- SAVE DATA ----------------
# ⭐ Always save (real-world behavior)
st.session_state.df.to_csv(file_path, index=False)

# ---------------- SHOW DATA ----------------
st.write("## 📄 Your Data")
st.write(st.session_state.df)

# ---------------- BUDGET ----------------
st.write("## 💰 Set Your Budget")
budget = st.number_input("Enter your budget", min_value=0, value=6000)

# ---------------- TOTAL ----------------
total_expense = st.session_state.df["Amount"].sum()
st.write(f"## 💸 Total Expense: {total_expense}")

# ---------------- CATEGORY ----------------
category_expense = st.session_state.df.groupby("Category")["Amount"].sum()

st.write("## 📊 Expense by Category")
st.write(category_expense)

# ---------------- BAR + PIE ----------------
if not category_expense.empty:
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))

    category_expense.plot(kind='bar', ax=ax[0])
    ax[0].set_title("Category-wise Expense")

    category_expense.plot(kind='pie', autopct='%1.1f%%', ax=ax[1])
    ax[1].set_title("Distribution")

    st.pyplot(fig)

# ---------------- MONTHLY TREND ----------------
if not st.session_state.df.empty:
    df_temp = st.session_state.df.copy()
    df_temp["Date"] = pd.to_datetime(df_temp["Date"])
    df_temp["Month"] = df_temp["Date"].dt.month

    monthly_expense = df_temp.groupby("Month")["Amount"].sum()

    st.write("## 📈 Monthly Trend")
    st.write(monthly_expense)

    if len(monthly_expense) > 1:
        st.line_chart(monthly_expense)
    else:
        st.bar_chart(monthly_expense)

# ---------------- INSIGHTS ----------------
if not category_expense.empty:
    max_category = category_expense.idxmax()
    max_value = category_expense.max()

    st.write(f"## 🔥 Highest Spending: {max_category} ({max_value})")

# ---------------- OVERSPENDING ----------------
if not category_expense.empty:
    average = category_expense.mean()

    st.write("## ⚠️ Overspending Alerts")
    for cat, val in category_expense.items():
        if val > average:
            st.warning(f"You are spending more on {cat} ({val})")

# ---------------- BUDGET ANALYSIS ----------------
st.write("## 🎯 Budget Analysis")

if total_expense > budget:
    st.error(f"❌ You exceeded budget by {total_expense - budget}")
else:
    st.success(f"✅ Within budget. Remaining: {budget - total_expense}")