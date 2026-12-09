from PIL import Image
import cv2
import numpy as np
import logging
from custom_exceptions.image_exceptions import ImagePreprocessingError

logger = logging.getLogger(__name__)


class ImagePreprocessor:

    def __init__(self, image: Image.Image):
        
        
        self.image = image
        self.gray = cv2.cvtColor(
            np.array(self.image),
            cv2.COLOR_RGB2GRAY)
        
        
    def preprocess_original(self) -> np.ndarray:
        try:
            
            logger.info(
                f"Original preprocessing completed. Size: {self.gray.shape}"
            )
            # Return a copy of the grayscale image for reference
            return self.gray.copy()
        
        except Exception as e:
            logger.error(
                f"Error during original preprocessing: {e}"
            )
            raise ImagePreprocessingError(
                f"Error during original preprocessing: {e}"
            )
    # Preprocess the image using the enhanced method (adaptive thresholding)
    # Returns the preprocessed image as a NumPy array in binary format
    # Used for OCR on images with varied lighting conditions    
    def preprocess_enhanced(self) -> np.ndarray:
        
        try:
            
            # Enhance the contrast of the grayscale image before adaptive thresholding
            # Increase the contrast and brightness of the grayscale image
            # Return the enhanced grayscale image for further processing
            contrast=cv2.convertScaleAbs(self.gray, alpha=1.5, beta=20)


            # Apply adaptive thresholding for better OCR results on varied lighting
            # Convert the grayscale image to a binary image using adaptive thresholding
            # Returns the binary image suitable for OCR
            enhanced = cv2.adaptiveThreshold(
                contrast,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                11,
                2
            )

            logger.info(
                f"Enhanced preprocessing completed. Size: {enhanced.shape}"
            )

            # Return the preprocessed binary image for OCR  
            return enhanced

        except Exception as e:
            logger.error(
                f"Error during enhanced preprocessing: {e}"
            )
            raise ImagePreprocessingError(
                f"Error during enhanced preprocessing: {e}"
            )   

    
    def preprocess_receipt(self) -> np.ndarray:
        try:
           
           
           # Enhance the contrast of the grayscale image for better OCR results
           # Return the enhanced grayscale image for further processing
           contrast=cv2.convertScaleAbs(self.gray, alpha=1.5, beta=20)
           
           
           # Apply Gaussian blur to reduce noise before adaptive thresholding
           # Return the blurred image for further processing
           blur=cv2.GaussianBlur(contrast, (3, 3), 0)
           
           
           # Apply adaptive thresholding to convert the image to binary for OCR
           # Return the binary image suitable for OCR
           binary = cv2.adaptiveThreshold(
               blur,
               255,
               cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
               cv2.THRESH_BINARY,
               31,
               11
           )
           
           # Check the width of the binary image and resize if it's smaller than the desired threshold for better OCR accuracy
           # Get the dimensions of the binary image
           height, width = binary.shape
           
           logger.info(
               f"Receipt image dimensions before resizing: ({width}, {height})"
           )
           
           # If the width is smaller than the threshold, resize the image to improve OCR accuracy
           if width < 2000:
               logger.info(
                   f"Resizing receipt image from ({width}, {height}) to ({width*2}, {height*2})"
               )
               
               # Resize the binary image using cubic interpolation to maintain quality  
               binary = cv2.resize(binary, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
           
           

           logger.info(
               f"Receipt preprocessing completed. Size: {binary.shape}"
           )

           # Return the final preprocessed binary image for OCR
           return binary

        except Exception as e:
            logger.error(
                f"Error during receipt preprocessing: {e}"
            )
            raise ImagePreprocessingError(
                f"Error during receipt preprocessing: {e}"
            )