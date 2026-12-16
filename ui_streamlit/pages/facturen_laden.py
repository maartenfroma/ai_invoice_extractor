from psycopg import logger
import streamlit as st
from custom_exceptions.image_exceptions import ImageExtractionError
from custom_exceptions.pdf_exceptions import PDFExtractionError
from db_management.database_manager import DatabaseManager
from db_management.account_db import AccountDB
from pathlib import Path
from invoice_extractor.pdf_extractor import PDFExtractor
from invoice_extractor.image_extractor import ImageExtractor
from invoice_parsers.invoice_parser import InvoiceParser

from validators.invoice_validator import InvoiceValidator
from validators.confidence_calculator import ConfidenceCalculator
from helper_file.booking_status import get_status_label
from helper_file.booking_status import(STATUS_NEW, STATUS_VALIDATED, STATUS_REJECTED, STATUS_BOOKED, STATUS_PAID)
from helper_file.auth_guard import require_login
from helper_file.currency_converter import CurrencyConverter
from helper_file.invoice_stripe_helper import TIER_LIMITS
import time
from google import genai
import os
from dotenv import load_dotenv


load_dotenv()

 # Require user to be logged in and get the account object
account = require_login()

# Initialize the database manager 
db_manager = DatabaseManager()

# Initialize the account database handler
account_db = AccountDB()

# Initialize the currency converter
currency_converter=CurrencyConverter()

# Create the invoice table in the database if it doesn't exist yet  
db_manager.create_invoice_table()

#AANPASSEN: Gebruik tijdelijk aantal invoices in plaats van de echte tier limiet

# Get the current tier limit for the logged-in user's subscription plan

current_tier_limit = TIER_LIMITS.get(account.subscription_tier, 5)

if account.subscription_tier.lower() == "free":
    current_invoice_count = account_db.get_invoice_count_by_account(account.id)
    logger.info(f"Current invoice count for free tier: {current_invoice_count}")
else:  
    
    # Get the current number of invoices for the logged-in user's account   
    current_invoice_count = account_db.get_monthly_invoice_count_by_account(account.id)
    logger.info(f"Current invoice count for {account.subscription_tier} tier: {current_invoice_count}") 
    

# Check if the user has reached their tier limit
if current_invoice_count >= current_tier_limit:
   st.error(
                f"You have reached your {account.subscription_tier.title()} "
                f"plan limit ({current_tier_limit} invoices)."
                )

   st.link_button(
                "⬆️ Upgrade Plan",
                "https://invoice.fromadatasolutions.nl/Pricing",
                use_container_width=True
                     )

   st.stop()


# Initialize the GenAI client
genai_client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

st.title("Upload invoices")

st.info(
    f"Current plan: {account.subscription_tier.title()} | "
    f"Used: {current_invoice_count}/{current_tier_limit} invoices"
)

uploaded_files=st.file_uploader("Upload invoices", type=["pdf", "jpg", "png", "jpeg"], accept_multiple_files=True)



if uploaded_files:
    
    # Calculate the remaining number of invoices the user can upload based on their tier limit and current usage
    remaining_files = current_tier_limit - current_invoice_count
    
    if len(uploaded_files) > remaining_files:
        st.error(f"You can only upload {remaining_files} more invoices.")
        st.stop()
        
    total_files = len(uploaded_files)
    progress_bar = st.progress(0)
    status_text = st.empty()
    start_time = time.time()
    
    for idx, uploaded_file in enumerate(uploaded_files):
        with st.expander(f"Uploaded file: {uploaded_file.name}"):
            
            # Extract invoice data from the uploaded PDF file
            # Returns a dictionary containing the extracted invoice data
            
            
            #=============GET FILE EXTENSION AND CHOOSE EXTRACTOR BASED ON IT=============
            
            # Determine the file extension of the uploaded file to choose the appropriate extractor
            # str lower case
            extension=Path(uploaded_file.name).suffix.lower()
            
            try:
                
                # Choose the appropriate extractor based on the file extension
                if extension == ".pdf":
                    pdf_extractor = PDFExtractor()
                    invoice_data = pdf_extractor.extract_text_from_pdf(uploaded_file)
                
                # If the file is an image, use the image extractor  
                elif extension in [".jpg", ".png", ".jpeg"]:
                    
                    image_extractor = ImageExtractor()
                    invoice_data = image_extractor.extract_text_from_image(uploaded_file)
                    
                else:
                    st.error(f"Unsupported file type: {extension}")
                    continue
                
                
               
            
            except ImageExtractionError as e:
                st.error(f"Error extracting image: {str(e)}")
                continue
            
            except PDFExtractionError as e:
                st.error(f"Error extracting PDF: {str(e)}")
                continue
            
            except Exception as e:
                st.error(f"Unexpected error: {str(e)}")
                continue
            
                
             #===========================================================================
             
             #====================PARSE INVOICE DATA=====================================
                
            
            # Parse the extracted invoice data into a structured format
            invoice_parser = InvoiceParser(genai_client)
            parsed_invoice = invoice_parser.parse_invoice(invoice_data)
        
            

            try:
                
                rate = currency_converter.get_rate(
                    parsed_invoice.currency,
                    "EUR"
                )

                parsed_invoice.exchange_rate = rate
                
                
                # Convert the total including VAT to EUR using the exchange rate
                parsed_invoice.total_inc_vat_eur = currency_converter.convert(
                    parsed_invoice.total_inc_vat,
                    parsed_invoice.currency,
                    "EUR"
                )
                
                # Convert the VAT amount to EUR using the exchange rate
                parsed_invoice.vat_amount_eur = (
                currency_converter.convert(
                    parsed_invoice.vat_amount,
                    parsed_invoice.currency,
                    "EUR"
                )
            )

            except Exception as e:

                st.warning(
                    f"Currency conversion failed: {e}"
                )

                parsed_invoice.exchange_rate = 1.0

                parsed_invoice.total_inc_vat_eur = (
                    parsed_invoice.total_inc_vat
                )
                
                
                parsed_invoice.vat_amount_eur = (
                    parsed_invoice.vat_amount
                )
                            
            
        
            
            # Assign the current logged-in account's ID to the parsed invoice object
            parsed_invoice.account_id = account.id
            
            # Validate the parsed invoice data
            validator=InvoiceValidator(parsed_invoice, db_manager)
            
            # Returns a tuple indicating whether the invoice is valid and any validation error messages
            is_valid, validation_error= validator.validate()
            
            
            if is_valid:
                
                status=STATUS_VALIDATED
                parsed_invoice.booking_status = status
                st.success(get_status_label(status))
                
            else:
                status=STATUS_REJECTED
                parsed_invoice.booking_status = status
                st.error(get_status_label(status))
            
            
            # Calculate and display the confidence score for the parsed invoice
            confidence_obj = ConfidenceCalculator(parsed_invoice, is_valid)
            
            # Calculate the confidence score for the parsed invoice based on its validity and other factors
            confidence_score = confidence_obj.calculate_confidence()
            
            # Assign the calculated confidence score to the parsed invoice object
            parsed_invoice.confidence = confidence_score
            
            # Check if an account is logged in before proceeding with invoice processing
           
           
            try:
                db_manager.insert_invoice(parsed_invoice)
                st.write(f"invoice uploaded: {uploaded_file.name}")
                            
            except Exception as e:
                st.error(f"Invoice upload failed: {e}")
            
        
            
             # Calculate and display the remaining time for processing all files
            elapsed_time = time.time() - start_time
            avg_time = elapsed_time / (idx + 1)
            remaining_time = avg_time * (total_files - (idx + 1))
            
            if remaining_time < 60:
                eta = f"{remaining_time:.0f} sec"
            else:
                minutes = int(remaining_time // 60)
                seconds = int(remaining_time % 60)
                eta = f"{minutes} min {seconds} sec"

            status_text.text(
                f"File {idx + 1}/{total_files} "
                f"| remaining approximately {eta}"
            )
            
            st.text(f"Elapsed time: {elapsed_time:.2f} seconds")
            
            # Update the progress bar to reflect the current file being processed
            progress_bar.progress((idx + 1) / total_files)
     
    # Finalize the progress bar and status text after processing all files  
    progress_bar.progress(1.0)  
    
    # Display the final status message indicating all invoices have been processed  
    status_text.text(f"✅ {total_files} invoices processed")
    
    st.success("All invoices have been uploaded.")
          
         