import streamlit as st
import pandas as pd
from db_management.database_manager import DatabaseManager
from models.invoice import Invoice
from helper_file.auth_guard import require_login

# Page to display suppliers and their total invoice amounts
st.title("Suppliers")

# Initialize the database manager
db_manager = DatabaseManager()  
account = require_login()
account_id = account.id

# Fetch the supplier totals from the database
supplier_rows=db_manager.get_supplier_totals(account_id)  

# Display the supplier totals and allow the user to select a supplier
if supplier_rows:
    
    # Create a DataFrame from the supplier rows for display and selection   
    supplier_df = pd.DataFrame(supplier_rows)

    supplier_df = supplier_df.rename(
        columns={
            "supplier": "Supplier",
            "total_inc_vat": "Total Amount"
        }
    )
    
    st.dataframe(supplier_df, use_container_width=True, hide_index=True)
    
    # Display the supplier details section
    st.subheader("Supplier Details")
    
    # Allow the user to select a supplier to view details for
    supplier = st.selectbox("Select a supplier", supplier_df["Supplier"])
    
    st.subheader(f"Invoices for {supplier}")
    
    
    invoice_rows=db_manager.get_invoices_by_supplier(supplier, account_id)
    
    if invoice_rows:
        
        # Fetch the invoice headers for the DataFrame columns   
        invoice_df = pd.DataFrame(invoice_rows)
        st.dataframe(invoice_df, use_container_width=True, hide_index=True)
        
    else:
        st.info("No invoices found for this supplier.")    
        
        
else:
    st.warning("No suppliers found.")
        
