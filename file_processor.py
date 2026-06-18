from pypdf import PdfReader
from docx import Document
from pptx import Presentation

TXT_LIMIT = 10 * 1024 * 1024

def extract_text_from_file(file):
    filename = file.filename.lower()

    try:
        if filename.endswith(".pdf"):
            reader = PdfReader(file)
            page_count = min(len(reader.pages), 50)
            text = ""

            for page in reader.pages[:50]:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + ". "

            if text.strip():
                return text, page_count
            return "Error: No text found in PDF.", page_count

        if filename.endswith(".docx"):
            doc = Document(file)
            text = ""
            para_count = 0

            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text + ". "
                    para_count += 1

            page_count = max(1, para_count // 15)
            if text.strip():
                return text, page_count
            return "Error: No text found in DOCX.", page_count

        if filename.endswith(".pptx"):
            ppt = Presentation(file)
            page_count = min(len(ppt.slides), 50)
            text = ""

            for slide in ppt.slides[:50]:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text += shape.text + ". "

            if text.strip():
                return text, page_count
            return "Error: No text found in PPTX.", page_count

        if filename.endswith(".txt"):
            data = file.read()

            if len(data) > TXT_LIMIT:
                return "Error: TXT file size exceeds 10 MB limit.", 1

            text = data.decode("utf-8", errors="ignore")
            page_count = max(1, len(text) // 2000)

            if text.strip():
                return text, page_count
            return "Error: No text found in TXT.", page_count

        return "Unsupported file type", 1

    except Exception as e:
        return "Error: " + str(e), 1