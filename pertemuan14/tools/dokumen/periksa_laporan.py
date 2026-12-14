"""Periksa file final serta buat indeks halaman dan pratinjau di folder tools."""
from pathlib import Path
import json
import sys
import zipfile
import hashlib
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
OUT = BASE / "laporan"
sys.path.append(str(BASE / ".document-tools"))
import pymupdf as fitz
from pptx import Presentation
from docx import Document
from PIL import Image, ImageDraw

paper = OUT / "Makalah_Harga_Laptop_Ari_Fijaya"
slides = OUT / "Presentasi_Harga_Laptop_Ari_Fijaya"
for file in [paper.with_suffix(".docx"), slides.with_suffix(".pptx")]:
    with zipfile.ZipFile(file) as archive:
        assert archive.testzip() is None
def embedded_images(path, prefix):
    with zipfile.ZipFile(path) as archive:
        return {hashlib.sha256(archive.read(name)).hexdigest()
                for name in archive.namelist() if name.startswith(prefix) and not name.endswith("/")}

required_graphs = {hashlib.sha256((HERE / "assets" / name).read_bytes()).hexdigest()
                   for name in ["distribusi_rupiah.png", "perbandingan_cv_rupiah.png", "aktual_prediksi_rupiah.png"]}
assert required_graphs.issubset(embedded_images(paper.with_suffix(".docx"), "word/media/"))
assert required_graphs.issubset(embedded_images(slides.with_suffix(".pptx"), "ppt/media/"))
docx = Document(paper.with_suffix(".docx"))
assert docx.core_properties.author == "Ari Fijaya"
deck = Presentation(slides.with_suffix(".pptx"))
assert len(deck.slides) == 12
for index, slide in enumerate(deck.slides):
    assert slide.has_notes_slide
    text = "\n".join(shape.text_frame.text for shape in slide.shapes if shape.has_text_frame)
    assert "202343500352" in text and "X7C" in text
    for shape in slide.shapes:
        assert 0 <= shape.left and 0 <= shape.top
        assert shape.left + shape.width <= deck.slide_width + 100
        assert shape.top + shape.height <= deck.slide_height + 100
pdf = fitz.open(paper.with_suffix(".pdf"))
pdf_slides = fitz.open(slides.with_suffix(".pdf"))
assert len(pdf_slides) == 12
assert all(len(pdf_slides[index].get_images()) >= 1 for index in [3, 6, 7]), "PDF slide 4, 7, 8 belum memuat grafik terbaru"
all_text = "\n".join(page.get_text() for page in pdf)
for term in ["202343500352", "X7C", "188,35", "0,8233", "BAB V"]:
    assert term in all_text, term
chapters = ["ABSTRAK", "DAFTAR ISI", "BAB I PENDAHULUAN", "BAB II DASAR TEORI", "BAB III METODE PENELITIAN", "BAB IV HASIL DAN PEMBAHASAN", "BAB V KESIMPULAN DAN SARAN", "DAFTAR PUSTAKA"]
mapping = {}
for index, page in enumerate(pdf):
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            text = "".join(span["text"] for span in line["spans"]).strip()
            if text in chapters and max(span["size"] for span in line["spans"]) >= 13:
                mapping.setdefault(text, index+1)
assert set(mapping) == set(chapters), mapping
(HERE / "halaman.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")


def contact(document, dest, width, columns=3):
    height = int(width * document[0].rect.height / document[0].rect.width)
    sheet = Image.new("RGB", (columns*(width+16)+16, ((len(document)+columns-1)//columns)*(height+30)+16), "#d8e1ea")
    draw = ImageDraw.Draw(sheet)
    for index, page in enumerate(document):
        pix = page.get_pixmap(matrix=fitz.Matrix(width/page.rect.width, width/page.rect.width), alpha=False)
        image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        x, y = 16+index%columns*(width+16), 16+index//columns*(height+30)
        sheet.paste(image, (x, y))
        draw.text((x+3, y+height+4), str(index+1), fill="#142d45")
    sheet.save(dest, quality=90)


contact(pdf_slides, HERE / "pratinjau_slide.jpg", 480)
contact(pdf, HERE / "pratinjau_makalah.jpg", 320)
summary = {"pages": len(pdf), "slides": len(pdf_slides), "halaman": mapping,
           "checks": ["arsip Word/PPT", "identitas", "angka hasil", "12 slide", "batas shape", "3 grafik identik dari makalah ke PPT"]}
(HERE / "validasi.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
