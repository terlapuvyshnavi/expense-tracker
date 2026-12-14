# Smart Expense Tracker

A Python + Streamlit personal finance dashboard for recording expenses, managing monthly category budgets, tracking savings goals, and viewing spending analysis.

## Features

- Add daily expenses by category
- Review monthly expense totals
- View category-wise spending charts
- Set monthly category budgets and monitor limits
- Set monthly savings goals
- View rule-based spending recommendations

## Technology

- Python
- Streamlit
- SQLite (built into Python)
- Pandas
- Plotly

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment:

**Windows**

```powershell
.venv\Scripts\activate
```

**macOS/Linux**

```bash
source .venv/bin/activate
```

Install packages and start the app:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Upload the contents of this folder to a GitHub repository.
2. Visit https://share.streamlit.io/ and sign in with GitHub.
3. Choose **Create app** and select your repository and branch.
4. Set **Main file path** to `app.py`.
5. Click **Deploy**.

## Important note about data storage

This version uses a local SQLite database stored at `data/expense_tracker.db`. The app creates this file automatically when it starts. This requires no Supabase account, API key, or external database setup.

However, Streamlit Community Cloud does not provide guaranteed persistent storage for files written to the app's local filesystem. Data entered into this hosted version may be lost when the app is restarted, redeployed, or its environment is replaced. Do not use this version as the only copy of important financial records. For reliable long-term storage, a persistent external database or a host with a persistent disk is required.

The SQLite database file is intentionally excluded from GitHub so personal financial records are not uploaded publicly.
