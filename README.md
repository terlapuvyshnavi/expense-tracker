# Smart Expense Tracker

A Python + Streamlit personal finance dashboard for tracking expenses, monthly budgets, savings goals, spending patterns, charts, and rule-based recommendations.

## Technology

- Python
- Streamlit
- SQLite
- Pandas
- Plotly

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\\Scripts\\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:

   ```bash
   streamlit run app.py
   ```

## Deploy from GitHub with Streamlit Community Cloud

**Important:** This is a Python/Streamlit application. GitHub Pages only hosts static files (such as HTML, CSS and JavaScript), so GitHub Pages cannot run this app. Keep the source code in GitHub and use Streamlit Community Cloud to run it and provide a public URL.

1. Push this project folder's contents to a GitHub repository.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Choose **Create app** / **Deploy an app**.
4. Select your repository, branch (`main`), and main file path (`app.py`).
5. Select **Deploy** and wait for the build to finish.
6. Streamlit Community Cloud will provide a public `*.streamlit.app` URL.

## Data storage note

The app uses a local SQLite database. On hosted environments, local files may not be durable across restarts, rebuilds, or app replacement. This starter deployment does not configure a persistent cloud database. For reliable long-term user data, connect a managed database before treating the hosted app as a production finance service.

## Project structure

```text
Smart-Expense-Tracker/
├── app.py
├── analysis.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── config.toml
```
