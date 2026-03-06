from flask import Flask, request, render_template
import requests
from PyPDF2 import PdfReader
from docx import Document

app = Flask(__name__)

def extract_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def extract_docx(file):
    doc = Document(file)
    return "\n".join([p.text for p in doc.paragraphs])

@app.route("/", methods=["GET", "POST"])
def home():
    result = ""

    if request.method == "POST":
        file = request.files["document"]

        if file.filename.endswith(".pdf"):
            text = extract_pdf(file)
        elif file.filename.endswith(".docx"):
            text = extract_docx(file)
        elif file.filename.endswith(".txt"):
            text = file.read().decode("utf-8")
        else:
            return "Unsupported file type"

        text = text[:3000]

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "phi",
                "prompt" : f"""
You are a document simplification assistant.

Take the following document and rewrite it in simple English.
Do not summarize. Do not remove important information.
Explain each rule clearly using easy words.
Rewrite the following document in very simple English.

Document:
{text}
""",
                "stream": False
            }
        )

        result = response.json()["response"]

    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)