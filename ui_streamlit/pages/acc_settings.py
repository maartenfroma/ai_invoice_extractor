import streamlit as st
from db_management.account_db import AccountDB
from security.password_hash import hash_password
from security.auth_service import logout
from helper_file.auth_guard import require_login

st.title("⚙️ Settings")

# Initialize the account database connection
db = AccountDB()

# Require user to be logged in and get the account object
account = require_login()

st.subheader("Account Information")

st.text_input(
    "Name",
    value=account.name,
    disabled=True
)

st.text_input(
    "Email",
    value=account.email,
    disabled=True
)

st.text_input(
    "Company Name",
    value=account.company_name,
    disabled=True
)

st.subheader("Credits")

st.metric(
    "Available credits",
    account.credit_balance
)

st.subheader("Change Password")

new_password = st.text_input(
    "New Password",
    type="password"
)

confirm_password = st.text_input(
    "Confirm Password",
    type="password"
)

if st.button("Save Password"):

    if not new_password:
        st.error("New password required")

    elif new_password != confirm_password:
        st.error("Passwords do not match")

    else:
        try:
            # update_password(...)
            
            account.password_hash = hash_password(new_password)
            db.update_password(account.id, account.password_hash)
            st.session_state["account"] = account
            st.success("Password changed")
            
        except Exception as e:
            st.error(f"Error changing password: {e}")
    
db.close()

st.divider()

if st.button("🚪 Logout"):
    logout()


     