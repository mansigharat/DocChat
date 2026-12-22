from pgvector.django import CosineDistance
from api.models import Chunk
from api.embeddings import generate_embeddings


def retrieve_chunks(query, document=None, top_k=3):

    query_embedding = generate_embeddings([query])[0]

    chunks = Chunk.objects.all()

    if document:
        chunks = chunks.filter(document=document)

    results = chunks.annotate(
        distance=CosineDistance("embedding", query_embedding)
    ).order_by("distance")[:top_k]

    return results