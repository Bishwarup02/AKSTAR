from PIL import Image
import pytesseract

image_path_obtained=""


def extract_text_from_image(image_path: str) -> str:

    # Open image
    image=Image.open(image_path)

    # Convert to grayscale
    image=image.convert("L")

    # Extract text using pytesseract
    image_text=pytesseract.image_to_string(image)

    # Remove surrounding whitespace
    image_text=image_text.strip()

    # Raise ValueError if no text is detected
    if not image_text:
        raise ValueError("No text detected")

    # Return extracted text
    return image_text