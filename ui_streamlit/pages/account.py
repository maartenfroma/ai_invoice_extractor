import streamlit as st  

from security.auth_service import logout
from security.password_hash import verify_password, hash_password

from db_management.account_db import AccountDB
from helper_file.auth_guard import require_login

# Get the currently logged-in account from the session state
account = require_login()

# Initialize the database connection
db = AccountDB()

# Check if the user is logged in and redirect if not
if not account:
    st.error("You are not logged in.")
    st.stop()   

st.title("👤 My Account")

col1, col2, col3 = st.columns(3)


#========================Personal Info========================

with col1:
    st.metric("Name", account.name)
    
with col2:
    st.metric("Company", account.company_name)
    
with col3:
    st.metric(
        "Current Plan",
        account.subscription_tier.title()
    )
    
st.divider()

#========================Account Info========================

with st.container(border=True): 
    
    st.subheader("Account Information")
    
    st.write(f"**Email:** {account.email}")
    
    st.write(f"**Subscription Status:** {account.subscription_status.title()}")
   
    if hasattr(account, "created_at") and account.created_at:
        
        st.write(f"**Account created on:** {account.created_at:%d-%m-%Y}")
        
st.divider()    


#========================Security========================   
with st.container(border=True):
    st.subheader("🔒 Security")
    
    current_password = st.text_input(
        "Current Password",
        type="password",
        placeholder="Enter your current password"
    )
    
    new_password = st.text_input(
        "New Password",
        type="password",
        placeholder="Enter your new password"
    )   
    
    confirm_password = st.text_input(
        "Confirm New Password",
        type="password",
        placeholder="Confirm your new password"
    )   

    if st.button(
        "Change Password",
        use_container_width=True
    ):
        if not verify_password(current_password, account.password_hash):
            
            st.error("Current password is incorrect.")
            
        elif new_password != confirm_password:
            st.error("New password and confirmation do not match.")
            
        elif len(new_password) < 8:
            st.error("New password must be at least 8 characters long.")
            
        else:
            password_hash = hash_password(new_password)
            db.update_password(account.id, password_hash)
            st.success("Password successfully changed.")
            
            

st.divider()

#========================Billing========================    

with st.container(border=True):

    st.subheader("💳 Subscription")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Current Plan",
            account.subscription_tier.title()
        )

    with col2:
        st.metric(
            "Status",
            account.subscription_status.title()
        )

    st.caption(
        "Upgrade, downgrade or compare plans from the Pricing page."
    )

    st.page_link(
        "Upgrade Plan",
        "https://invoice.fromadatasolutions.nl/Pricing"
    )
    
    st.divider()
#========================Logout========================

if st.button(
    "🚪 Logout",
    type="secondary",
    use_container_width=True
):
    logout()
    