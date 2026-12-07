from PIL import Image
import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)


class ImagePreprocessor:

    def __init__(self, image: Image.Image):
        self.image = image

    def preprocess(self) -> np.ndarray:

        try:
            # PIL -> NumPy
            img = np.array(self.image)

            # RGB -> Grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

            # Contrast verhogen
            gray = cv2.equalizeHist(gray)

            # Licht blur om ruis te verminderen
            gray = cv2.GaussianBlur(gray, (3, 3), 0)

            # Adaptive threshold voor documenten
            binary = cv2.adaptiveThreshold(
                gray,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                31,
                10
            )

            # OCR werkt vaak beter op grotere afbeeldingen
            height, width = binary.shape

            if width < 2000:
                binary = cv2.resize(
                    binary,
                    None,
                    fx=2,
                    fy=2,
                    interpolation=cv2.INTER_CUBIC
                )

            logger.info(
                f"Preprocessing voltooid. Grootte: {binary.shape}"
            )

            return binary

        except Exception as e:
            logger.error(
                f"Fout tijdens preprocessing: {e}"
            )
            raise