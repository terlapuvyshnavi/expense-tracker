# ============================================================
# APP.PY
# Smart Expense Tracker
#
# This is the main Streamlit application.
#
# It connects:
#
# app.py
#    ↓
# database.py
#    ↓
# Supabase PostgreSQL (persistent cloud database)
#
# app.py
#    ↓
# analysis.py
#    ↓
# Pandas / Calculations / Recommendations
# ============================================================


# ============================================================
# IMPORT LIBRARIES
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px


# ============================================================
# IMPORT DATABASE FUNCTIONS
# ============================================================

from database import (
    get_supabase_client,
    initialize_database,
    add_expense,
    get_expenses,
    add_budget,
    get_budgets,
    add_savings_goal,
    get_savings_goal,
    get_all_months
)


# ============================================================
# IMPORT ANALYSIS FUNCTIONS
# ============================================================

from analysis import (
    create_dataframe,
    total_expenses,
    category_analysis,
    highest_category,
    calculate_savings,
    budget_analysis,
    monthly_spending_trend,
    spending_recommendations
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)


# ============================================================
# SUPABASE AUTHENTICATION
# ============================================================

try:
    supabase = get_supabase_client()
except Exception as exc:
    st.error("Cloud database setup is not complete.")
    st.info("Follow the setup instructions in README.md and run supabase_setup.sql.")
    st.code(str(exc))
    st.stop()

# Restore the signed-in user's Supabase session on each Streamlit rerun.
if st.session_state.get("supabase_access_token") and st.session_state.get("supabase_refresh_token"):
    try:
        supabase.auth.set_session(
            st.session_state["supabase_access_token"],
            st.session_state["supabase_refresh_token"],
        )
    except Exception:
        for key in ("supabase_access_token", "supabase_refresh_token", "supabase_user_id", "supabase_email"):
            st.session_state.pop(key, None)

if not st.session_state.get("supabase_user_id"):
    st.title("💰 Smart Expense Tracker")
    st.subheader("Sign in to your personal account")
    login_tab, signup_tab = st.tabs(["Login", "Create account"])

    with login_tab:
        with st.form("login_form"):
            login_email = st.text_input("Email", key="login_email")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submit = st.form_submit_button("Login", use_container_width=True)
        if login_submit:
            try:
                auth = supabase.auth.sign_in_with_password({"email": login_email, "password": login_password})
                if auth.session and auth.user:
                    st.session_state["supabase_access_token"] = auth.session.access_token
                    st.session_state["supabase_refresh_token"] = auth.session.refresh_token
                    st.session_state["supabase_user_id"] = str(auth.user.id)
                    st.session_state["supabase_email"] = auth.user.email or login_email
                    st.rerun()
                st.error("Login did not return a session. Check your email confirmation settings.")
            except Exception as exc:
                st.error(f"Login failed: {exc}")

    with signup_tab:
        with st.form("signup_form"):
            signup_email = st.text_input("Email", key="signup_email")
            signup_password = st.text_input("Password (at least 6 characters)", type="password", key="signup_password")
            signup_confirm = st.text_input("Confirm password", type="password", key="signup_confirm")
            signup_submit = st.form_submit_button("Create account", use_container_width=True)
        if signup_submit:
            if signup_password != signup_confirm:
                st.error("Passwords do not match.")
            elif len(signup_password) < 6:
                st.error("Use a password with at least 6 characters.")
            else:
                try:
                    auth = supabase.auth.sign_up({"email": signup_email, "password": signup_password})
                    if auth.session and auth.user:
                        st.session_state["supabase_access_token"] = auth.session.access_token
                        st.session_state["supabase_refresh_token"] = auth.session.refresh_token
                        st.session_state["supabase_user_id"] = str(auth.user.id)
                        st.session_state["supabase_email"] = auth.user.email or signup_email
                        st.rerun()
                    st.success("Account created. Check your email to confirm it, then log in.")
                except Exception as exc:
                    st.error(f"Account creation failed: {exc}")
    st.caption("Your expenses, budgets, and savings goals are private to your account.")
    st.stop()

user_id = st.session_state["supabase_user_id"]
st.sidebar.caption(f"Signed in as {st.session_state.get('supabase_email', '')}")
if st.sidebar.button("Log out"):
    try:
        supabase.auth.sign_out()
    finally:
        for key in ("supabase_access_token", "supabase_refresh_token", "supabase_user_id", "supabase_email"):
            st.session_state.pop(key, None)
        st.rerun()

# page_title
#     → Name displayed in the browser tab.
#
# page_icon
#     → Icon displayed in the browser tab.
#
# layout="wide"
#     → Uses the full width of the browser.


# ============================================================
# INITIALIZE DATABASE
# ============================================================

initialize_database(supabase)

# Cloud tables are created once by running supabase_setup.sql
# in the Supabase SQL Editor.


# ============================================================
# APPLICATION TITLE
# ============================================================

st.title("💰 Smart Expense Tracker")

st.write(
    "Track your expenses, manage budgets, "
    "monitor savings goals, and understand "
    "your spending habits."
)


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("⚙️ Expense Tracker")


# ============================================================
# MONTHLY SALARY
# ============================================================

st.sidebar.header("💰 Financial Details")

salary = st.sidebar.number_input(
    "Monthly Salary",
    min_value=0.0,
    value=30000.0,
    step=1000.0
)

# The user enters their monthly salary.
#
# min_value=0
#     → Salary cannot be negative.
#
# value=30000
#     → Default salary is ₹30,000.
#
# step=1000
#     → Buttons increase/decrease salary by ₹1,000.


# ============================================================
# ADD EXPENSE
# ============================================================

st.sidebar.header("➕ Add Expense")


# ------------------------------------------------------------
# EXPENSE DATE
# ------------------------------------------------------------

expense_date = st.sidebar.date_input(
    "Date"
)


# ------------------------------------------------------------
# EXPENSE CATEGORY
# ------------------------------------------------------------

category = st.sidebar.selectbox(
    "Category",
    [
        "Food",
        "Travel",
        "Shopping",
        "Bills",
        "Entertainment",
        "Education",
        "Healthcare",
        "Other"
    ]
)


# ------------------------------------------------------------
# EXPENSE AMOUNT
# ------------------------------------------------------------

amount = st.sidebar.number_input(
    "Amount",
    min_value=0.0,
    step=100.0
)


# ------------------------------------------------------------
# EXPENSE DESCRIPTION
# ------------------------------------------------------------

description = st.sidebar.text_input(
    "Description"
)


# ------------------------------------------------------------
# ADD EXPENSE BUTTON
# ------------------------------------------------------------

if st.sidebar.button("Add Expense"):

    # Check whether amount is greater than zero.

    if amount > 0:

        # Save the expense into the database.

        add_expense(
            supabase,
            user_id,
            str(expense_date),
            category,
            amount,
            description
        )

        # Display success message.

        st.sidebar.success(
            "Expense added successfully! ✅"
        )

        # Refresh the application.

        st.rerun()

    else:

        # Display error if amount is zero.

        st.sidebar.error(
            "Please enter an amount greater than zero."
        )


# ============================================================
# BUDGET MANAGEMENT
# ============================================================

st.sidebar.header("💰 Budget Management")


# ------------------------------------------------------------
# BUDGET CATEGORY
# ------------------------------------------------------------

budget_category = st.sidebar.selectbox(
    "Budget Category",
    [
        "Food",
        "Travel",
        "Shopping",
        "Bills",
        "Entertainment",
        "Education",
        "Healthcare",
        "Other"
    ],
    key="budget_category"
)


# ------------------------------------------------------------
# BUDGET AMOUNT
# ------------------------------------------------------------

budget_amount = st.sidebar.number_input(
    "Monthly Budget",
    min_value=0.0,
    step=100.0,
    key="budget_amount"
)


# ------------------------------------------------------------
# BUDGET MONTH
# ------------------------------------------------------------

budget_month = st.sidebar.date_input(
    "Budget Month",
    key="budget_month"
)


# Convert date into YYYY-MM format.
#
# Example:
#
# 2026-09-04
#
# becomes:
#
# 2026-09

budget_month_string = budget_month.strftime(
    "%Y-%m"
)


# ------------------------------------------------------------
# SAVE BUDGET
# ------------------------------------------------------------

if st.sidebar.button("Save Budget"):

    if budget_amount > 0:

        add_budget(
            supabase,
            user_id,
            budget_category,
            budget_amount,
            budget_month_string
        )

        st.sidebar.success(
            "Budget saved successfully! ✅"
        )

        st.rerun()

    else:

        st.sidebar.error(
            "Please enter a budget amount greater than zero."
        )


# ============================================================
# SAVINGS GOAL
# ============================================================

st.sidebar.header("🎯 Savings Goal")


# ------------------------------------------------------------
# SAVINGS TARGET
# ------------------------------------------------------------

savings_target = st.sidebar.number_input(
    "Savings Target",
    min_value=0.0,
    step=500.0,
    key="savings_target"
)


# ------------------------------------------------------------
# SAVINGS GOAL MONTH
# ------------------------------------------------------------

savings_month = st.sidebar.date_input(
    "Savings Goal Month",
    key="savings_month"
)


# Convert date to YYYY-MM.

savings_month_string = savings_month.strftime(
    "%Y-%m"
)


# ------------------------------------------------------------
# SAVE SAVINGS GOAL
# ------------------------------------------------------------

if st.sidebar.button("Save Savings Goal"):

    if savings_target > 0:

        add_savings_goal(
            supabase,
            user_id,
            savings_target,
            savings_month_string
        )

        st.sidebar.success(
            "Savings goal saved successfully! 🎯"
        )

        st.rerun()

    else:

        st.sidebar.error(
            "Please enter a savings target greater than zero."
        )


# ============================================================
# GET ALL EXPENSES
# ============================================================

data = get_expenses(supabase, user_id)

# get_expenses()
# retrieves all expense records
# from the SQLite database.


# ============================================================
# CREATE DATAFRAME
# ============================================================

df = create_dataframe(data)

# Convert database records into a Pandas DataFrame.


# ============================================================
# CREATE MONTH COLUMN
# ============================================================

if not df.empty:

    df["month"] = (
        df["date"]
        .dt.strftime("%Y-%m")
    )

# Example:
#
# 2026-09-04
#
# becomes:
#
# 2026-09


# ============================================================
# MONTH SELECTION
# ============================================================

st.subheader("📅 Select Month")


# Get all available months from:
#
# - Expenses
# - Budgets
# - Savings Goals

months = get_all_months(supabase, user_id)


# ------------------------------------------------------------
# MONTH SELECTBOX
# ------------------------------------------------------------

selected_month = st.selectbox(
    "Choose the month you want to analyze",
    months if months else ["No data"]
)


# ============================================================
# FILTER EXPENSES FOR SELECTED MONTH
# ============================================================

if (
    not df.empty
    and selected_month != "No data"
):

    monthly_df = df[
        df["month"] == selected_month
    ]

else:

    monthly_df = pd.DataFrame()


# ============================================================
# FINANCIAL OVERVIEW
# ============================================================

st.subheader("📊 Financial Overview")


# ------------------------------------------------------------
# TOTAL EXPENSES
# ------------------------------------------------------------

expense_total = total_expenses(
    monthly_df
)


# ------------------------------------------------------------
# CALCULATE SAVINGS
# ------------------------------------------------------------

remaining, savings_rate = calculate_savings(
    salary,
    expense_total
)


# ============================================================
# DISPLAY METRICS
# ============================================================

col1, col2, col3, col4 = st.columns(4)


# ------------------------------------------------------------
# SALARY
# ------------------------------------------------------------

col1.metric(
    "💰 Salary",
    f"₹{salary:,.0f}"
)


# ------------------------------------------------------------
# EXPENSES
# ------------------------------------------------------------

col2.metric(
    "💸 Expenses",
    f"₹{expense_total:,.0f}"
)


# ------------------------------------------------------------
# REMAINING MONEY
# ------------------------------------------------------------

col3.metric(
    "💵 Remaining",
    f"₹{remaining:,.0f}"
)


# ------------------------------------------------------------
# SAVINGS RATE
# ------------------------------------------------------------

col4.metric(
    "📈 Savings Rate",
    f"{savings_rate:.1f}%"
)


# ============================================================
# SPENDING ANALYSIS
# ============================================================

st.subheader("📊 Spending Analysis")


# Check whether expenses exist.

if not monthly_df.empty:

    # --------------------------------------------------------
    # CATEGORY ANALYSIS
    # --------------------------------------------------------

    category_data = category_analysis(
        monthly_df
    )


    # --------------------------------------------------------
    # CREATE TWO COLUMNS
    # --------------------------------------------------------

    col1, col2 = st.columns(2)


    # ========================================================
    # PIE CHART
    # ========================================================

    with col1:

        fig = px.pie(
            category_data,
            names="category",
            values="amount",
            title="Expense Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


    # ========================================================
    # BAR CHART
    # ========================================================

    with col2:

        fig = px.bar(
            category_data,
            x="category",
            y="amount",
            title="Category-wise Spending"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


    # ========================================================
    # HIGHEST SPENDING CATEGORY
    # ========================================================

    highest = highest_category(
        monthly_df
    )


    if highest:

        st.info(
            f"🏆 Your highest spending category "
            f"is **{highest}**."
        )


else:

    st.info(
        "No expenses recorded for this month."
    )


# ============================================================
# EXPENSE TABLE
# ============================================================

st.subheader("📋 Expense Records")


if not monthly_df.empty:

    # Create a copy so that changing the display
    # does not affect the original DataFrame.

    display_df = monthly_df.copy()


    # Format date for display.

    display_df["date"] = (
        display_df["date"]
        .dt.strftime("%Y-%m-%d")
    )


    # Display selected columns.

    st.dataframe(
        display_df[
            [
                "date",
                "category",
                "amount",
                "description"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No expense records available for this month."
    )


# ============================================================
# BUDGET OVERVIEW
# ============================================================

st.subheader("💰 Budget Overview")


# Get budgets for selected month.

if selected_month != "No data":

    budget_data = get_budgets(
        supabase,
        user_id,
        selected_month
    )

else:

    budget_data = []


# ============================================================
# CHECK WHETHER BUDGETS EXIST
# ============================================================

if budget_data:

    # --------------------------------------------------------
    # CREATE BUDGET DATAFRAME
    # --------------------------------------------------------

    budget_df = pd.DataFrame(
        budget_data,
        columns=[
            "id",
            "category",
            "budget",
            "month"
        ]
    )


    # --------------------------------------------------------
    # PERFORM BUDGET ANALYSIS
    # --------------------------------------------------------

    budget_result = budget_analysis(
        budget_df,
        monthly_df
    )


    # --------------------------------------------------------
    # DISPLAY BUDGET TABLE
    # --------------------------------------------------------

    st.dataframe(
        budget_result[
            [
                "category",
                "budget",
                "spent",
                "remaining",
                "percentage_used",
                "status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


    # ========================================================
    # BUDGET ALERTS
    # ========================================================

    for _, row in budget_result.iterrows():

        # ----------------------------------------------------
        # OVER BUDGET
        # ----------------------------------------------------

        if row["percentage_used"] >= 100:

            st.error(
                f"🔴 {row['category']} budget exceeded! "
                f"You spent ₹{row['spent']:,.0f} "
                f"against a budget of "
                f"₹{row['budget']:,.0f}."
            )


        # ----------------------------------------------------
        # NEAR BUDGET LIMIT
        # ----------------------------------------------------

        elif row["percentage_used"] >= 80:

            st.warning(
                f"🟠 {row['category']} budget is almost used. "
                f"You have ₹{row['remaining']:,.0f} remaining."
            )


else:

    st.info(
        "No budgets have been set for this month."
    )


# ============================================================
# SAVINGS GOAL OVERVIEW
# ============================================================

st.subheader("🎯 Savings Goal")


# Get savings goal for selected month.

if selected_month != "No data":

    savings_goal = get_savings_goal(
        supabase,
        user_id,
        selected_month
    )

else:

    savings_goal = None


# ============================================================
# CHECK SAVINGS GOAL
# ============================================================

if savings_goal:

    # --------------------------------------------------------
    # GET TARGET
    # --------------------------------------------------------

    goal_target = savings_goal[1]


    # --------------------------------------------------------
    # CALCULATE CURRENT SAVINGS
    # --------------------------------------------------------

    current_savings = max(
        remaining,
        0
    )

    # max() prevents negative savings
    # from being displayed as progress.


    # --------------------------------------------------------
    # CALCULATE PROGRESS
    # --------------------------------------------------------

    if goal_target > 0:

        progress = (
            current_savings /
            goal_target
        )

    else:

        progress = 0


    # --------------------------------------------------------
    # LIMIT PROGRESS TO 100%
    # --------------------------------------------------------

    progress = min(
        progress,
        1.0
    )


    # ========================================================
    # DISPLAY SAVINGS METRICS
    # ========================================================

    col1, col2, col3 = st.columns(3)


    # --------------------------------------------------------
    # SAVINGS TARGET
    # --------------------------------------------------------

    col1.metric(
        "🎯 Savings Target",
        f"₹{goal_target:,.0f}"
    )


    # --------------------------------------------------------
    # CURRENT SAVINGS
    # --------------------------------------------------------

    col2.metric(
        "💵 Current Savings",
        f"₹{current_savings:,.0f}"
    )


    # --------------------------------------------------------
    # PROGRESS
    # --------------------------------------------------------

    col3.metric(
        "📈 Progress",
        f"{progress * 100:.1f}%"
    )


    # --------------------------------------------------------
    # PROGRESS BAR
    # --------------------------------------------------------

    st.progress(
        progress
    )


    # ========================================================
    # SAVINGS GOAL MESSAGE
    # ========================================================

    if current_savings >= goal_target:

        st.success(
            "🎉 Congratulations! "
            "You have achieved your savings goal."
        )

    else:

        amount_needed = (
            goal_target -
            current_savings
        )

        st.info(
            f"💡 You need ₹{amount_needed:,.0f} "
            f"more to reach your savings goal."
        )


else:

    st.info(
        "No savings goal has been set for this month."
    )


# ============================================================
# MONTHLY SPENDING TREND
# ============================================================

st.subheader("📈 Monthly Spending Trend")


# Calculate spending for every month.

trend_data = monthly_spending_trend(
    df
)


# ============================================================
# DISPLAY TREND CHART
# ============================================================

if not trend_data.empty:

    fig = px.line(
        trend_data,
        x="month",
        y="amount",
        markers=True,
        title="Monthly Spending"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:

    st.info(
        "Not enough expense data to show a trend."
    )


# ============================================================
# SMART SPENDING RECOMMENDATIONS
# ============================================================

st.subheader(
    "🤖 Smart Spending Recommendations"
)


# ------------------------------------------------------------
# CHECK BUDGET DATA
# ------------------------------------------------------------

if budget_data:

    recommendation_budget = (
        budget_result
    )

else:

    recommendation_budget = (
        pd.DataFrame()
    )


# ------------------------------------------------------------
# GENERATE RECOMMENDATIONS
# ------------------------------------------------------------

recommendations = spending_recommendations(
    monthly_df,
    salary,
    recommendation_budget
)


# ------------------------------------------------------------
# DISPLAY RECOMMENDATIONS
# ------------------------------------------------------------

for recommendation in recommendations:

    st.info(
        recommendation
    )


# ============================================================
# FINANCIAL VALIDATION
# ============================================================

st.subheader(
    "⚠️ Financial Status"
)


# ============================================================
# EXPENSES GREATER THAN SALARY
# ============================================================

if (
    expense_total > salary
    and salary > 0
):

    st.error(
        "🚨 Your expenses are greater than "
        "your monthly salary!"
    )


# ============================================================
# LOW SAVINGS
# ============================================================

elif (
    savings_rate < 10
    and salary > 0
):

    st.warning(
        "⚠️ Your current savings rate is below 10%."
    )


# ============================================================
# GOOD SAVINGS
# ============================================================

elif (
    savings_rate >= 20
):

    st.success(
        "🎉 Excellent! You are saving "
        "20% or more of your salary."
    )


# ============================================================
# FINANCIAL SUMMARY
# ============================================================

st.subheader(
    "📌 Financial Summary"
)


# ------------------------------------------------------------
# MONTHLY SPENDING
# ------------------------------------------------------------

st.write(
    f"Your total spending for "
    f"**{selected_month}** is "
    f"**₹{expense_total:,.0f}**."
)


# ------------------------------------------------------------
# REMAINING MONEY
# ------------------------------------------------------------

st.write(
    f"Your remaining amount is "
    f"**₹{remaining:,.0f}**."
)


# ------------------------------------------------------------
# SAVINGS RATE
# ------------------------------------------------------------

st.write(
    f"Your savings rate is "
    f"**{savings_rate:.1f}%**."
)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "💰 Smart Expense Tracker | "
    "Built with Python, Streamlit, SQLite, Pandas & Plotly"
)


# ============================================================
# END OF APP.PY
# ============================================================