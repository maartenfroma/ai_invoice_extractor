import streamlit as st
from security.auth_service import login
from custom_exceptions.account_exceptions import AccountLoginError, AccountNotFoundError, AccountError

# Login page for Factuur Piloot
st.set_page_config(
    page_title="Inloggen",
    page_icon="🔑"
)

# Login pagina titel en caption
st.title("🔑 Inloggen")
st.caption("Welkom bij Factuur Piloot")

# Login formulier
with st.form("login_form"):
    
    # Invoervelden voor e-mailadres en wachtwoord
    email = st.text_input("E-mailadres")
    password = st.text_input("Wachtwoord", type="password")
    submitted = st.form_submit_button("Inloggen")

    # Verwerk formulierinzending en authenticatie
    if submitted:
        try:
            
            # Controleer of e-mailadres en wachtwoord zijn ingevuld
            if not email.strip():
                st.error("E-mailadres is verplicht")
                st.stop()
                
            if not password:
                st.error("Wachtwoord is verplicht")
                st.stop()
              
            # Probeer in te loggen met de opgegeven gegevens
            account = login(email, password)
            
            # Sla de ingelogde accountgegevens op in de sessiestatus
            st.session_state.logged_in = True
            st.session_state.account = account  
            
            # Toon succesbericht en herlaad de pagina
            st.success(f"Succesvol ingelogd als {account.name}")
            st.rerun()
            
        except (AccountLoginError, AccountNotFoundError) as e:
            st.error(str(e))
            
        except AccountError as e:
            st.error(f"Onverwachte fout: {e}")
            
        except Exception as e:
            st.error(f"Onbekende fout: {e}")
            
st.divider()

col1, col2 = st.columns(2)

with col1:
    if st.button(
        "Account aanmaken?",
        use_container_width=True
    ):
        st.switch_page("pages/register.py")

with col2:
    if st.button(
        "Wachtwoord vergeten?",
        use_container_width=True
    ):
        # Navigeer naar de pagina voor het vergeten van het wachtwoord
        st.switch_page("pages/forgot_pw.py")