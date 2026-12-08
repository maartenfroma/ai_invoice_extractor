import streamlit as st
from security.auth_service import login
from custom_exceptions.account_exceptions import AccountLoginError, AccountNotFoundError, AccountError

# Login page for Factuur Piloot
st.set_page_config(
    page_title="Login",
    page_icon="🔑"
)

# Login pagina titel en caption
st.title("🔑 Login")
st.caption("Welcome to AI Invoice Pilot")

# Login formulier
with st.form("login_form"):
    
    # Invoervelden voor e-mailadres en wachtwoord
    email = st.text_input("Email address")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Login")

    # Verwerk formulierinzending en authenticatie
    if submitted:
        try:
            
            # Controleer of e-mailadres en wachtwoord zijn ingevuld
            if not email.strip():
                st.error("Email address is required")
                st.stop()
                
            if not password:
                st.error("Password is required")
                st.stop()
              
            # Probeer in te loggen met de opgegeven gegevens
            account = login(email, password)
            
            # Sla de ingelogde accountgegevens op in de sessiestatus
            st.session_state.logged_in = True
            st.session_state.account = account  
            
            # Toon succesbericht en herlaad de pagina
            st.success(f"Successfully logged in as {account.name}")
            st.rerun()
            
        except (AccountLoginError, AccountNotFoundError) as e:
            st.error(str(e))
            
        except AccountError as e:
            st.error(f"Unexpected error: {e}")
            
        except Exception as e:
            st.error(f"Unknown error: {e}")
            
st.divider()

col1, col2 = st.columns(2)

with col1:
    if st.button(
        "Create an account?",
        use_container_width=True
    ):
        st.switch_page("pages/register.py")

with col2:
    if st.button(
        "Forgot password?",
        use_container_width=True
    ):
        # Navigeer naar de pagina voor het vergeten van het wachtwoord
        st.switch_page("pages/forgot_pw.py")