# ============================================================
# ANALYSIS.PY
# Smart Expense Tracker
#
# Purpose:
# This file is responsible for:
#
# 1. Converting database data into Pandas DataFrames
# 2. Calculating total expenses
# 3. Performing category-wise analysis
# 4. Finding highest spending category
# 5. Calculating savings
# 6. Comparing budgets with actual spending
# 7. Calculating monthly spending trends
# 8. Generating smart spending recommendations
# ============================================================


# ============================================================
# IMPORT PANDAS
# ============================================================

import pandas as pd

# Pandas is a Python library used for:
#
# - Data analysis
# - Data manipulation
# - Working with tables
# - Calculations
#
# We use Pandas DataFrames to analyze
# the expense information.


# ============================================================
# CREATE DATAFRAME
# ============================================================

def create_dataframe(data):

    # This function converts database data
    # into a Pandas DataFrame.
    #
    # Example database data:
    #
    # [
    #     (1, "2026-09-04", "Food", 250, "Lunch"),
    #     (2, "2026-09-04", "Travel", 100, "Bus")
    # ]
    #
    # After conversion:
    #
    #     id        date    category  amount description
    #     1    2026-09-04    Food      250    Lunch
    #     2    2026-09-04    Travel    100    Bus


    # --------------------------------------------------------
    # COLUMN NAMES
    # --------------------------------------------------------

    columns = [
        "id",
        "date",
        "category",
        "amount",
        "description"
    ]

    # These are the column names
    # for our DataFrame.


    # --------------------------------------------------------
    # CREATE DATAFRAME
    # --------------------------------------------------------

    df = pd.DataFrame(
        data,
        columns=columns
    )

    # pd.DataFrame() converts the database records
    # into a table-like structure.


    # --------------------------------------------------------
    # CONVERT DATE
    # --------------------------------------------------------

    if not df.empty:

        df["date"] = pd.to_datetime(
            df["date"]
        )

    # pd.to_datetime() converts the date column
    # into Pandas datetime format.
    #
    # This allows us to perform operations such as:
    #
    # - Get month
    # - Get year
    # - Filter dates
    # - Sort dates


    # --------------------------------------------------------
    # RETURN DATAFRAME
    # --------------------------------------------------------

    return df


# ============================================================
# TOTAL EXPENSES
# ============================================================

def total_expenses(df):

    # This function calculates the total
    # amount spent.


    # --------------------------------------------------------
    # CHECK EMPTY DATA
    # --------------------------------------------------------

    if df.empty:

        return 0

    # If there are no expenses,
    # return zero.


    # --------------------------------------------------------
    # CALCULATE TOTAL
    # --------------------------------------------------------

    return df["amount"].sum()

    # df["amount"] selects the amount column.
    #
    # .sum() adds all the values.
    #
    # Example:
    #
    # 250 + 100 + 500 = 850


# ============================================================
# CATEGORY ANALYSIS
# ============================================================

def category_analysis(df):

    # This function calculates
    # how much money was spent
    # in each category.


    # --------------------------------------------------------
    # CHECK EMPTY DATA
    # --------------------------------------------------------

    if df.empty:

        return pd.DataFrame()

    # Return an empty DataFrame
    # if there are no expenses.


    # --------------------------------------------------------
    # GROUP BY CATEGORY
    # --------------------------------------------------------

    result = (
        df
        .groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    # groupby("category")
    #
    # groups expenses according to category.
    #
    # Example:
    #
    # Food
    # Food
    # Travel
    # Travel
    #
    # Then .sum() calculates:
    #
    # Food = total Food spending
    # Travel = total Travel spending
    #
    # sort_values(ascending=False)
    #
    # puts highest spending first.
    #
    # reset_index()
    #
    # converts the result back into
    # a normal DataFrame.


    # --------------------------------------------------------
    # RETURN RESULT
    # --------------------------------------------------------

    return result


# ============================================================
# HIGHEST SPENDING CATEGORY
# ============================================================

def highest_category(df):

    # This function finds the category
    # where the user spends the most money.


    # --------------------------------------------------------
    # PERFORM CATEGORY ANALYSIS
    # --------------------------------------------------------

    result = category_analysis(df)


    # --------------------------------------------------------
    # CHECK EMPTY RESULT
    # --------------------------------------------------------

    if result.empty:

        return None


    # --------------------------------------------------------
    # GET FIRST ROW
    # --------------------------------------------------------

    return result.iloc[0]["category"]

    # Because category_analysis()
    # sorts spending from highest to lowest,
    # the first row contains the highest-spending category.


# ============================================================
# CALCULATE SAVINGS
# ============================================================

def calculate_savings(salary, expenses):

    # This function calculates:
    #
    # 1. Remaining money
    # 2. Savings rate


    # --------------------------------------------------------
    # CALCULATE REMAINING MONEY
    # --------------------------------------------------------

    remaining = salary - expenses

    # Formula:
    #
    # Remaining = Salary - Expenses


    # --------------------------------------------------------
    # CALCULATE SAVINGS RATE
    # --------------------------------------------------------

    if salary > 0:

        savings_rate = (
            remaining / salary
        ) * 100

    else:

        savings_rate = 0

    # Formula:
    #
    # Savings Rate =
    #
    # (Remaining / Salary) × 100
    #
    # We check salary > 0
    # to prevent division by zero.


    # --------------------------------------------------------
    # RETURN RESULTS
    # --------------------------------------------------------

    return remaining, savings_rate


# ============================================================
# BUDGET ANALYSIS
# ============================================================

def budget_analysis(
    budget_df,
    expense_df
):

    # This function compares:
    #
    # Budget
    #    VS
    # Actual Spending
    #
    # It calculates:
    #
    # - Budget
    # - Spent
    # - Remaining
    # - Percentage Used
    # - Status


    # --------------------------------------------------------
    # CHECK BUDGET DATA
    # --------------------------------------------------------

    if budget_df.empty:

        return pd.DataFrame()

    # If no budgets exist,
    # return an empty DataFrame.


    # --------------------------------------------------------
    # COPY BUDGET DATA
    # --------------------------------------------------------

    result = budget_df.copy()

    # copy() creates a separate DataFrame.
    #
    # This prevents accidental changes
    # to the original budget DataFrame.


    # --------------------------------------------------------
    # CALCULATE ACTUAL SPENDING
    # --------------------------------------------------------

    if expense_df.empty:

        # If there are no expenses,
        # spending is zero.

        spending = pd.Series(
            0,
            index=result["category"]
        )

    else:

        # Group expenses by category
        # and calculate total spending.

        spending = (
            expense_df
            .groupby("category")["amount"]
            .sum()
        )


    # --------------------------------------------------------
    # MATCH SPENDING WITH BUDGET CATEGORY
    # --------------------------------------------------------

    result["spent"] = (
        result["category"]
        .map(spending)
        .fillna(0)
    )

    # map() matches the spending amount
    # with the corresponding budget category.
    #
    # fillna(0) means:
    #
    # If there is no spending,
    # use zero.


    # --------------------------------------------------------
    # CALCULATE REMAINING BUDGET
    # --------------------------------------------------------

    result["remaining"] = (
        result["budget"] - result["spent"]
    )

    # Formula:
    #
    # Remaining Budget =
    # Budget - Spent


    # --------------------------------------------------------
    # CALCULATE PERCENTAGE USED
    # --------------------------------------------------------

    result["percentage_used"] = (
        result["spent"] /
        result["budget"]
    ) * 100

    # Formula:
    #
    # Percentage Used =
    #
    # (Spent / Budget) × 100


    # --------------------------------------------------------
    # CREATE BUDGET STATUS
    # --------------------------------------------------------

    def get_status(row):

        # This function determines
        # the budget status.


        if row["percentage_used"] >= 100:

            return "🔴 Over Budget"


        elif row["percentage_used"] >= 80:

            return "🟠 Near Limit"


        else:

            return "🟢 Within Budget"


    # --------------------------------------------------------
    # APPLY STATUS FUNCTION
    # --------------------------------------------------------

    result["status"] = result.apply(
        get_status,
        axis=1
    )

    # apply() runs get_status()
    # for every row.
    #
    # axis=1 means:
    #
    # Process one row at a time.


    # --------------------------------------------------------
    # RETURN RESULT
    # --------------------------------------------------------

    return result


# ============================================================
# MONTHLY SPENDING TREND
# ============================================================

def monthly_spending_trend(df):

    # This function calculates
    # total spending for every month.
    #
    # Example:
    #
    # 2026-07 → ₹5,000
    # 2026-08 → ₹7,500
    # 2026-09 → ₹9,000


    # --------------------------------------------------------
    # CHECK EMPTY DATA
    # --------------------------------------------------------

    if df.empty:

        return pd.DataFrame()


    # --------------------------------------------------------
    # COPY DATAFRAME
    # --------------------------------------------------------

    result = df.copy()

    # Create a copy so the original DataFrame
    # isn't changed.


    # --------------------------------------------------------
    # CREATE MONTH COLUMN
    # --------------------------------------------------------

    result["month"] = (
        result["date"]
        .dt.strftime("%Y-%m")
    )

    # Example:
    #
    # 2026-09-04
    #
    # becomes:
    #
    # 2026-09


    # --------------------------------------------------------
    # GROUP BY MONTH
    # --------------------------------------------------------

    result = (
        result
        .groupby("month")["amount"]
        .sum()
        .reset_index()
    )

    # Calculate total spending
    # for every month.


    # --------------------------------------------------------
    # SORT MONTHS
    # --------------------------------------------------------

    result = result.sort_values(
        "month"
    )

    # Sort months chronologically.


    # --------------------------------------------------------
    # RETURN RESULT
    # --------------------------------------------------------

    return result


# ============================================================
# SMART SPENDING RECOMMENDATIONS
# ============================================================

def spending_recommendations(
    df,
    salary,
    budget_result
):

    # This function generates
    # simple rule-based recommendations.
    #
    # The recommendations are based on:
    #
    # 1. Total spending
    # 2. Salary
    # 3. Highest spending category
    # 4. Budget status
    # 5. Savings


    # --------------------------------------------------------
    # CREATE RECOMMENDATION LIST
    # --------------------------------------------------------

    recommendations = []


    # --------------------------------------------------------
    # CHECK EMPTY EXPENSE DATA
    # --------------------------------------------------------

    if df.empty:

        recommendations.append(
            "💡 Start recording your expenses "
            "to receive personalized recommendations."
        )

        return recommendations


    # --------------------------------------------------------
    # CALCULATE TOTAL EXPENSES
    # --------------------------------------------------------

    total = df["amount"].sum()

    # Calculate total spending.


    # --------------------------------------------------------
    # EXPENSE-TO-SALARY RATIO
    # --------------------------------------------------------

    if salary > 0:

        expense_ratio = (
            total / salary
        ) * 100

    else:

        expense_ratio = 0


    # --------------------------------------------------------
    # HIGH EXPENSE WARNING
    # --------------------------------------------------------

    if expense_ratio >= 80:

        recommendations.append(
            "⚠️ Your expenses are using more than "
            "80% of your salary. Consider reducing "
            "non-essential spending."
        )


    # --------------------------------------------------------
    # CATEGORY ANALYSIS
    # --------------------------------------------------------

    category_data = category_analysis(df)


    if not category_data.empty:

        # Get the highest spending category.

        highest = category_data.iloc[0]

        highest_category_name = (
            highest["category"]
        )

        highest_amount = (
            highest["amount"]
        )


        # ----------------------------------------------------
        # CALCULATE CATEGORY PERCENTAGE
        # ----------------------------------------------------

        category_percentage = (
            highest_amount / total
        ) * 100


        # ----------------------------------------------------
        # HIGH CATEGORY SPENDING
        # ----------------------------------------------------

        if category_percentage >= 30:

            recommendations.append(
                f"💡 {highest_category_name} is your "
                f"highest spending category, accounting "
                f"for approximately "
                f"{category_percentage:.1f}% of your expenses."
            )


    # --------------------------------------------------------
    # BUDGET RECOMMENDATIONS
    # --------------------------------------------------------

    if not budget_result.empty:

        for _, row in budget_result.iterrows():

            # ------------------------------------------------
            # OVER BUDGET
            # ------------------------------------------------

            if row["percentage_used"] >= 100:

                recommendations.append(
                    f"🔴 You exceeded your "
                    f"{row['category']} budget. "
                    f"Try reducing spending in this category."
                )


            # ------------------------------------------------
            # NEAR BUDGET LIMIT
            # ------------------------------------------------

            elif row["percentage_used"] >= 80:

                recommendations.append(
                    f"🟠 Your {row['category']} budget "
                    f"is almost exhausted."
                )


    # --------------------------------------------------------
    # SAVINGS RECOMMENDATION
    # --------------------------------------------------------

    if salary > 0:

        # Calculate remaining money.

        remaining = salary - total


        # ----------------------------------------------------
        # POSITIVE REMAINING MONEY
        # ----------------------------------------------------

        if remaining > 0:

            savings_percentage = (
                remaining / salary
            ) * 100


            # ------------------------------------------------
            # GOOD SAVINGS
            # ------------------------------------------------

            if savings_percentage >= 20:

                recommendations.append(
                    "🎉 Great job! You are saving "
                    "at least 20% of your salary."
                )


            # ------------------------------------------------
            # LOW SAVINGS
            # ------------------------------------------------

            else:

                recommendations.append(
                    "💡 Try increasing your savings "
                    "by reducing unnecessary expenses."
                )


        # ----------------------------------------------------
        # EXPENSES GREATER THAN SALARY
        # ----------------------------------------------------

        else:

            recommendations.append(
                "🚨 Your expenses are greater than "
                "your salary. Review your spending "
                "and reduce non-essential expenses."
            )


    # --------------------------------------------------------
    # RETURN RECOMMENDATIONS
    # --------------------------------------------------------

    return recommendations


# ============================================================
# END OF ANALYSIS.PY
# ============================================================