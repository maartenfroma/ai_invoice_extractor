import logging
import os

logger = logging.getLogger(__name__)

from dotenv import load_dotenv


from google import genai
import json
from models.invoice import Invoice

from custom_exceptions.parser_exceptions import InvalidJSONResponseException, InvoiceParsingException

load_dotenv()

class InvoiceParser:
    
    MODELS_PREFERRED = ["models/gemini-3.5-flash-lite"]
                            
                                    
                        
    def __init__(self, genai_client:genai.Client):
        
        GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
        if not GOOGLE_API_KEY:
            raise ValueError("Missing GOOGLE_API_KEY environment variable")
        
        genai_client = genai.Client(api_key=GOOGLE_API_KEY)
        
        # Initialize the invoice parser
        self.genai_client = genai_client    
        logger.info("Initializing InvoiceParser")
        
    # Parse the given invoice text using the GenAI 
    # client and return the parsed data as a dictionary
    
    def parse_invoice(self, invoice_text: str) -> Invoice:
        
        prompt=f"""
        Extract the invoice information and return ONLY valid JSON.

        Required fields:

        - supplier
        - invoice_number
        - invoice_date
        - total_ex_vat
        - vat_amount
        - total_inc_vat
        - currency
        - due_date
        - supplier_vat_number
        - supplier_chamber_of_commerce
        - category
        
        FINANCIAL VALIDATION RULES

        - Never use invoice numbers as monetary amounts.
        - Never use postal codes as monetary amounts.
        - Never use account numbers as monetary amounts.
        - Never use phone numbers as monetary amounts.
        - Never use tax numbers as monetary amounts.

        - Prefer amounts located near:
        Subtotal
        VAT
        Tax
        Sales Tax
        GST
        HST
        PST
        QST
        Total
        Grand Total
        Total Due
        Amount Due
        Invoice Total

        - If multiple totals are found:
        choose the final payable total.

        - If subtotal, tax and shipping are present:
        total_inc_vat = subtotal + tax + shipping

        - If calculated total differs from extracted total:
        prefer the amount shown as:
            Total Due
            Grand Total
            Amount Due       
            
            
        CURRENCY RULES

        - Return currency as ISO code only.

        Examples:
        EUR
        USD
        CAD
        GBP
        CHF
        AUD
        NZD
        JPY

        - Determine currency from both currency symbol and supplier location.

        Examples:
        $ + Canada = CAD
        $ + United States = USD
        € = EUR
        £ = GBP
        CHF = CHF

        - Do not assume every "$" amount is USD.   
        
        
        TAX RULES

        Tax may appear under names such as:

        - VAT
        - BTW
        - Tax
        - Sales Tax
        - GST
        - HST
        - PST
        - QST
        - IVA
        - TVA
        - MwSt

        Map all tax-related values to vat_amount.  
        
        AMOUNT VALIDATION RULES

        - Never use invoice numbers as amounts.
        - Never use postal codes as amounts.
        - Never use phone numbers as amounts.
        - Never use account numbers as amounts.

        - Use the final payable amount as total_inc_vat.

        - Prefer:
        
        Total Due
        Amount Due
        Grand Total
        Invoice Total

        over all other totals.          
                                
        Invoice JSON example:

        {{
            "supplier": "Example BV",
            "invoice_number": "INV-123",
            "invoice_date": "2026-11-03",
            "total_ex_vat": 100.00,
            "vat_amount": 21.00,
            "total_inc_vat": 121.00,
            "currency": "EUR",
            "due_date": "2026-11-10",
            "supplier_vat_number": "NL123456789B01",
            "supplier_chamber_of_commerce": "12345678",
            "category": "Office Supplies"
        }}

        Invoice Text:

        {invoice_text}
        """
                
        
        
            
        model = self._select_model()
        
        # Use the GenAI client to parse the invoice text
        response = self.genai_client.models.generate_content(
            model=model,    
            contents=prompt
        )
        
        response=response.text.strip()
        response = response.replace("```json", "")
        response = response.replace("```", "")
        
        
        # Attempt to parse the response as JSON
        try:
            
            print("\nAntwoord:")
            print(response)
            print()
            
            response = response.strip()

            start = response.find("{")
            end = response.rfind("}")

            if start == -1 or end == -1:
                raise InvalidJSONResponseException(
                    "No valid JSON object found"
                )

            response = response[start:end + 1]

            parsed_data = json.loads(response)
            
            print("RAW JSON:", parsed_data)
        
        # If JSON parsing fails, an exception will be raised and handled above
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            raise InvalidJSONResponseException(f"Invalid JSON response: {e}") from e

        # Log the parsed data for debugging purposes
        logger.info(f"Parsed invoice data: {parsed_data}")
        
        # Return the invoice object created from the parsed data
        return Invoice.from_dict(parsed_data)
    
        
    # Select the appropriate model for parsing invoices based on availability and preference
    # Returns a string representing the selected model
    
    def _select_model(self) -> str:
        
        # Select the preferred model from the list
        available_models=list(self.genai_client.models.list())
        
        for model in available_models:
            print(f"Found model: {model.name}")
        
        # Extract the model names from the available models
        list_models=[model.name for model in available_models]
        
        # Log the available models for debugging purposes
        logger.info(f"Available models: {list_models}") 
        for model in self.MODELS_PREFERRED:
            
            print("Preferred:", self.MODELS_PREFERRED)
            print("Available:", list_models)
            
            if model in list_models:
                
                # Log the selected model for debugging purposes
                logger.info(f"Selected model: {model}")
                return model
            
        # Return the first available model from the list
        selected_model = list_models[0] if list_models else "models/gemini-3.8-flash"
        logger.info(f"Selected model: {selected_model}")
        
        # Log the final selected model for debugging purposes
        logger.info(f"Final selected model: {selected_model}")
        
        # Return the final selected model
        return selected_model