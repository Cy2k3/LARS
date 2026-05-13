import mimetypes
from PIL import Image
import fitz
import docx
import json
import google.generativeai as genai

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

def handle_input(text, history):
    prompt = f"Act as a tutor. Help with this student input: {text}"
    return call_gemini(prompt, history)

def process_file(file_path):
    mimetype, _ = mimetypes.guess_type(file_path)

    try:
        if mimetype and 'image' in mimetype:
            image = Image.open(file_path)
            prompt = "Act as a study assistant. Read this project/document and help. Format mathematical expressions clearly in LaTeX if possible."
            response = model.generate_content([prompt, image])
            return response.text.strip()

        content = ""
        if file_path.endswith(".pdf"):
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
