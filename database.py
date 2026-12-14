# ============================================================
# DATABASE.PY
# Smart Expense Tracker
#
# This file is responsible for communicating with
# the SQLite database.
#
# It handles:
#
# 1. Creating the database
# 2. Creating tables
# 3. Adding expenses
# 4. Getting expenses
# 5. Adding budgets
# 6. Getting budgets
# 7. Adding savings goals
# 8. Getting savings goals
# 9. Getting all available months
# ============================================================


# ============================================================
# IMPORT SQLITE3
# ============================================================

import sqlite3

# sqlite3 is Python's built-in library for SQLite databases.
#
# We DO NOT need to install sqlite3 separately.
#
# SQLite allows us to store our application data
# in a local database file.


# ============================================================
# IMPORT PATH
# ============================================================

from pathlib import Path

# Path is used to work with folders and file paths
# in a safer and easier way.


# ============================================================
# DATABASE FOLDER
# ============================================================

PROJECT_FOLDER = Path(__file__).resolve().parent
DATA_FOLDER = PROJECT_FOLDER / "data"

# Our database will be stored inside the "data" folder.
#
# Project structure:
#
# expense_traker/
# │
# ├── app.py
# ├── database.py
# ├── analysis.py
# │
# └── data/
#     └── expense_tracker.db


# ============================================================
# CREATE DATA FOLDER
# ============================================================

DATA_FOLDER.mkdir(
    exist_ok=True
)

# mkdir() creates the folder if it does not exist.
#
# exist_ok=True means:
#
# If the folder already exists,
# Python will NOT produce an error.


# ============================================================
# DATABASE FILE LOCATION
# ============================================================

DATABASE = DATA_FOLDER / "expense_tracker.db"

# This creates the complete path:
#
# data/expense_tracker.db
#
# SQLite will store our data in this file.


# ============================================================
# GET DATABASE CONNECTION
# ============================================================

def get_connection():

    # This function creates a connection
    # to our SQLite database.

    connection = sqlite3.connect(
        DATABASE
    )

    # sqlite3.connect() opens the database.
    #
    # If the database file doesn't exist,
    # SQLite automatically creates it.

    return connection


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def initialize_database():

    # This function creates all required tables.
    #
    # We call this function when the Streamlit
    # application starts.


    # --------------------------------------------------------
    # CREATE DATABASE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()

    # Cursor allows us to execute SQL commands.


    # ========================================================
    # CREATE EXPENSES TABLE
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            date TEXT NOT NULL,

            category TEXT NOT NULL,

            amount REAL NOT NULL,

            description TEXT

        )
    """)

    # Explanation:
    #
    # expenses
    #     → Name of the table.
    #
    # id
    #     → Unique number for every expense.
    #
    # PRIMARY KEY
    #     → Makes id unique.
    #
    # AUTOINCREMENT
    #     → Automatically generates the next ID.
    #
    # date
    #     → Stores the expense date.
    #
    # category
    #     → Food, Travel, Shopping, etc.
    #
    # amount
    #     → Amount spent.
    #
    # REAL
    #     → Used for decimal numbers.
    #
    # description
    #     → Optional information about the expense.
    #
    # NOT NULL
    #     → The field cannot be empty.


    # ========================================================
    # CREATE BUDGETS TABLE
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            category TEXT NOT NULL,

            amount REAL NOT NULL,

            month TEXT NOT NULL

        )
    """)

    # Example:
    #
    # id | category | amount | month
    # --------------------------------
    # 1  | Food     | 5000   | 2026-09
    # 2  | Travel   | 3000   | 2026-09
    #
    # This allows us to create
    # different budgets for different categories
    # and different months.


    # ========================================================
    # CREATE SAVINGS GOALS TABLE
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS savings_goals (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            target REAL NOT NULL,

            month TEXT NOT NULL

        )
    """)

    # Example:
    #
    # id | target | month
    # --------------------
    # 1  | 10000  | 2026-09
    #
    # This stores the amount the user wants
    # to save for a particular month.


    # ========================================================
    # SAVE DATABASE CHANGES
    # ========================================================

    connection.commit()

    # commit() permanently saves the changes
    # made to the database.


    # ========================================================
    # CLOSE DATABASE CONNECTION
    # ========================================================

    connection.close()

    # Closing the connection is important
    # because it releases database resources.


# ============================================================
# ADD EXPENSE
# ============================================================

def add_expense(
    date,
    category,
    amount,
    description
):

    # This function adds a new expense
    # into the expenses table.


    # --------------------------------------------------------
    # CREATE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()


    # --------------------------------------------------------
    # INSERT EXPENSE
    # --------------------------------------------------------

    cursor.execute(
        """
        INSERT INTO expenses
        (date, category, amount, description)
        VALUES (?, ?, ?, ?)
        """,
        (
            date,
            category,
            amount,
            description
        )
    )

    # ? placeholders are used instead of directly
    # inserting Python variables into SQL.
    #
    # This is safer and helps prevent SQL injection.


    # --------------------------------------------------------
    # SAVE CHANGES
    # --------------------------------------------------------

    connection.commit()


    # --------------------------------------------------------
    # CLOSE CONNECTION
    # --------------------------------------------------------

    connection.close()


# ============================================================
# GET EXPENSES
# ============================================================

def get_expenses():

    # This function retrieves all expenses
    # from the database.


    # --------------------------------------------------------
    # CREATE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()


    # --------------------------------------------------------
    # GET ALL EXPENSES
    # --------------------------------------------------------

    cursor.execute("""
        SELECT
            id,
            date,
            category,
            amount,
            description
        FROM expenses
        ORDER BY date DESC, id DESC
    """)


    # --------------------------------------------------------
    # FETCH RESULTS
    # --------------------------------------------------------

    data = cursor.fetchall()

    # fetchall() returns all rows
    # returned by the SQL query.


    # --------------------------------------------------------
    # CLOSE CONNECTION
    # --------------------------------------------------------

    connection.close()


    # --------------------------------------------------------
    # RETURN DATA
    # --------------------------------------------------------

    return data


# ============================================================
# ADD BUDGET
# ============================================================

def add_budget(
    category,
    amount,
    month
):

    # This function saves a monthly budget
    # for a particular category.


    # --------------------------------------------------------
    # CREATE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()


    # --------------------------------------------------------
    # CHECK WHETHER BUDGET ALREADY EXISTS
    # --------------------------------------------------------

    cursor.execute(
        """
        SELECT id
        FROM budgets
        WHERE category = ?
        AND month = ?
        """,
        (
            category,
            month
        )
    )

    existing_budget = cursor.fetchone()

    # We check whether the user already has
    # a budget for the same category and month.
    #
    # Example:
    #
    # Food + 2026-09
    #
    # If it already exists, we update it
    # instead of creating duplicate budgets.


    # ========================================================
    # UPDATE EXISTING BUDGET
    # ========================================================

    if existing_budget:

        cursor.execute(
            """
            UPDATE budgets
            SET amount = ?
            WHERE id = ?
            """,
            (
                amount,
                existing_budget[0]
            )
        )


    # ========================================================
    # CREATE NEW BUDGET
    # ========================================================

    else:

        cursor.execute(
            """
            INSERT INTO budgets
            (category, amount, month)
            VALUES (?, ?, ?)
            """,
            (
                category,
                amount,
                month
            )
        )


    # --------------------------------------------------------
    # SAVE CHANGES
    # --------------------------------------------------------

    connection.commit()


    # --------------------------------------------------------
    # CLOSE CONNECTION
    # --------------------------------------------------------

    connection.close()


# ============================================================
# GET BUDGETS
# ============================================================

def get_budgets(month):

    # This function retrieves all budgets
    # for a particular month.


    # --------------------------------------------------------
    # CREATE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()


    # --------------------------------------------------------
    # GET BUDGETS
    # --------------------------------------------------------

    cursor.execute(
        """
        SELECT
            id,
            category,
            amount,
            month
        FROM budgets
        WHERE month = ?
        ORDER BY category
        """,
        (month,)
    )


    # --------------------------------------------------------
    # FETCH RESULTS
    # --------------------------------------------------------

    data = cursor.fetchall()


    # --------------------------------------------------------
    # CLOSE CONNECTION
    # --------------------------------------------------------

    connection.close()


    # --------------------------------------------------------
    # RETURN RESULTS
    # --------------------------------------------------------

    return data


# ============================================================
# ADD SAVINGS GOAL
# ============================================================

def add_savings_goal(
    target,
    month
):

    # This function creates or updates
    # the savings goal for a month.


    # --------------------------------------------------------
    # CREATE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()


    # --------------------------------------------------------
    # CHECK EXISTING SAVINGS GOAL
    # --------------------------------------------------------

    cursor.execute(
        """
        SELECT id
        FROM savings_goals
        WHERE month = ?
        """,
        (month,)
    )

    existing_goal = cursor.fetchone()


    # ========================================================
    # UPDATE EXISTING GOAL
    # ========================================================

    if existing_goal:

        cursor.execute(
            """
            UPDATE savings_goals
            SET target = ?
            WHERE id = ?
            """,
            (
                target,
                existing_goal[0]
            )
        )


    # ========================================================
    # CREATE NEW GOAL
    # ========================================================

    else:

        cursor.execute(
            """
            INSERT INTO savings_goals
            (target, month)
            VALUES (?, ?)
            """,
            (
                target,
                month
            )
        )


    # --------------------------------------------------------
    # SAVE CHANGES
    # --------------------------------------------------------

    connection.commit()


    # --------------------------------------------------------
    # CLOSE CONNECTION
    # --------------------------------------------------------

    connection.close()


# ============================================================
# GET SAVINGS GOAL
# ============================================================

def get_savings_goal(month):

    # This function retrieves the savings goal
    # for a particular month.


    # --------------------------------------------------------
    # CREATE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()


    # --------------------------------------------------------
    # GET SAVINGS GOAL
    # --------------------------------------------------------

    cursor.execute(
        """
        SELECT
            id,
            target,
            month
        FROM savings_goals
        WHERE month = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (month,)
    )


    # --------------------------------------------------------
    # GET RESULT
    # --------------------------------------------------------

    data = cursor.fetchone()


    # --------------------------------------------------------
    # CLOSE CONNECTION
    # --------------------------------------------------------

    connection.close()


    # --------------------------------------------------------
    # RETURN RESULT
    # --------------------------------------------------------

    return data


# ============================================================
# GET ALL MONTHS
# ============================================================

def get_all_months():

    # This function collects all months
    # available in:
    #
    # 1. Expenses
    # 2. Budgets
    # 3. Savings goals
    #
    # This gives our application one common
    # month selector.


    # --------------------------------------------------------
    # CREATE CONNECTION
    # --------------------------------------------------------

    connection = get_connection()


    # --------------------------------------------------------
    # CREATE CURSOR
    # --------------------------------------------------------

    cursor = connection.cursor()


    # ========================================================
    # GET MONTHS FROM EXPENSES
    # ========================================================

    cursor.execute("""
        SELECT DISTINCT
            substr(date, 1, 7)
        FROM expenses
    """)

    expense_months = cursor.fetchall()

    # substr(date, 1, 7)
    #
    # Example:
    #
    # 2026-09-04
    #
    # becomes:
    #
    # 2026-09


    # ========================================================
    # GET MONTHS FROM BUDGETS
    # ========================================================

    cursor.execute("""
        SELECT DISTINCT
            month
        FROM budgets
    """)

    budget_months = cursor.fetchall()


    # ========================================================
    # GET MONTHS FROM SAVINGS GOALS
    # ========================================================

    cursor.execute("""
        SELECT DISTINCT
            month
        FROM savings_goals
    """)

    savings_months = cursor.fetchall()


    # --------------------------------------------------------
    # CLOSE DATABASE CONNECTION
    # --------------------------------------------------------

    connection.close()


    # ========================================================
    # CREATE SET
    # ========================================================

    months = set()

    # A set stores unique values.
    #
    # This prevents duplicate months.


    # ========================================================
    # ADD EXPENSE MONTHS
    # ========================================================

    for row in expense_months:

        months.add(row[0])


    # ========================================================
    # ADD BUDGET MONTHS
    # ========================================================

    for row in budget_months:

        months.add(row[0])


    # ========================================================
    # ADD SAVINGS MONTHS
    # ========================================================

    for row in savings_months:

        months.add(row[0])


    # ========================================================
    # RETURN SORTED MONTHS
    # ========================================================

    return sorted(
        months,
        reverse=True
    )

    # reverse=True means newest month
    # appears first.
    #
    # Example:
    #
    # 2026-09
    # 2026-08
    # 2026-07


# ============================================================
# END OF DATABASE.PY
# ============================================================