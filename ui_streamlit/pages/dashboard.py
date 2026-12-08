import streamlit as st
from db_management.database_manager import DatabaseManager
import plotly.express as px
import pandas as pd
from helper_file.auth_guard import require_login

# Require user to be logged in and get the account object
account = require_login()

account_id = account.id


# Initialize the database manager and set up the dashboard page
db_manager = DatabaseManager()

try:
    db_manager.create_invoice_table()
    
except Exception as e:
    st.error(f"Could not create invoice table: {e}")

# Set up the dashboard page title and layout
st.title("📊 Dashboard")

# Fetch dashboard statistics from the database
stats = db_manager.get_dashboard_stats(account_id=account_id)

# Display the dashboard statistics in columns if available
if stats:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Invoices", stats.get("invoice_count", 0))
        
    with col2:
        st.metric(
            "Total Amount",
            f"€ {stats.get('total_inc_vat', 0):,.2f}"
                .replace(",", "X")
                .replace(".", ",")
                .replace("X", ".")
        )
        
    with col3:
        st.metric("Suppliers", stats.get("supplier_count", 0))
        
    with col4:
        st.metric(
            "Total VAT",
            f"€ {stats.get('vat_total', 0):,.2f}"
                .replace(",", "X")
                .replace(".", ",")
                .replace("X", ".")
        )
        
        
    st.subheader("📄 Recent invoices")
    
    # Fetch all invoices from the database returns rows as a list of dictionaries
    rows= db_manager.get_invoices_by_account(account_id=account_id)
    df_invoices = pd.DataFrame(rows)
    
    if not df_invoices.empty:
        st.dataframe(df_invoices, use_container_width=True, hide_index=True)
    
    else:
        st.info("No recent invoices found.")
        
   
        
    