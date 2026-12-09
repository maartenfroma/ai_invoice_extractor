import streamlit as st
import pandas as pd

from db_management.database_manager import DatabaseManager
from helper_file.auth_guard import require_login

# Initialize the database manager and ensure the invoice table exists
db = DatabaseManager()

# make sure the invoice table exists before fetching invoices
db.create_invoice_table()

st.title("📋 Invoices")

# Require user to be logged in and get the account object
current_account = require_login()

# Fetch all invoices from the database returns a list of rows
# Each row contains the invoice details: ID, Factuurnummer, Datum, Bedrag, Leverancier

rows=db.get_invoices_by_account(current_account.id)
headers = list(rows[0].keys()) if rows else []

if rows:

    df = pd.DataFrame(rows, columns=headers)

    select_all = st.checkbox("✅ Selecteer alle facturen")

    df.insert(0, "select", False)

    if select_all:
        df["select"] = True

    edited_df = st.data_editor(
        df,
        use_container_width=True,
        hide_index=True
    )

    selected_ids = edited_df.loc[
        edited_df["select"] == True,
        "id"
    ].to_list()
    
    if selected_ids:

        st.warning(
            f"{len(selected_ids)} facturen geselecteerd"
        )

        if st.button(
            "🗑 Verwijder geselecteerde facturen",
            type="primary"
        ):

            db.delete_invoices(selected_ids)

            st.success(
                f"{len(selected_ids)} facturen verwijderd"
            )

            st.rerun()


# Search for invoices based on supplier or invoice number
search_term = st.selectbox(
    "Search invoices by supplier or invoice number",
    options=[""] + [str(row["invoice_number"]) for row in rows] + 
    [str(row["supplier"]) for row in rows]
)

# Filter and display invoices based on the selected search term
if search_term:
    filtered_rows = [row for row in rows if search_term.lower() in str(row).lower()]
    if filtered_rows:
        df = pd.DataFrame(filtered_rows, columns=headers)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.write("No invoices found for the search term.")
    

