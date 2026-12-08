import streamlit as st
import pandas as pd
from db_management.database_manager import DatabaseManager

from helper_file.booking_status import get_status_label, STATUS_VALIDATED

from helper_file.auth_guard import require_login

# Initialize the database manager and require user login before accessing the page
db_manager = DatabaseManager()

# Require user login before allowing access to this page
account=require_login()
account_id = account.id

st.title("Invoice Control")

status=st.selectbox("Select invoice status", ["NEW", "VALIDATED", "REJECTED",
                                                            "BOOKED", "PAID"], format_func=get_status_label)

# Fetch and display invoices based on the selected status
if status:
    
    # Get invoices from the database based on the selected status
    invoices = db_manager.get_invoices_by_status(status, account_id)
    
    # Display the invoices in a table if any are found
    if invoices:
        
        # Convert the list of invoice dictionaries to a DataFrame for display
        df = pd.DataFrame(invoices)
        
        # Display the total number of invoices for the selected status
        st.write(f"Total invoices: {len(invoices)}" )
        
         # Apply the status label to the booking_status column for better readability
        df["booking_status"]=df["booking_status"].apply(get_status_label)
        
        # Reorder columns to show booking_status first for better visibility
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        select_invoice = st.selectbox("Select an invoice", df["invoice_number"])
        
        invoice_number=df[df["invoice_number"]==select_invoice].iloc[0]
       
        st.subheader(f"Invoice Details: {select_invoice}")
        st.write("Supplier:", invoice_number["supplier"])
        st.write("Invoice Number:", invoice_number["invoice_number"])
        st.write("Invoice Date:", invoice_number["invoice_date"])
        st.write("Amount:", invoice_number["total_inc_vat"])
        st.write("Status:", invoice_number["booking_status"])
        
        st.metric("Confidence", invoice_number["confidence"])
        
        if status == "REJECTED":
            st.write("This invoice has been rejected.")
            
            if st.button("✅ Approve Invoice"):
            
                
                db_manager.update_invoice_status(invoice_number["invoice_number"], STATUS_VALIDATED, account_id)
                st.success(f"Invoice {select_invoice} has been validated.")
            
            st.rerun()
        
        
    else:
        st.info(f"No invoices found for status {status}.") 
        
   
        
        
        
  
        
    
    
    
    
   
    
    
        
    