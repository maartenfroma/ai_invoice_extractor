import streamlit as st

# Set up the Streamlit page configuration
st.set_page_config(
    page_title="Factuuur AI Piloot",
    page_icon="📊",
    layout="wide"
    )

# Set up the dashboard page for displaying statistics and recent invoices
dash=st.Page("pages/dashboard.py",title="Dashboard", icon="📊")

# Set up the upload page for loading invoices
upload_page = st.Page("pages/facturen_laden.py", title="Facturen laden", icon="📤") 

# Set up the invoice page for viewing invoices
invoices_page = st.Page("pages/facturen.py", title="Facturen", icon="📄")

# Set up the supplier page for managing suppliers
supplier_page = st.Page("pages/leveranciers.py", title="Leveranciers", icon="🏢")

# Set up the control page for reviewing invoices
controle_page = st.Page("pages/controle_facturen.py", title="Controle", icon="✔️") 

# Set up the export summary page for viewing export summaries
export_summary=st.Page("pages/export_summary.py", title="Export Summary", icon="📦")

# Login page for user authentication (if applicable)
login_page = st.Page("pages/login.py", title="Login", icon="🔑") 

# Register page for new user registration (if applicable)
register_page = st.Page("pages/register.py", title="Register", icon="📝") 

# Account page
account_page = st.Page("pages/account.py", title="Account", icon="👤") 

# Settings page for managing user settings (if applicable)
settings_page = st.Page("pages/settings.py", title="Settings", icon="⚙️") 



# Set up the navigation for switching between pages
pg=st.navigation([dash, upload_page, invoices_page, supplier_page, controle_page, export_summary, login_page, register_page, account_page, settings_page])

pg.run()