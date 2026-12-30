import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pypdf import PdfReader
from config import DATA_DIR
from retrieve import retrieve

# (question, file that has the answer, a word/phrase that must appear in that file)
ANSWERABLE = [
    ("What is gender socialization?", "gendernotes.pdf", "gender socialization"),
    ("What are gender stereotypes?", "gendernotes.pdf", "gender stereotypes"),
    ("When is the most intense period of socialization?", "gendernotes.pdf", "most intense period of socialization"),
    ("What is the difference between a list and a tuple?", "pythonnotes.pdf", "tuple"),
    ("What is a dictionary in Python?", "pythonnotes.pdf", "dictionary"),
    ("How do you define a function in Python?", "pythonnotes.pdf", "function"),
    ("What is the difference between happiness and prosperity?", "humanethics.pdf", "prosperity"),
    ("What is trust in a relationship?", "humanethics.pdf", "trust"),
    ("What is natural acceptance?", "humanethics.pdf", "natural acceptance"),
    ("What is HTML?", "wtnotes.pdf", "html"),
    ("What is CSS used for?", "wtnotes.pdf", "css"),
    ("What is a servlet?", "wtnotes.pdf", "servlet"),
    ("What is XML?", "wtnotes.pdf", "xml"),
]

# (question, a word that must NOT appear in any PDF, or None for off-topic)
UNANSWERABLE = [
    ("Who won the 2011 cricket world cup?", None),
    ("How do I cook biryani?", None),
    ("What is the capital of Australia?", None),
    ("What is a Python decorator?", "decorator"),
    ("What is ReactJS and how does it work?", "reactjs"),
    ("What is the gender pay gap in India?", "pay gap"),
]


def load_texts():
    texts = {}
    for pdf in sorted(DATA_DIR.glob("*.pdf")):
        reader = PdfReader(pdf)
        raw = " ".join((page.extract_text() or "") for page in reader.pages)
        texts[pdf.name] = " ".join(raw.lower().split())
    return texts


texts = load_texts()

print("CHECKING QUESTIONS AGAINST YOUR PDFs")
valid_answerable = []
for question, source_file, keyword in ANSWERABLE:
    if source_file not in texts:
        print(f"  SKIP (file not found: {source_file}): {question}")
    elif keyword.lower() not in texts[source_file]:
        print(f"  SKIP ('{keyword}' not found in {source_file}): {question}")
    else:
        valid_answerable.append((question, source_file))

valid_unanswerable = []
for question, absent in UNANSWERABLE:
    if absent and any(absent.lower() in t for t in texts.values()):
        print(f"  SKIP ('{absent}' IS in your notes): {question}")
    else:
        valid_unanswerable.append(question)

print(f"  Using {len(valid_answerable)} answerable and {len(valid_unanswerable)} unanswerable questions\n")
if not valid_answerable or not valid_unanswerable:
    raise SystemExit("Not enough valid questions. Add more to the lists.")

top1_hits = top5_hits = 0
answerable_scores = []

print("ANSWERABLE QUESTIONS")
for question, expected in valid_answerable:
    hits = retrieve(question, k=5)
    sources = [h["source"] for h in hits]
    top1 = sources[0] == expected
    top5 = expected in sources
    top1_hits += top1
    top5_hits += top5
    best = hits[0]["similarity"]
    answerable_scores.append(best)
    print(f"{best:.3f}  top1={'Y' if top1 else 'N'}  top5={'Y' if top5 else 'N'}  {question}  -> {hits[0]['source']} p{hits[0]['page']}")

print("\nUNANSWERABLE QUESTIONS")
unanswerable_scores = []
for question in valid_unanswerable:
    top = retrieve(question, k=1)[0]
    unanswerable_scores.append(top["similarity"])
    print(f"{top['similarity']:.3f}  {question}  -> {top['source']} p{top['page']}")

print("\nSUMMARY")
n = len(valid_answerable)
print(f"Top-1 source hit rate: {top1_hits}/{n}")
print(f"Top-5 source hit rate: {top5_hits}/{n}")
print(f"Answerable   best-similarity: min={min(answerable_scores):.3f}  max={max(answerable_scores):.3f}")
print(f"Unanswerable best-similarity: min={min(unanswerable_scores):.3f}  max={max(unanswerable_scores):.3f}")
