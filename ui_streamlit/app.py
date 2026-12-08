import streamlit as st
from db_management.account_db import AccountDB

import logging

# Set up logging
logging.basicConfig(level=logging.INFO, force=True)

# Initialize the database connection for account management
db = AccountDB()

# Create necessary tables in the database if they do not exist
db.create_table_account()
db.create_table_pw_reset()

# Set up the Streamlit page configuration
st.set_page_config(
    page_title="Factuuur AI Piloot",
    page_icon="📊",
    layout="wide"
    )





# Check if the user has a reset token in the query parameters and redirect to the reset password page if present
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if "account" not in st.session_state:
    st.session_state["account"] = None
    
# Set up the dashboard page for displaying statistics and recent invoices
dash=st.Page("pages/dashboard.py",title="Dashboard", icon="📊")

# Set up the upload page for loading invoices
upload_page = st.Page("pages/facturen_laden.py", title="Facturen laden", icon="📤") 

# Set up the invoice page for viewing invoices
invoices_page = st.Page("pages/facturen.py", title="Facturen", icon="📄")

# Set up the supplier page for managing suppliers
supplier_page = st.Page("pages/leveranciers.py", title="Leveranciers", icon="🏢")

# Set up the control page for reviewing invoices
controle_page = st.Page("pages/controle_facturen.py", title="Controle", icon="✔️") 

# Set up the export summary page for viewing export summaries
export_summary=st.Page("pages/export_summary.py", title="Export Summary", icon="📦")

# Login page for user authentication (if applicable)
login_page = st.Page("pages/login.py", title="Login", icon="🔑") 

# Register page for new user registration (if applicable)
register_page = st.Page("pages/register.py", title="Register", icon="📝") 

# Account page
account_page = st.Page("pages/account.py", title="Account", icon="👤") 

# Settings page for managing user settings (if applicable)
settings_page = st.Page("pages/acc_settings.py", title="Settings", icon="⚙️") 

# Forgot password page for users who need to reset their password
forgot_pw_page = st.Page("pages/forgot_pw.py", title="Forgot Password", icon="🔒") 

# Reset password page for users who have received a password reset link
reset_pw_page = st.Page("pages/reset_pw.py", title="Reset Password", icon="🔑") 

# Get the reset token from the query parameters if available
reset_token = st.query_params.get("reset_token")

password_reset_success = st.session_state.pop(
    "password_reset_success",
    False
)

# Check the user's login status and determine which page to display
logged_in=st.session_state.get("logged_in", False)

# Determine which page to display based on the reset token and login status
if reset_token and not password_reset_success:
    
    st.session_state["reset_token"] = reset_token   
    page=st.navigation([reset_pw_page])

# If the user is logged in, show the main navigation pages
elif logged_in:
    page=st.navigation([dash, upload_page, invoices_page, supplier_page, account_page, controle_page, export_summary, settings_page])

# If the user is not logged in, show the authentication pages
else:
    page=st.navigation([login_page, register_page, forgot_pw_page, reset_pw_page])
    
# Run the selected page
page.run()