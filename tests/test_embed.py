from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
vector = model.encode("What is a binary tree?")
print(len(vector))
print(vector[:5])
