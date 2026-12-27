from PIL import Image
import pytesseract

from typing import BinaryIO



def extract_text_from_image(image_file: BinaryIO) -> str:

   
    image=Image.open(image_file)

   
    image=image.convert("L")

    image_text=pytesseract.image_to_string(image)

   
    image_text=image_text.strip()

   
    if not image_text:
        raise ValueError("No text detected")

    # Return extracted text
    return image_text