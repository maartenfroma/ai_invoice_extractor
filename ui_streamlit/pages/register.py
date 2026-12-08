import streamlit as st

from security.auth_service import register_account
from custom_exceptions.account_exceptions import AccountError, AccountAlreadyExistsError


# Registration page for Factuur Piloot
st.set_page_config(
    page_title="Register",
    page_icon="📝"
)

# Registration page title and caption
st.title("📝 Register")
st.caption("Create a new account")

# Registration form
with st.form("register_form"):
    
    # Input fields for name, email, and password
    name = st.text_input("Name")
    email = st.text_input("Email address")
    company_name = st.text_input("Company name")
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm password", type="password")

    # Handle form submission and registration
    if st.form_submit_button("Register"):
        try:
            # Check if name, email, and password are provided
            if not name.strip():
                st.error("Name is required")
                st.stop()
                
            if not email.strip():
                st.error("Email address is required")
                st.stop()
                
            if not company_name.strip():
                st.error("Company name is required")
                st.stop()
                
            if not password:
                st.error("Password is required")
                st.stop()
                
            if not confirm_password:
                st.error("Confirm password is required")
                st.stop()
                
            if password != confirm_password:
                st.error("Passwords do not match")
                st.stop()

        
            
            # Register the account in the database using the hashed password
            account = register_account(email=email, name=name, password=password,
                                       company_name=company_name
                                       )

    
            st.session_state.logged_in = True
            st.session_state.account = account

            # Show success message and reload the page
            st.success(f"Successfully registered as {account.name}")
            st.rerun()

        except AccountAlreadyExistsError as e:
            st.error(f"Account already exists: {e}")

        except AccountError as e:
            st.error(f"Unexpected error: {e}")

        except Exception as e:
            st.error(f"Unknown error: {e}")    