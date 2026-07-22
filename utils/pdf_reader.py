import os
from groq import Groq
from dotenv import load_dotenv
import PyPDF2

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def summarize_pdf(pdf_file):

    pdf = PyPDF2.PdfReader(pdf_file)

    text = ""

    for page in pdf.pages:
        text += page.extract_text()

    prompt = f"""
Summarize this PDF in simple language.

{text[:12000]}
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Error: {e}"