import easyocr  
from PIL import Image
from custom_exceptions.image_exceptions import ImageExtractionError
from invoice_extractor.image_preprocessor import ImagePreprocessor
from helper_file.supported_languages import get_ocr_list
import logging
import numpy as np

logger = logging.getLogger(__name__)



class ImageExtractor:
    
    
    def __init__(self):
        
        # Store the file path or file object for later use  
      
        self.supported_languages = get_ocr_list()
        self.reader = easyocr.Reader(['nl', 'en'])
        
        
   # Extract text from the image and return it as a dictionary with metadata
    def extract_text_from_image(self, file)->dict:
        # Implement the logic to extract text from the image
        
        try:
            
            # Dit is om ervoor te zorgen dat het bestand vanaf het begin wordt gelezen
            file.seek(0)
            
            image=Image.open(file).convert("RGB")
            # Extract text from the image using EasyOCR 
            # For the file extensions suchs as .jpg, .png, .jpeg, etc., 
            # EasyOCR can handle them directly
            
            logger.info(f"Extracting text from image: {getattr(file, 'name', '')}")
            logger.info(f"Using supported languages: {self.supported_languages}")
            
            preprocessor = ImagePreprocessor(image)
            image_array = preprocessor.preprocess()

            result = self.reader.readtext(image_array)
            
            logger.info(f"Raw OCR result: {result}")    
            
        except Exception as e:
            
            raise ImageExtractionError(f"Error extracting text from image: {str(e)}")
            
            
        logger.info(f"Text extraction result: {result}")
        
        text = " ".join([item[1] for item in result])
        
        logger.info(f"Found text: {text}")
        
        metadata = {"source": "image",
                    "file_name": getattr(file, "name", ""),
                    "text_length": len(text)}
        
        logger.info(f"Metadata: {metadata}")    
        
        return {"text": text,
                "metadata": metadata}
        
       
     
   