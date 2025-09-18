import mimetypes
import pytesseract
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
import fitz  
import docx
import json
import google.generativeai as genai

pytesseract.pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

# Set up Gemini API
with open("config.json") as f:
    config = json.load(f)

genai.configure(api_key=config["gemini_key"])

model = genai.GenerativeModel("gemini-2.0-flash")

def call_gemini(prompt, history=None):
    try:
        if history:
            convo = model.start_chat(history=history)
            response = convo.send_message(prompt)
            return response.text.strip()
        else:
            response = model.generate_content(prompt)
            return response.text.strip()
    except Exception as e:
        return f"Error communicating with AI: {e}"

def preprocess_image(image):
    # Convert to grayscale
    gray = image.convert("L")
    # Increase contrast
    enhancer = ImageEnhance.Contrast(gray)
    gray = enhancer.enhance(2.0)
    # Binarize and sharpen
    binary = gray.point(lambda x: 0 if x < 140 else 255, '1')
    return binary.filter(ImageFilter.SHARPEN)

def handle_input(text, history):
    prompt = f"Act as a tutor. Help with this student input: {text}"
    return call_gemini(prompt, history)

def process_file(file_path):
    mimetype, _ = mimetypes.guess_type(file_path)
    content = ""

    try:
        if mimetype and 'image' in mimetype:
            image = Image.open(file_path)
            processed = preprocess_image(image)
            content = pytesseract.image_to_string(processed, config='--psm 6')
        elif file_path.endswith(".pdf"):
            doc = fitz.open(file_path)
            content = "\n".join([page.get_text() for page in doc])
        elif file_path.endswith(".docx"):
            doc = docx.Document(file_path)
            content = "\n".join([para.text for para in doc.paragraphs])
        else:
            return "Unsupported file format."

        if not content.strip():
            return "Couldn't extract any meaningful text."

        prompt = f"Act as a study assistant. Read this project/document and help:\n{content}\n\nFormat mathematical expressions clearly in LaTeX if possible."
        return call_gemini(prompt)

    except Exception as e:
        return f"Failed to process file: {e}"
