import cv2
import numpy as np
from PIL import Image
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# Improve OCR accuracy
def preprocess_image(img):
    img = np.array(img)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Remove noise
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    # Adaptive threshold
    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 31, 2
    )

    # Deskew (optional)
    coords = np.column_stack(np.where(thresh > 0))
    if coords.size > 0:
        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = 90 + angle
        else:
            angle = angle

        (h, w) = thresh.shape
        M = cv2.getRotationMatrix2D((w//2, h//2), angle, 1.0)
        thresh = cv2.warpAffine(thresh, M, (w, h))

    return thresh

def extract_text(image):
    processed = preprocess_image(image)
    text = pytesseract.image_to_string(processed)
    return text
