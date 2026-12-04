"""
Create a test PDF document for the RAG project.

Generates a multilingual printed-text PDF that works with:
  * PyPDFLoader (selectable text layer)
  * PaddleOCR (if scanned/image-based)
  * TrOCR (English handwriting fallback - not applicable to this printed test)

Run:
    python create_test_document.py

Output:
    data/test_document.pdf  (placed in your DATA_PATH folder)
"""

import os
from pathlib import Path

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False

DATA_PATH = os.environ.get("DATA_PATH", "data/")
OUTPUT_FILE = os.path.join(DATA_PATH, "test_document.pdf")


def create_pdf_reportlab(path: str) -> None:
    """Create a multilingual printed-text PDF using reportlab."""
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4

    # Page 1 - English
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, height - 72, "Test Document for RAG Pipeline")

    c.setFont("Helvetica", 12)
    c.drawString(72, height - 110, "Project: PDF Information Extractor")
    c.drawString(72, height - 130, "Pipeline: OCR -> Chunks -> Embedding -> Vector DB -> LLM")

    c.drawString(72, height - 170, "Section 1: Introduction")
    c.setFont("Helvetica", 11)
    lines_en = [
        "This is a test document for verifying the RAG (Retrieval-Augmented Generation) pipeline.",
        "It contains printed text in multiple languages to test multilingual support.",
        "The embedding model used is paraphrase-multilingual-MiniLM-L12-v2 which supports 50+ languages.",
        "OCR (PaddleOCR) is triggered only when PyPDFLoader returns empty or low-quality text.",
        "Handwritten text fallback (TrOCR) is available for English handwriting only.",
    ]
    y = height - 200
    for line in lines_en:
        c.drawString(72, y, line)
        y -= 20

    # Page 2 - Hindi (printed)
    c.showPage()
    c.setFont("Helvetica-Bold", 14)
    c.drawString(72, height - 72, "Section 2: Hindi (Printed)")

    # Note: reportlab built-in fonts don't support Devanagari. We use transliterated Hindi
    # for compatibility. For real Hindi, embed a Unicode font (e.g., Noto Sans Devanagari).
    c.setFont("Helvetica", 11)
    lines_hi = [
        "Yeh ek parikshan dastavez hai jo RAG pipeline ko verify karne ke liye banaya gaya hai.",
        "Ismein printed text kai bhashaon mein hai taaki multilingual support ki jaanchein ki ja saken.",
        "Embedding model paraphrase-multilingual-MiniLM-L12-v2 50+ bhashaon ko support karta hai.",
        "Jab PyPDFLoader se koi text nahi milta, tab PaddleOCR chalata hai.",
        "TrOCR fallback keval English hathlikhit text ke liye upyogi hai.",
    ]
    y = height - 110
    for line in lines_hi:
        c.drawString(72, y, line)
        y -= 22

    # Page 3 - French / German (printed)
    c.showPage()
    c.setFont("Helvetica-Bold", 14)
    c.drawString(72, height - 72, "Section 3: European Languages")

    c.setFont("Helvetica", 11)
    lines_fr = [
        "Français: Ceci est un document de test pour le pipeline RAG.",
        "Il contient du texte imprimé pour tester l'OCR multilingue.",
        "German: Dies ist ein Testdokument für die RAG-Pipeline.",
        "Es enthält gedruckten Text für mehrsprachige OCR-Tests.",
    ]
    y = height - 110
    for line in lines_fr:
        c.drawString(72, y, line)
        y -= 22

    c.save()
    print(f"Created test PDF: {path}")


def create_pdf_fallback(path: str) -> None:
    """Fallback: create a simple text file if reportlab is not installed."""
    txt_path = path.replace(".pdf", ".txt")
    content = """TEST DOCUMENT FOR RAG PIPELINE
================================

Project: PDF Information Extractor

Section 1: Introduction
This is a test document for verifying the RAG (Retrieval-Augmented Generation) pipeline.
It contains printed text in multiple languages to test multilingual support.
The embedding model used is paraphrase-multilingual-MiniLM-L12-v2 which supports 50+ languages.
OCR (PaddleOCR) is triggered only when PyPDFLoader returns empty or low-quality text.
Handwritten text fallback (TrOCR) is available for English handwriting only.

Section 2: Hindi (Transliterated)
Yeh ek parikshan dastavez hai jo RAG pipeline ko verify karne ke liye banaya gaya hai.
Ismein printed text kai bhashaon mein hai taaki multilingual support ki jaanchein ki ja sakein.
Embedding model paraphrase-multilingual-MiniLM-L12-v2 50+ bhashaon ko support karta hai.
Jab PyPDFLoader se koi text nahi milta, tab PaddleOCR chalata hai.

Section 3: European Languages
Francais: Ceci est un document de test pour le pipeline RAG.
Il contient du texte imprime pour tester l'OCR multilingue.
German: Dies ist ein Testdokument fur die RAG-Pipeline.
Es enthalt gedruckten Text fur mehrsprachige OCR-Tests.
"""
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"reportlab not installed. Created text file instead: {txt_path}")
    print("Open this file and print to PDF, or install reportlab: pip install reportlab")


def main() -> None:
    os.makedirs(DATA_PATH, exist_ok=True)

    if REPORTLAB_AVAILABLE:
        create_pdf_reportlab(OUTPUT_FILE)
    else:
        create_pdf_fallback(OUTPUT_FILE)

    print(f"\nNext steps:")
    print(f"1. Place this file in: {DATA_PATH}")
    print(f"2. Start the app: python run.py")
    print(f"3. Upload or index this document through the web UI")
    print(f"4. Ask questions like: 'What is this document about?' or 'What languages are supported?'")


if __name__ == "__main__":
    main()