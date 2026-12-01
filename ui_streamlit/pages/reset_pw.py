import streamlit as st
from security.password_hash import hash_password
from db_management.account_db import AccountDB
from datetime import datetime   

# Initialize the database connection for account management
db = AccountDB()

st.title("🔑 Nieuw wachtwoord instellen")

token = st.session_state.get("reset_token") 
if not token:
    st.error("Ongeldige of ontbrekende reset token.")
    st.stop()   
    
new_password = st.text_input("Nieuw wachtwoord", type="password")

confirm_password = st.text_input("Bevestig nieuw wachtwoord", type="password")  

try:
    if st.button("Opslaan"):
        
        if not new_password:
            st.error("Vul een nieuw wachtwoord in.")
            st.stop()
        
        if not confirm_password:
            st.error("Bevestig het nieuwe wachtwoord.")
            st.stop()   

        
        token_data = db.get_password_reset_token(token)
        
        if not token_data:
            st.error("Ongeldige of verlopen reset token.")
            st.stop()
            
        account_id = token_data["account_id"]
        expires_at = token_data["expires_at"]
        used=token_data["used"]
        
        if used:
            st.error("Deze resetlink is al gebruikt.")
            st.stop()

        if datetime.now() > expires_at:
            st.error("Deze resetlink is verlopen.")
            st.stop()

        if new_password != confirm_password:
            st.error("Wachtwoorden komen niet overeen.")
            st.stop()

        if len(new_password) < 8:
            st.error(
                "Wachtwoord moet minimaal 8 tekens bevatten."
            )
            st.stop()

        password_hash = hash_password(new_password)

        db.update_password(
            account_id,
            password_hash
        )

        db.mark_password_reset_token_as_used(token)

        st.success(
            "Wachtwoord succesvol gewijzigd.")
        
        st.info("Je kunt nu inloggen met je nieuwe wachtwoord.")
            
        
        
except Exception as e:
    st.error(f"Fout bij wijzigen wachtwoord: {e}")
        
finally:
    if db:
        db.close()

