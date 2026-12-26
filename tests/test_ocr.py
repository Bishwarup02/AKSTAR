from akstar.ocr import extract_text_from_image

text = extract_text_from_image(
    "data/testing/error.png"
)

print(text)