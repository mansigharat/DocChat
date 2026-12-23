import numpy as np

from pgvector.django import CosineDistance
from api.models import Chunk
from api.embeddings import generate_embeddings


def cosine_similarity(a, b):

    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )


def retrieve_chunks(
    query,
    document=None,
    top_k=3,
    fetch_k=12,
    lambda_param=0.7
):

    query_embedding = np.array(
        generate_embeddings([query])[0]
    )

    chunks = Chunk.objects.all()

    if document:
        chunks = chunks.filter(document=document)

    candidates = list(
        chunks.annotate(
            distance=CosineDistance(
                "embedding",
                query_embedding.tolist()
            )
        ).order_by("distance")[:fetch_k]
    )

    selected = []

    while candidates and len(selected) < top_k:

        best_chunk = None
        best_score = float("-inf")

        for chunk in candidates:

            chunk_embedding = np.array(chunk.embedding)

            relevance = cosine_similarity(
                query_embedding,
                chunk_embedding
            )

            redundancy = max(
                [
                    cosine_similarity(
                        chunk_embedding,
                        np.array(selected_chunk.embedding)
                    )
                    for selected_chunk in selected
                ],
                default=0
            )

            mmr_score = (
                lambda_param * relevance
                - (1 - lambda_param) * redundancy
            )

            if mmr_score > best_score:
                best_score = mmr_score
                best_chunk = chunk

        selected.append(best_chunk)
        candidates.remove(best_chunk)

    return selected