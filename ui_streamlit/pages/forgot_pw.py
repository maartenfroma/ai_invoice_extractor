import streamlit as st

from db_management.account_db import AccountDB
from helper_file.resend import (
    send_pw_reset_email,
    is_valid_email
)
from security.auth_service import (
    create_password_reset_token
)

# Pagina voor het herstellen van het wachtwoord

# Initialiseer de databaseverbinding
db = AccountDB()

st.title("🔑 Wachtwoord herstellen")

st.info(
    "Voer uw e-mailadres in om een herstelmail te ontvangen."
)

# Vraag de gebruiker om zijn e-mailadres in te voeren
email = st.text_input(
    "E-mailadres"
)

# Verwerk het verzenden van de herstel e-mail bij het klikken op de knop
if st.button(
    "Verzend herstel e-mail",
    use_container_width=True
):
    

    try:

        # Controleer of het e-mailadres is ingevuld en geldig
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

        # Controleer of er een account bestaat met het opgegeven e-mailadres
        # Returns account object if found, otherwise None
        account = db.get_by_email(email)
        
        # Als er geen account is gevonden, geef een foutmelding
        if not account:
            st.error(
                "Geen account gevonden met dit e-mailadres."
            )
            st.stop()

        # Genereer een token voor het herstellen van het wachtwoord
        token = create_password_reset_token(
            account.id
        )

        
        
        # Maak de link voor het herstellen van het wachtwoord
        reset_link = (
                    f"https://facturen.fromadatasolutions.nl"
                    f"?reset_token={token}"
)

        # Verstuur de herstel e-mail met de gegenereerde link
        send_mail=send_pw_reset_email(
            email,
            reset_link
        )
                
        st.write(send_mail)
        
        st.success(
            "Herstelmail verzonden."
        )

    except Exception as e:

        st.error(
            f"Fout bij verzenden: {e}"
        )

    finally:
        if db:
            db.close()