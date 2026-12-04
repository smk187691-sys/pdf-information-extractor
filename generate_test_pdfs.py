import os

DATA_DIR = r"d:\pdf-information-extractor-main\data"
os.makedirs(DATA_DIR, exist_ok=True)

# ============================================================
# 1) PRINTED TEXT PDF (works with PyPDFLoader directly)
# ============================================================
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

path1 = os.path.join(DATA_DIR, "test_printed.pdf")
c = canvas.Canvas(path1, pagesize=A4)
w, h = A4

# Page 1: English printed
c.setFont("Helvetica-Bold", 16)
c.drawString(72, h - 72, "TEST DOCUMENT - PRINTED TEXT")
c.setFont("Helvetica", 12)
c.drawString(72, h - 100, "This document has a selectable text layer.")
c.drawString(72, h - 120, "PyPDFLoader will extract this directly without OCR.")
c.drawString(72, h - 140, "Languages supported: English, Hindi, French, German, etc.")

c.drawString(72, h - 180, "Section: About RAG Pipeline")
c.setFont("Helvetica", 11)
lines = [
    "1. User Query -> LLM Rewriting -> Embedding -> Vector DB",
    "2. Retrieved Documents -> Answer LLM -> Response",
    "3. OCR (PaddleOCR) runs only if text layer is missing/empty.",
    "4. Handwriting fallback (TrOCR) is English-only, optional.",
]
y = h - 210
for line in lines:
    c.drawString(72, y, line)
    y -= 22

# Page 2: Hindi printed (transliterated)
c.showPage()
c.setFont("Helvetica-Bold", 14)
c.drawString(72, h - 72, "Section: Hindi (Printed Transliterated)")
c.setFont("Helvetica", 11)
hi_lines = [
    "Yeh ek test dastavez hai.",
    "RAG pipeline ko check karne ke liye banaya gaya hai.",
    "Printed text ke liye OCR ki zaroorat nahi hai.",
    "Agar scanned ho, tab PaddleOCR kaam karega.",
]
y = h - 110
for line in hi_lines:
    c.drawString(72, y, line)
    y -= 22

# Page 3: French + German printed
c.showPage()
c.setFont("Helvetica-Bold", 14)
c.drawString(72, h - 72, "Section: European Languages")
c.setFont("Helvetica", 11)
eu_lines = [
    "Francais: Ceci est un document de test pour le pipeline RAG.",
    "Il contient du texte imprime pour tester lOCR multilingue.",
    "German: Dies ist ein Testdokument fur die RAG-Pipeline.",
    "Es enthalt gedruckten Text für mehrsprachige OCR-Tests.",
]
y = h - 110
for line in eu_lines:
    c.drawString(72, y, line)
    y -= 22

c.save()
print("Created:", path1, os.path.getsize(path1), "bytes")

# ============================================================
# 2) IMAGE/SCANNED SIMULATION PDF (tests PaddleOCR fallback)
# ============================================================
from PIL import Image, ImageDraw, ImageFont

def make_scanned_page(text_lines, filename):
    img = Image.new("RGB", (1200, 1600), color="white")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 36)
        font_bold = ImageFont.truetype("arialbd.ttf", 44)
    except Exception:
        font = ImageFont.load_default()
        font_bold = ImageFont.load_default()

    y = 100
    d.text((100, y), "SCANNED DOCUMENT SIMULATION", fill="black", font=font_bold)
    y += 80
    for line in text_lines:
        d.text((100, y), line, fill="black", font=font)
        y += 60
    img.save(filename)
    return img

path2 = os.path.join(DATA_DIR, "test_scanned_simulation.pdf")

img1 = make_scanned_page([
    "Page 1: English Scanned Text",
    "This page has NO text layer.",
    "It is an image only.",
    "PaddleOCR must extract this.",
    "RAG pipeline test document.",
], os.path.join(DATA_DIR, "_scan_page1.png"))

img2 = make_scanned_page([
    "Page 2: Hindi Scanned (Transliterated)",
    "Yeh scanned page hai.",
    "Koi text layer nahi hai.",
    "PaddleOCR se text niklega.",
], os.path.join(DATA_DIR, "_scan_page2.png"))

img3 = make_scanned_page([
    "Page 3: French Scanned",
    "Ceci est une page scannee.",
    "Pas de couche de texte.",
    "PaddleOCR extrait ce texte.",
], os.path.join(DATA_DIR, "_scan_page3.png"))

# Combine images into a single PDF (no text layer)
img1.save(path2, save_all=True, append_images=[img2, img3])
print("Created:", path2, os.path.getsize(path2), "bytes")

# Cleanup temp images
for f in ["_scan_page1.png", "_scan_page2.png", "_scan_page3.png"]:
    try:
        os.remove(os.path.join(DATA_DIR, f))
    except Exception:
        pass

print()
print("=== TEST FILES READY ===")
print("1. test_printed.pdf          -> PyPDFLoader extracts directly (no OCR needed)")
print("2. test_scanned_simulation.pdf -> Image-only, tests PaddleOCR fallback")
print()
print("Location:", DATA_DIR)
print("Then run: python run.py")