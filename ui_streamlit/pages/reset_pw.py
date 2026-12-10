import streamlit as st
from security.password_hash import hash_password
from db_management.account_db import AccountDB
from datetime import datetime   
import time

# Initialize the database connection for account management
db = AccountDB()

st.title("🔑 Reset Password")

try:


    reset_token=st.query_params.get("reset_token")
    
    if not reset_token:
        st.error("Invalid or missing reset token.")
        
        st.stop()
        
except Exception as e:
    st.error(f"Error retrieving reset token: {e}")
    st.stop()   
    
# Ask the user to enter the new password
new_password = st.text_input("New password", type="password")

# Ask the user to confirm the new password
confirm_password = st.text_input("Confirm new password", type="password")  

# Handle saving the new password when the button is clicked
try:
    if st.button("Save"):
        
        # Check if the new password is entered
        if not new_password:
            st.error("Enter a new password.")
            st.stop()
        
        # Check if the confirmation password is entered
        if not confirm_password:
            st.error("Confirm the new password.")
            st.stop()   

        # Retrieve the token data from the database
        token_data = db.get_password_reset_token(reset_token)
        
        if not token_data:
            st.error("Invalid or expired reset token.")
            st.stop()
        
        # Extract the account_id, expiration date, and usage status from the token data
        account_id = token_data["account_id"]
        expires_at = token_data["expires_at"]
        used=token_data["used"]
        
        # Check if the reset link has already been used
        if used:
            st.error("This reset link has already been used.")
            st.stop()

        # Check if the reset link has expired
        if datetime.now() > expires_at:
            st.error("This reset link has expired.")
            st.stop()

        # Check if the new passwords match
        if new_password != confirm_password:
            st.error("Passwords do not match.")
            st.stop()

        # Check if the new password meets the minimum length requirement
        if len(new_password) < 8:
            st.error(
                "Password must be at least 8 characters long."
            )
            st.stop()

        # Hash the new password before saving it
        password_hash = hash_password(new_password)

        # Update the password in the database    
        db.update_password(
            account_id,
            password_hash
        )

        # Mark the reset token as used
        db.mark_password_reset_token_as_used(reset_token)

      
        
      
        st.success(
            "Use the menu on the left to go to Login."
        )


        time.sleep(2)

        st.query_params.clear()

        st.switch_page("pages/login.py")    
            
        
        
except Exception as e:
    st.error(f"Error changing password: {e}")
        
finally:
    if db:
        db.close()

