# Smart Expense Tracker

A Python + Streamlit personal-finance app for tracking expenses, monthly budgets, savings goals, spending patterns, charts, and recommendations.

## Stack
- Python + Streamlit
- Pandas + Plotly
- Supabase Auth + PostgreSQL (persistent cloud database)

## 1. Create the Supabase database
1. Create a project at https://supabase.com/.
2. Open **SQL Editor** in the Supabase dashboard.
3. Open `supabase_setup.sql` from this repository, copy all its SQL, paste it into SQL Editor, and click **Run**.
4. In **Project Settings → API**, copy the Project URL and the publishable/anon key. Never use the `service_role` key in this app.

## 2. Configure secrets
For local development, create `.streamlit/secrets.toml` (copy `secrets.toml.example`) and fill in:

```toml
SUPABASE_URL = "https://YOUR_PROJECT_ID.supabase.co"
SUPABASE_ANON_KEY = "YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
```

Do not commit `secrets.toml` or publish your keys. `.gitignore` excludes it.

## 3. Run locally
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Create an account in the app, confirm your email if Supabase email confirmation is enabled, then log in. Each user's expenses, budgets, and savings goals are isolated using Supabase Row Level Security.

## 4. Deploy from GitHub
1. Push the project files to a GitHub repository (repository root should contain `app.py`).
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Create an app and select your repository, `main` branch, and `app.py` as the main file.
4. Before or after the first deploy, open the app's **Settings → Secrets** and add the same two values:

```toml
SUPABASE_URL = "https://YOUR_PROJECT_ID.supabase.co"
SUPABASE_ANON_KEY = "YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
```

5. Deploy. Streamlit will provide a public `*.streamlit.app` URL. Add that URL to your GitHub repository's **About → Website** field and README.

## Data and access notes
- Expense records are stored in Supabase PostgreSQL, not the Streamlit server's local filesystem.
- Supabase Row Level Security ensures signed-in users can read and change only their own rows.
- Streamlit Community Cloud apps sleep after 12 hours without traffic; a visitor can wake the app. Sleeping does not delete database records.
- Free-tier quotas and provider terms can change. Check your Supabase and Streamlit dashboards for current limits.
- This project is a learning/demo application, not a substitute for a professionally audited financial service.
