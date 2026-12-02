import streamlit as st
from db_management.account_db import AccountDB
from security.password_hash import hash_password
from security.auth_service import logout
from helper_file.auth_guard import require_login

st.title("⚙️ Instellingen")

# Initialize the account database connection
db = AccountDB()

# Require user to be logged in and get the account object
account = require_login()

st.subheader("Accountgegevens")

st.text_input(
    "Naam",
    value=account.name,
    disabled=True
)

st.text_input(
    "E-mailadres",
    value=account.email,
    disabled=True
)

st.text_input(
    "Bedrijfsnaam",
    value=account.company_name,
    disabled=True
)

st.subheader("Credits")

st.metric(
    "Beschikbare credits",
    account.credit_balance
)

st.subheader("Wachtwoord wijzigen")

new_password = st.text_input(
    "Nieuw wachtwoord",
    type="password"
)

confirm_password = st.text_input(
    "Bevestig wachtwoord",
    type="password"
)

if st.button("Wachtwoord opslaan"):

    if not new_password:
        st.error("Nieuw wachtwoord verplicht")

    elif new_password != confirm_password:
        st.error("Wachtwoorden komen niet overeen")

    else:
        try:
            # update_password(...)
            
            account.password_hash = hash_password(new_password)
            db.update_password(account.id, account.password_hash)
            st.session_state["account"] = account
            st.success("Wachtwoord gewijzigd")
            
        except Exception as e:
            st.error(f"Fout bij het wijzigen van wachtwoord: {e}")
    
db.close()

st.divider()

if st.button("🚪 Uitloggen"):
    logout()


