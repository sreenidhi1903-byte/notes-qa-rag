import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from retrieve import retrieve

# (question, file that contains the answer) -- REPLACE with questions YOUR notes answer
ANSWERABLE = [
    ("What is gender socialization?", "gendernotes.pdf"),
    ("What is the difference between a list and a tuple?", "pythonnotes.pdf"),
    # add about 8 more, 2-3 per PDF
]

# questions your notes do NOT answer -- REPLACE the near-topic ones too
UNANSWERABLE = [
    "Who won the 2011 cricket world cup?",
    "How do I cook biryani?",
    "What is the capital of Australia?",
    # add 3 near-topic ones
]

top1_hits = top5_hits = 0
answerable_scores = []

print("ANSWERABLE QUESTIONS")
for question, expected in ANSWERABLE:
    hits = retrieve(question, k=5)
    sources = [h["source"] for h in hits]
    top1 = sources[0] == expected
    top5 = expected in sources
    top1_hits += top1
    top5_hits += top5
    best = hits[0]["similarity"]
    answerable_scores.append(best)
    print(f"{best:.3f}  top1={'Y' if top1 else 'N'}  top5={'Y' if top5 else 'N'}  {question}")

print("\nUNANSWERABLE QUESTIONS")
unanswerable_scores = []
for question in UNANSWERABLE:
    best = retrieve(question, k=1)[0]["similarity"]
    unanswerable_scores.append(best)
    print(f"{best:.3f}  {question}")

print("\nSUMMARY")
n = len(ANSWERABLE)
print(f"Top-1 source hit rate: {top1_hits}/{n}")
print(f"Top-5 source hit rate: {top5_hits}/{n}")
print(f"Answerable   best-similarity: min={min(answerable_scores):.3f}  max={max(answerable_scores):.3f}")
print(f"Unanswerable best-similarity: min={min(unanswerable_scores):.3f}  max={max(unanswerable_scores):.3f}")
