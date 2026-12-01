import streamlit as st

from security.auth_service import register_account
from custom_exceptions.account_exceptions import AccountError, AccountAlreadyExistsError


# Registration page for Factuur Piloot
st.set_page_config(
    page_title="Registreren",
    page_icon="📝"
)

# Registration page title and caption
st.title("📝 Registreren")
st.caption("Maak een nieuw account aan")

# Registration form
with st.form("register_form"):
    
    # Input fields for name, email, and password
    name = st.text_input("Naam")
    email = st.text_input("E-mailadres")
    company_name = st.text_input("Bedrijfsnaam")
    password = st.text_input("Wachtwoord", type="password")
    confirm_password = st.text_input("Bevestig wachtwoord", type="password")

    # Handle form submission and registration
    if st.form_submit_button("Registreren"):
        try:
            # Check if name, email, and password are provided
            if not name.strip():
                st.error("Naam is verplicht")
                st.stop()
                
            if not email.strip():
                st.error("E-mailadres is verplicht")
                st.stop()
                
            if not company_name.strip():
                st.error("Bedrijfsnaam is verplicht")
                st.stop()
                
            if not password:
                st.error("Wachtwoord is verplicht")
                st.stop()
                
            if not confirm_password:
                st.error("Bevestig wachtwoord is verplicht")
                st.stop()
                
            if password != confirm_password:
                st.error("Wachtwoorden komen niet overeen")
                st.stop()

        
            
            # Register the account in the database using the hashed password
            account = register_account(email=email, name=name, password=password,
                                       company_name=company_name
                                       )

    
            st.session_state.logged_in = True
            st.session_state.account = account

            # Show success message and reload the page
            st.success(f"Succesvol geregistreerd als {account.name}")
            st.rerun()

        except AccountAlreadyExistsError as e:
            st.error(f"Account bestaat al: {e}")

        except AccountError as e:
            st.error(f"Onverwachte fout: {e}")

        except Exception as e:
            st.error(f"Onbekende fout: {e}")    