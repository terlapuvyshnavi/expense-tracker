"""Supabase database layer for Smart Expense Tracker.

Every record is scoped to the authenticated Supabase user. Row Level Security
policies in supabase_setup.sql provide the actual access-control boundary.
"""

import os
import streamlit as st
from supabase import create_client


def get_supabase_client():
    """Create a Supabase client using Streamlit secrets or environment vars."""
    try:
        url = st.secrets.get("SUPABASE_URL")
        key = st.secrets.get("SUPABASE_ANON_KEY") or st.secrets.get("SUPABASE_KEY")
    except Exception:
        url = None
        key = None

    url = url or os.getenv("SUPABASE_URL")
    key = key or os.getenv("SUPABASE_ANON_KEY") or os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise RuntimeError(
            "Supabase is not configured. Add SUPABASE_URL and "
            "SUPABASE_ANON_KEY to Streamlit Secrets."
        )
    return create_client(url, key)


def initialize_database(client=None):
    """Compatibility hook; create tables by running supabase_setup.sql once."""
    return None


def _rows(response):
    return response.data or []


def add_expense(client, user_id, date, category, amount, description):
    client.table("expenses").insert({
        "user_id": user_id,
        "date": str(date),
        "category": category,
        "amount": float(amount),
        "description": description or "",
    }).execute()


def get_expenses(client, user_id):
    rows = _rows(
        client.table("expenses")
        .select("id,date,category,amount,description")
        .eq("user_id", user_id)
        .order("date", desc=True)
        .order("id", desc=True)
        .execute()
    )
    return [
        (row["id"], row["date"], row["category"], row["amount"], row.get("description", ""))
        for row in rows
    ]


def add_budget(client, user_id, category, amount, month):
    client.table("budgets").upsert(
        {
            "user_id": user_id,
            "category": category,
            "amount": float(amount),
            "month": month,
        },
        on_conflict="user_id,category,month",
    ).execute()


def get_budgets(client, user_id, month):
    rows = _rows(
        client.table("budgets")
        .select("id,category,amount,month")
        .eq("user_id", user_id)
        .eq("month", month)
        .order("category")
        .execute()
    )
    return [(r["id"], r["category"], r["amount"], r["month"]) for r in rows]


def add_savings_goal(client, user_id, target, month):
    client.table("savings_goals").upsert(
        {"user_id": user_id, "target": float(target), "month": month},
        on_conflict="user_id,month",
    ).execute()


def get_savings_goal(client, user_id, month):
    rows = _rows(
        client.table("savings_goals")
        .select("id,target,month")
        .eq("user_id", user_id)
        .eq("month", month)
        .order("id", desc=True)
        .limit(1)
        .execute()
    )
    if not rows:
        return None
    row = rows[0]
    return (row["id"], row["target"], row["month"])


def get_all_months(client, user_id):
    months = set()
    for table in ("expenses", "budgets", "savings_goals"):
        rows = _rows(
            client.table(table)
            .select("date" if table == "expenses" else "month")
            .eq("user_id", user_id)
            .execute()
        )
        for row in rows:
            value = row.get("date") if table == "expenses" else row.get("month")
            if value:
                months.add(str(value)[:7])
    return sorted(months, reverse=True)
