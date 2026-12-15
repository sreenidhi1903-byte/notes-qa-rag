from pypdf import PdfReader
from pathlib import Path

for pdf in sorted(Path("data").glob("*.pdf")):
    reader = PdfReader(pdf)
    text = "".join((page.extract_text() or "") for page in reader.pages)
    print(f"{pdf.name}: {len(reader.pages)} pages, {len(text)} characters")
