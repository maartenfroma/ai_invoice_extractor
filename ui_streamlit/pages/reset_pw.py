import streamlit as st
from security.password_hash import hash_password
from db_management.account_db import AccountDB
from datetime import datetime   
import time

# Initialize the database connection for account management
db = AccountDB()

st.title("🔑 Nieuw wachtwoord instellen")

try:


    reset_token=st.query_params.get("reset_token")
    
    if not reset_token:
        st.error("Ongeldige of ontbrekende reset token.")
        
        st.stop()
        
except Exception as e:
    st.error(f"Fout bij ophalen reset token: {e}")
    st.stop()   
    
# Vraag de gebruiker om het nieuwe wachtwoord in te voeren
new_password = st.text_input("Nieuw wachtwoord", type="password")

# Vraag de gebruiker om het nieuwe wachtwoord te bevestigen
confirm_password = st.text_input("Bevestig nieuw wachtwoord", type="password")  

# Verwerk het opslaan van het nieuwe wachtwoord bij het klikken op de knop
try:
    if st.button("Opslaan"):
        
        # Controleer of het nieuwe wachtwoord is ingevuld
        if not new_password:
            st.error("Vul een nieuw wachtwoord in.")
            st.stop()
        
        # Controleer of het bevestigingswachtwoord is ingevuld
        if not confirm_password:
            st.error("Bevestig het nieuwe wachtwoord.")
            st.stop()   

        # Haal de tokengegevens op uit de database
        token_data = db.get_password_reset_token(reset_token)
        
        if not token_data:
            st.error("Ongeldige of verlopen reset token.")
            st.stop()
        
        # Haal de account_id, vervaldatum en gebruiksstatus uit de tokengegevens
        account_id = token_data["account_id"]
        expires_at = token_data["expires_at"]
        used=token_data["used"]
        
        # Controleer of de resetlink al is gebruikt
        if used:
            st.error("Deze resetlink is al gebruikt.")
            st.stop()

        # Controleer of de resetlink is verlopen
        if datetime.now() > expires_at:
            st.error("Deze resetlink is verlopen.")
            st.stop()

        # Controleer of de nieuwe wachtwoorden overeenkomen
        if new_password != confirm_password:
            st.error("Wachtwoorden komen niet overeen.")
            st.stop()

        # Controleer of het nieuwe wachtwoord voldoet aan de minimale lengte-eis
        if len(new_password) < 8:
            st.error(
                "Wachtwoord moet minimaal 8 tekens bevatten."
            )
            st.stop()

        # Hash het nieuwe wachtwoord voordat het wordt opgeslagen
        password_hash = hash_password(new_password)

        # Werk het wachtwoord bij in de database    
        db.update_password(
            account_id,
            password_hash
        )

        # Markeer de reset token als gebruikt
        db.mark_password_reset_token_as_used(reset_token)

      
        
        st.success(
            "✅ Wachtwoord succesvol gewijzigd. "
                  "Ga naar de loginpagina om in te loggen.")
        
        st.session_state["password_reset_success"] = True
        
        time.sleep(2)
        
        st.query_params.clear()
        
        
        st.rerun()
            
        
        
except Exception as e:
    st.error(f"Fout bij wijzigen wachtwoord: {e}")
        
finally:
    if db:
        db.close()

