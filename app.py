
import streamlit as st
import os

st.set_page_config(
    page_title="Fares Al Madeena AI Manager",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Fares Al Madeena")
st.subheader("AI Business Manager")
st.caption("Al Jurf, Ajman, UAE")

st.divider()

st.header("Business Dashboard")

st.info(
    "Welcome to your central business management system. "
    "Your departments will be connected here."
)

departments = [
    ("🧠", "Central AI Manager", "Business overview and coordination"),
    ("📢", "Marketing Department", "Social media and campaigns"),
    ("🎬", "Malayalam Video Studio", "Daily 15-second animated reels"),
    ("📋", "Digital Menu Manager", "Manage items and AED prices"),
    ("💰", "Sales Department", "Orders and sales reports"),
    ("👥", "Customer Management", "Enquiries and feedback"),
    ("🛵", "Delivery Department", "Delivery orders and tracking"),
    ("📊", "Business Intelligence", "Business analytics and reports"),
]

for icon, name, description in departments:
    with st.container(border=True):
        st.subheader(f"{icon} {name}")
        st.write(description)
        st.caption("Development phase: Planned")

st.divider()

st.header("Database Connection")

supabase_url = st.secrets.get(
    "SUPABASE_URL",
    os.getenv("SUPABASE_URL", "")
)

supabase_key = st.secrets.get(
    "SUPABASE_KEY",
    os.getenv("SUPABASE_KEY", "")
)

if supabase_url and supabase_key:
    st.success("Supabase credentials detected.")
    st.write("Database connection will be tested in the next development step.")
else:
    st.warning(
        "Database not connected yet. "
        "We will configure the free database during Phase 1."
    )

st.divider()
st.caption("Fares Al Madeena AI Business Manager | Version 1.0")
