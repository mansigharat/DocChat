import numpy as np
from api.embeddings import generate_embeddings, get_model

texts = ["What is the main objective?", "Django ORM notes " * 100]
old = get_model().encode(texts, normalize_embeddings=True)
new = np.array(generate_embeddings(texts))
print("Biggest difference:", np.abs(old - new).max())