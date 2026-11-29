import base64
import json

import streamlit as st
from supabase import create_client

st.title("Connection check")
st.caption("Temporary page. It never shows your full key.")


def line(label, value):
    st.write(f"**{label}:** {value}")


def key_kind(k):
    if k.startswith("sb_publishable_"):
        return "publishable key (correct)"
    if k.startswith("sb_secret_"):
        return "SECRET key (wrong, do not use)"
    try:
        part = k.split(".")[1]
        part += "=" * (-len(part) % 4)
        role = json.loads(base64.urlsafe_b64decode(part)).get("role")
        if role == "anon":
            return "legacy anon key (correct)"
        return f"legacy {role} key (wrong, do not use)"
    except Exception:
        return "unknown format"


# 1. Which Secrets can Streamlit see?
try:
    names = list(st.secrets.keys())
except Exception as e:
    names = []
    st.error(f"Streamlit cannot read the Secrets ({type(e).__name__}).")

line("Secret names found", ", ".join(names) if names else "none")
has_url = "SUPABASE_URL" in names
has_key = "SUPABASE_KEY" in names
line("SUPABASE_URL found", "yes" if has_url else "NO")
line("SUPABASE_KEY found", "yes" if has_key else "NO")

if not (has_url and has_key):
    st.warning(
        "One or both names are missing or spelled differently. "
        "Fix them in this app's Secrets, tap Save, then Reboot."
    )
    st.stop()

url = str(st.secrets["SUPABASE_URL"])
key = str(st.secrets["SUPABASE_KEY"])

# 2. Do the values look right?
line("URL starts with https://", "yes" if url.strip().startswith("https://") else "NO")
line("URL ends with .supabase.co", "yes" if url.strip().endswith(".supabase.co") else "NO")
line("Extra spaces around URL or key", "YES" if (url != url.strip() or key != key.strip()) else "no")
line("Key type", key_kind(key.strip()))
line("Key length", len(key.strip()))

# 3. Can the app connect?
try:
    client = create_client(url.strip(), key.strip())
    st.success("Step 1 passed: connection object created.")
except Exception as e:
    st.error(f"Step 1 failed: {type(e).__name__}: {str(e)[:150]}")
    st.stop()

try:
    result = client.table("menu_items").select("*").limit(1).execute()
    st.success("Step 2 passed: Supabase answered.")
    visible = len(result.data or [])
    line("Rows visible without login", visible)
    if visible:
        st.warning("Data is readable without logging in, so Row Level Security may be off.")
except Exception as e:
    st.error(f"Step 2 failed: {type(e).__name__}: {str(e)[:150]}")
