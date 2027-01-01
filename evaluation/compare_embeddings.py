import numpy as np
from api.embeddings import get_model, generate_embeddings

texts = [
    "Django is a Python web framework.",
    "PostgreSQL supports vector similarity search.",
    "Celery handles background tasks.",
    "JWT is used for authentication.",
    "Retrieval augmented generation uses relevant document chunks.",
]

# Original Sentence Transformers embeddings
model = get_model()
st_embeddings = model.encode(
    texts,
    normalize_embeddings=True
)

# New ONNX embeddings
onnx_embeddings = np.array(generate_embeddings(texts))

# Compare both implementations
for i, text in enumerate(texts):
    similarity = np.dot(
        st_embeddings[i],
        onnx_embeddings[i]
    )

    difference = np.max(
        np.abs(st_embeddings[i] - onnx_embeddings[i])
    )

    print(f"\nText: {text}")
    print(f"Cosine similarity: {similarity:.6f}")
    print(f"Maximum absolute difference: {difference:.6f}")