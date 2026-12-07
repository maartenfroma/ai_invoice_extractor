import streamlit as st
from custom_exceptions.image_exceptions import ImageExtractionError
from custom_exceptions.pdf_exceptions import PDFExtractionError
from db_management.database_manager import DatabaseManager
from pathlib import Path
from invoice_extractor.pdf_extractor import PDFExtractor
from invoice_extractor.image_extractor import ImageExtractor
from invoice_parsers.invoice_parser import InvoiceParser
from validators.invoice_validator import InvoiceValidator
from validators.confidence_calculator import ConfidenceCalculator
from helper_file.booking_status import get_status_label
from helper_file.auth_guard import require_login

from google import genai
import os
from dotenv import load_dotenv



load_dotenv()

 # Require user to be logged in and get the account object
current_account = require_login()

# Initialize the database manager 
db_manager = DatabaseManager()

# Create the invoice table in the database if it doesn't exist yet  
db_manager.create_invoice_table()

# Initialize the GenAI client
genai_client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

st.title("Facturen laden")

st.info("Upload hier uw facturen.")

uploaded_files=st.file_uploader("Upload facturen", type=["pdf", "jpg", "png", "jpeg"], accept_multiple_files=True)

if uploaded_files:
    
    for uploaded_file in uploaded_files:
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
                
                
                st.text(invoice_data)
            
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
            
            st.write("=== DEBUG PARSED INVOICE ===")

            st.write("supplier:", parsed_invoice.supplier)
            st.write("invoice_number:", parsed_invoice.invoice_number)
            st.write("invoice_date:", parsed_invoice.invoice_date)
            st.write("total_ex_vat:", parsed_invoice.total_ex_vat)
            st.write("vat_amount:", parsed_invoice.vat_amount)
            st.write("total_inc_vat:", parsed_invoice.total_inc_vat)
            
             # Assign the current logged-in account's ID to the parsed invoice object
            parsed_invoice.account_id = current_account.id
            
            # Validate the parsed invoice data
            validator=InvoiceValidator(parsed_invoice)
            
            # Returns a tuple indicating whether the invoice is valid and any validation error messages
            is_valid, validation_error= validator.validate()
            
            st.write("Validation error:", validation_error)
            st.write("Is valid:", is_valid) 
            
            if is_valid:
                
                status="GOEDGEKEURD"
                parsed_invoice.booking_status = status
                st.success(get_status_label(status))
                
            else:
                status="AFGEKEURD"
                parsed_invoice.booking_status = status
                st.error(get_status_label(status))
            
            
            # Calculate and display the confidence score for the parsed invoice
            confidence_obj = ConfidenceCalculator(parsed_invoice, is_valid)
            confidence_score = confidence_obj.calculate_confidence()
            
            # Assign the calculated confidence score to the parsed invoice object
            parsed_invoice.confidence = confidence_score
            
            # Check if an account is logged in before proceeding with invoice processing
           
            
           
            
            try:
                db_manager.insert_invoice(parsed_invoice)
                st.write(f"factuur geladen: {uploaded_file.name}")
                            
            except Exception as e:
                st.error(f"Factuur laden mislukt: {e}")
            
            st.write(f"Confidence score: {confidence_score}")
            
            st.success("Alle facturen zijn geladen.")
          
            st.write("---")