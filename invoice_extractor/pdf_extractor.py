import logging

from custom_exceptions.image_exceptions import ImageExtractionError
logger = logging.getLogger(__name__)

import fitz
from PIL import Image

from custom_exceptions.pdf_exceptions import (PDFExtractionError, PDFValidationError, PDFReadError, EmptyPDFError)

from invoice_extractor.image_extractor import ImageExtractor
# PDFExtractor class for extracting text from PDF files and validating invoice data
# This class provides methods to extract text from PDF files and validate invoice data for required fields and correct totals.
# Has the following methods:
# - extract_text_from_pdf: Extracts text from the provided PDF file.
# - validate_invoice_data: Validates the invoice data for required fields and correct totals.

class PDFExtractor:
    def __init__(self):
        logger.info("Initialiseren van PDFExtractor")

    # Method to extract text from the PDF file
    # Returns a dictionary containing the extracted text 
    # and its metadata.
    
    def extract_text_from_pdf(self, file) -> dict:
        # Ensure the PDF path is provided
        
        if not file:
            raise PDFReadError("No PDF file provided for text extraction")
            
        logger.info("Starting text extraction from PDF")

    
        # Open the PDF file using fitz
        try:
            
            with fitz.open(stream=file.read(), filetype="pdf") as doc:
                
                logger.info("PDF file successfully opened with fitz")
                logger.info(f"Number of pages in PDF: {doc.page_count}")
                
                # Check if the PDF has any pages
                if doc.page_count == 0:
                    raise EmptyPDFError("The PDF file is empty")
            
                # Log that the PDF file has been successfully opened and the number of pages has been retrieved
                logger.info("PDF file opened and number of pages successfully retrieved")
            
                 # Initialize an empty string to store the extracted text
                text = ""

                # Iterate through each page in the PDF and extract text
                for page in doc:
                    # Extract text from the current page and append it to the text variable
                    text += page.get_text()
                    
                if len(text.strip()) < 200:
                    # Create metadata for the current page and the 
                    # overall PDF document
                    logger.warning(f"Very little text extracted ({len(text.strip())} chars), attempting OCR fallback")
                
                    # Initialize the image extractor for OCR fallback
                    image_extractor = ImageExtractor()

                    ocr_text = ""

                    try:
                        for page_num in range(doc.page_count):
                            
                            page = doc.load_page(page_num)
                            pix = page.get_pixmap(
                                matrix=fitz.Matrix(2, 2)
                            )

                            img = Image.frombytes(
                                "RGB",
                                [pix.width, pix.height],
                                pix.samples
                            )

                            logger.info(
                                f"Rendered page: {pix.width}x{pix.height}"
                            )

                            ocr_result = image_extractor.extract_text_from_pil_image(img)

                            ocr_text += ocr_result.get("text", "") + "\n"

                        if ocr_text.strip():
                            logger.info(f"OCR fallback succeeded, replacing text with OCR result {len(ocr_text)}")
                            text = ocr_text

                    except ImageExtractionError as e:
                        logger.error(f"OCR extraction failed: {e}")
                    
                                    
                metadata={
                    
                    "page_count": doc.page_count,
                    "text_length": len(text),
                    "source": "pdf",
                    "file_name": getattr(file, "name", "")
                }
                    
                logger.info(f"Metadata for current page: {metadata}")   

                logger.info(f"Text extraction from PDF completed {text[:100]}...")
                
                # Return the extracted text and its metadata 
                # as a dictionary
                return {"text": text, "metadata": metadata}
            
        except(EmptyPDFError, PDFReadError) as e :
           raise 
           
        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {e}")
            raise PDFExtractionError(f"Failed to extract text from PDF: {e}")
        
   
   