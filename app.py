
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Fares Al Madeena AI Manager",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Fares Al Madeena")
st.caption("AI Business Manager | Al Jurf, Ajman, UAE")

# ---------- DATABASE CONNECTION ----------

try:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
except Exception:
    st.error("Database credentials are not configured yet.")
    st.info("Add SUPABASE_URL and SUPABASE_KEY in Streamlit App Secrets.")
    st.stop()

try:
    supabase = create_client(url, key)
except Exception as e:
    st.error("Could not initialise the database connection.")
    st.stop()

# ---------- LOGIN ----------

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if not st.session_state.access_token:
    st.subheader("Business Manager Login")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in")

    if submitted:
        try:
            result = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            st.session_state.access_token = result.session.access_token
            st.session_state.refresh_token = result.session.refresh_token
            st.rerun()
        except Exception:
            st.error("Login failed. Check your email and password.")

    st.stop()

# Restore authenticated session
try:
    supabase.auth.set_session(
        st.session_state.access_token,
        st.session_state.refresh_token
    )
    user = supabase.auth.get_user()
except Exception:
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.error("Your session expired. Please sign in again.")
    st.rerun()

# ---------- SIDEBAR ----------

st.sidebar.title("Business Departments")

department = st.sidebar.radio(
    "Choose department",
    [
        "Dashboard",
        "Digital Menu",
        "Sales",
        "Customers",
        "Delivery",
        "Marketing",
        "Business Tasks"
    ]
)

if st.sidebar.button("Log out"):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.rerun()

# ---------- DATABASE HELPERS ----------

def get_records(table):
    try:
        return (
            supabase.table(table)
            .select("*")
            .order("created_at", desc=True)
            .limit(100)
            .execute().data or []
        )
    except Exception as e:
        st.error(f"Could not load {table}. Check database permissions.")
        return []

def add_record(table, values):
    try:
        supabase.table(table).insert(values).execute()
        st.success("Saved successfully!")
        st.rerun()
    except Exception as e:
        st.error(f"Could not save the record. Check your database permissions.")

# ---------- DASHBOARD ----------
profile = {"location": "Al Jurf, Ajman, UAE", "delivery": "Yes"}
if department == "Dashboard":
    st.header("Central Business Dashboard")
    st.write("Welcome to Fares Al Madeena AI Business Manager.")

    menu = get_records("menu_items")
    sales = get_records("sales")
    customers = get_records("customers")
    deliveries = get_records("delivery_orders")
    campaigns = get_records("marketing_campaigns")
    tasks = get_records("business_tasks")

    c1, c2, c3 = st.columns(3)
    c1.metric("Menu Items", len(menu))
    c2.metric("Sales Records", len(sales))
    c3.metric("Customers", len(customers))

    c4, c5, c6 = st.columns(3)
    c4.metric("Delivery Records", len(deliveries))
    c5.metric("Campaigns", len(campaigns))
    c6.metric("Business Tasks", len(tasks))

    st.info("Enter real business records to build meaningful reports.")
    st.caption("No sales or customer figures are invented.")

# ---------- DIGITAL MENU ----------

elif department == "Digital Menu":
    st.header("Digital Menu Manager")

    with st.form("menu_form"):
        name = st.text_input("Item name")
        category = st.selectbox(
            "Category",
            [
                "Kerala Cuisine",
                "Fresh Juice",
                "Chai",
                "Kannur Snacks",
                "Mess Service",
                "Other"
            ]
        )
        price = st.number_input("Price (AED)", min_value=0.0, step=0.5)
        description = st.text_area("Description")
        available = st.checkbox("Available", value=True)

        save = st.form_submit_button("Add Menu Item")

    if save:
        if name.strip():
            add_record("menu_items", {
                "name": name.strip(),
                "category": category,
                "price": price,
                "description": description,
                "available": available
            })
        else:
            st.warning("Enter an item name.")

    st.subheader("Saved Menu")
    items = get_records("menu_items")

    if items:
        for item in items:
            with st.expander(item["name"]):
                st.write("Category:", item["category"])
                st.write("Price: AED", item["price"])
                st.write(item.get("description", ""))
                st.write(
                    "Available" if item.get("available") else "Unavailable"
                )
    else:
        st.info("Your menu is empty. Add your first item above.")

# ---------- SALES ----------

elif department == "Sales":
    st.header("Sales Department")

    with st.form("sales_form"):
        reference = st.text_input("Order reference")
        category = st.selectbox(
            "Service category",
            [
                "Kerala Cuisine",
                "Fresh Juice",
                "Chai",
                "Kannur Snacks",
                "Mess Service",
                "Delivery",
                "Other"
            ]
        )
        amount = st.number_input("Sale amount (AED)", min_value=0.0)
        save = st.form_submit_button("Record Sale")

    if save:
        if amount > 0:
            add_record("sales", {
                "order_reference": reference,
                "category": category,
                "amount": amount
            })
        else:
            st.warning("Enter an amount greater than zero.")

    st.subheader("Recent Sales")
    st.dataframe(get_records("sales"), use_container_width=True)

# ---------- CUSTOMERS ----------

elif department == "Customers":
    st.header("Customer Management")

    with st.form("customer_form"):
        label = st.text_input("Customer label or ID")
        channel = st.selectbox(
            "Contact channel",
            ["Walk-in", "Phone", "WhatsApp", "Instagram", "Other"]
        )
        feedback = st.text_area("Feedback or enquiry")
        save = st.form_submit_button("Save Customer Record")

    if save:
        if label.strip():
            add_record("customers", {
                "customer_label": label.strip(),
                "contact_channel": channel,
                "feedback": feedback
            })
        else:
            st.warning("Enter a customer label.")

    st.subheader("Customer Records")
    st.dataframe(get_records("customers"), use_container_width=True)

# ---------- DELIVERY ----------

elif department == "Delivery":
    st.header("Delivery Department")

    with st.form("delivery_form"):
        reference = st.text_input("Delivery reference")
        customer = st.text_input("Customer label")
        amount = st.number_input("Order amount (AED)", min_value=0.0)
        status = st.selectbox(
            "Delivery status",
            ["New", "Preparing", "Out for Delivery", "Delivered", "Cancelled"]
        )
        save = st.form_submit_button("Save Delivery")

    if save:
        add_record("delivery_orders", {
            "order_reference": reference,
            "customer_label": customer,
            "amount": amount,
            "status": status
        })

    st.subheader("Delivery Records")
    st.dataframe(get_records("delivery_orders"), use_container_width=True)

# ---------- MARKETING ----------

elif department == "Marketing":
    st.header("Marketing Department")

    with st.form("campaign_form"):
        name = st.text_input("Campaign name")
        category = st.selectbox(
            "Service to promote",
            [
                "Kerala Cuisine",
                "Fresh Juice",
                "Chai",
                "Kannur Snacks",
                "Mess Service",
                "Delivery",
                "All Services"
            ]
        )
        content = st.text_area("Campaign content or idea")
        save = st.form_submit_button("Save Campaign Draft")

    if save:
        if name.strip():
            add_record("marketing_campaigns", {
                "campaign_name": name.strip(),
                "service_category": category,
                "content": content,
                "status": "Draft"
            })
        else:
            st.warning("Enter a campaign name.")

    st.subheader("Campaign Records")
    st.dataframe(
        get_records("marketing_campaigns"),
        use_container_width=True
    )

    st.info(
        "AI content generation and Malayalam video production "
        "will be added in later development phases."
    )

# ---------- BUSINESS TASKS ----------

elif department == "Business Tasks":
    st.header("Business Department Tasks")

    with st.form("task_form"):
        department_name = st.selectbox(
            "Department",
            [
                "Central Manager",
                "Marketing",
                "Video Studio",
                "Menu",
                "Sales",
                "Customers",
                "Delivery",
                "Analytics"
            ]
        )
        task_name = st.text_input("Task description")
        status = st.selectbox(
            "Status",
            ["Planned", "In Progress", "Completed"]
        )
        save = st.form_submit_button("Add Task")

    if save:
        if task_name.strip():
            add_record("business_tasks", {
                "department": department_name,
                "task_name": task_name.strip(),
                "status": status
            })
        else:
            st.warning("Enter a task description.")

    st.subheader("Department Tasks")
    st.dataframe(get_records("business_tasks"), use_container_width=True)

st.divider()
st.caption("Fares Al Madeena AI Business Manager | Development Version")
