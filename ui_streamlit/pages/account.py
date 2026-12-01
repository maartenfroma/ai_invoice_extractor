import streamlit as st  

from security.auth_service import logout
from security.password_hash import verify_password, hash_password

from db_management.account_db import AccountDB

# Get the currently logged-in account from the session state
account=st.session_state.get("account")

# Initialize the database connection
db = AccountDB()

# Check if the user is logged in and redirect if not
if not account:
    st.error("U bent niet ingelogd.")
    st.stop()   

st.title("👤 Mijn Account")

col1, col2, col3 = st.columns(3)


#========================Personal Info========================

with col1:
    st.metric("Naam", account.name)
    
with col2:
    st.metric("Bedrijf", account.company_name)
    
with col3:
    st.metric("Beschikbare tegoed", account.credit_balance)   
    
st.divider()

#========================Account Info========================

with st.container(border=True): 
    
    st.subheader("Accountgegevens")
    
    st.write(f"**E-mail:** {account.email}")
   
    if hasattr(account, "created_at") and account.created_at:
        
        st.write(f"**Account aangemaakt op:** {account.created_at:%d-%m-%Y}")
        
st.divider()    


#========================Security========================   
with st.container(border=True):
    st.subheader("🔒 Beveiliging")
    
    current_password = st.text_input(
        "Huidig wachtwoord",
        type="password",
        placeholder="Voer uw huidige wachtwoord in"
    )
    
    new_password = st.text_input(
        "Nieuw wachtwoord",
        type="password",
        placeholder="Voer uw nieuwe wachtwoord in"
    )   
    
    confirm_password = st.text_input(
        "Bevestig nieuw wachtwoord",
        type="password",
        placeholder="Bevestig uw nieuwe wachtwoord"
    )   

    if st.button(
        "Wachtwoord wijzigen",
        use_container_width=True
    ):
        if not verify_password(current_password, account.password_hash):
            
            st.error("Huidig wachtwoord is onjuist.")
            
        elif new_password != confirm_password:
            st.error("Nieuw wachtwoord en bevestiging komen niet overeen.")
            
        elif len(new_password) < 8:
            st.error("Nieuw wachtwoord moet minimaal 8 tekens bevatten.")
            
        else:
            password_hash = hash_password(new_password)
            db.update_password(account.id, password_hash)
            st.success("Wachtwoord succesvol gewijzigd.")
            
            

st.divider()

#========================Billing========================    

with st.container(border=True):
    st.subheader("💳 Facturatie")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Credits kopen",
            use_container_width=True
        ):
            st.info("Betaalpagina volgt.")

    with col2:
        if st.button(
            "Aankoopgeschiedenis",
            use_container_width=True
        ):
            st.info("Overzicht volgt.")

st.divider()

#========================Logout========================

if st.button(
    "🚪 Uitloggen",
    type="secondary",
    use_container_width=True
):
    logout()
    st.success("U bent succesvol uitgelogd.")