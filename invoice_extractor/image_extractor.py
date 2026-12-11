import easyocr  
from PIL import Image
from custom_exceptions.image_exceptions import ImageExtractionError
from invoice_extractor.image_preprocessor import ImagePreprocessor
from helper_file.supported_languages import get_ocr_list
import logging
import numpy as np
from models.ocr import OCRResult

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
            
            logger.info("Starting image preprocessing")
            logger.info("Initializing image preprocessor")
            
            preprocessor = ImagePreprocessor(image)
            # Preprocess the image for receipt OCR using the enhanced method  
            # Return the preprocessed image array for OCR
          
            logger.info("Preprocessing original image")
            image_original = preprocessor.preprocess_original()
            
            logger.info("Preprocessing enhanced image")
            image_enhanced = preprocessor.preprocess_enhanced()
            
            logger.info("Preprocessing receipt image")
            image_receipt = preprocessor.preprocess_receipt()
            
            # Store the preprocessed images in a dictionary for reference 
            # This dictionary can be used for debugging or further processing if needed
            images={"original": image_original,
                    "enhanced": image_enhanced,
                    "receipt": image_receipt,}
            
            ocr_result=[]
            
            for profile_name, image_array in images.items():
                
                # Perform OCR on the current image profile using EasyOCR
                logger.info(f"Performing OCR on {profile_name} image")
                
                # Perform OCR on the current image array using EasyOCR  
                result=self.reader.readtext(image_array)
                
                # Log the extracted text and confidence for the current image profile
                logger.info(f"Extracted text from {profile_name} image: {' '.join([item[1] for item in result])}")
                logger.info(f"Confidence for {profile_name} image: {sum([item[2] for item in result]) / len(result) if result else 0}")
                
                text=" ".join([item[1] for item in result])
                
                # Confidence is calculated as the average confidence of all detected text items
                # How?
                # Each item in the result list is a tuple containing (bbox, text, confidence)
                # We extract the confidence values and calculate their average to get the overall confidence for the image
                confidence = (sum([item[2] for item in result]) / len(result) ) * 100 if result else 0
                
                logger.info(f"Confidence for {profile_name} image (percentage): {confidence}")
                
                # Append the OCR result for the current image profile to the list of results
                ocr_result.append(OCRResult(text=text, confidence=confidence, profile=profile_name))
                
            # Determine the best OCR result based on confidence so far
            best=max(ocr_result, key=lambda x: x.confidence) if ocr_result else None
            
            
            if best:
                logger.info(f"Best OCR result: {best.text} with confidence: {best.confidence} from source: {best.profile}")
            
                #return {
                return {
                    "text": best.text,
                    "metadata": {
                        "source": "image",
                        "file_name": getattr(file, "name", ""),
                        "text_length": len(best.text),
                        "ocr_profile": best.profile,
                        "ocr_confidence": round(best.confidence, 2)
                    }
                }
            
        except Exception as e:
            raise ImageExtractionError(f"Error occurred during image extraction: {e}")
            
        return {
            "text": "",
            "metadata": {
                "source": "image",
                "file_name": getattr(file, "name", ""),
                "text_length": 0,
                "ocr_profile": "",
                "ocr_confidence": 0
            }
        }
        
    def extract_text_from_pil_image(self, image) -> dict:

        try:

            image = image.convert("RGB")

            preprocessor = ImagePreprocessor(image)

            image_original = preprocessor.preprocess_original()
            image_enhanced = preprocessor.preprocess_enhanced()
            image_receipt = preprocessor.preprocess_receipt()

            images = {
                "original": image_original,
                "enhanced": image_enhanced,
                "receipt": image_receipt,
            }

            ocr_result = []

            for profile_name, image_array in images.items():

                result = self.reader.readtext(image_array)

                text = " ".join([item[1] for item in result])

                confidence = (
                    sum([item[2] for item in result]) / len(result)
                ) * 100 if result else 0

                ocr_result.append(
                    OCRResult(
                        text=text,
                        confidence=confidence,
                        profile=profile_name
                    )
                )

            best = max(
                ocr_result,
                key=lambda x: x.confidence
            ) if ocr_result else None

            if best:

                return {
                    "text": best.text,
                    "metadata": {
                        "source": "pdf_ocr",
                        "text_length": len(best.text),
                        "ocr_profile": best.profile,
                        "ocr_confidence": round(best.confidence, 2)
                    }
                }

        except Exception as e:
            raise ImageExtractionError(
                f"OCR extraction failed: {e}"
            )
        