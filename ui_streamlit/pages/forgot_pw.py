import streamlit as st

from db_management.account_db import AccountDB
from helper_file.resend import (
    send_pw_reset_email,
    is_valid_email
)
from security.auth_service import (
    create_password_reset_token
)

db = AccountDB()

st.title("🔑 Wachtwoord herstellen")

st.info(
    "Voer uw e-mailadres in om een herstelmail te ontvangen."
)

email = st.text_input(
    "E-mailadres"
)

if st.button(
    "Verzend herstel e-mail",
    use_container_width=True
):
    
    st.write("Stap1: Controleer e-mailadres")

    try:

        if not email.strip():
            st.error(
                "E-mailadres is verplicht."
            )
            st.stop()

        if not is_valid_email(email):
            st.error(
                "Ongeldig e-mailadres."
            )
            st.stop()

        account = db.get_by_email(email)
        
      
        
        if not account:
            st.error(
                "Geen account gevonden met dit e-mailadres."
            )
            st.stop()

        
    
            
        token = create_password_reset_token(
            account.id
        )

        reset_link = (
                f"https://facturen.fromadatasolutions.nl?reset_token={token}"
            )

        send_pw_reset_email(
            email,
            reset_link
        )
                
        
        st.success(
            "Herstelmail verzonden."
        )

    except Exception as e:

        st.error(
            f"Fout bij verzenden: {e}"
        )

    finally:

        db.close()