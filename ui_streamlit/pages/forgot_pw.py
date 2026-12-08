import streamlit as st

from db_management.account_db import AccountDB
from helper_file.resend import (
    send_pw_reset_email,
    is_valid_email
)
from security.auth_service import (
    create_password_reset_token
)

# Page for password recovery

# Initialize the database connection
db = AccountDB()

st.title("🔑 Password Recovery")

st.info(
    "Enter your email address to receive a password recovery email."
)

# Ask the user to enter their email address
email = st.text_input(
    "Email"
)

# Process sending the recovery email when the button is clicked
if st.button(
    "Send recovery email",
    use_container_width=True
):
    

    try:

        # Check if the email address is entered and valid
        if not email.strip():
            st.error(
                "Email address is required."
            )
            st.stop()
            
        if not is_valid_email(email):
            st.error(
                "Invalid email address."
            )
            st.stop()

        # Check if an account exists with the provided email address
        # Returns account object if found, otherwise None
        account = db.get_by_email(email)
        
        # If no account is found, display an error message
        if not account:
            st.error(
                "No account found with this email address."
            )
            st.stop()

        # Generate a token for password recovery
        token = create_password_reset_token(
            account.id
        )

        
        
        # Create the password recovery link
        reset_link = (
                    f"https://facturen.fromadatasolutions.nl"
                    f"?reset_token={token}"
)

        # Send the recovery email with the generated link
        send_mail=send_pw_reset_email(
            email,
            reset_link
        )
        
        
        st.success(
            "Recovery email sent."
        )

    except Exception as e:

                st.error(
                    f"Error sending recovery email: {e}"
                )

    finally:
        if db:
            db.close()