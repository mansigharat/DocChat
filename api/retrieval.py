import numpy as np

from pgvector.django import CosineDistance
from django.contrib.postgres.search import (
    SearchVector,
    SearchQuery,
    SearchRank,
)

from api.models import Chunk
from api.embeddings import generate_embeddings


def cosine_similarity(a, b):

    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )


# --------------------------------
# ORIGINAL VECTOR + MMR RETRIEVAL
# --------------------------------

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


# --------------------------------
# VECTOR SEARCH (RANKED CANDIDATES)
# --------------------------------

def vector_search(query, document=None, fetch_k=12):

    query_embedding = generate_embeddings([query])[0]

    chunks = Chunk.objects.all()

    if document:
        chunks = chunks.filter(document=document)

    return list(
        chunks.annotate(
            distance=CosineDistance(
                "embedding",
                query_embedding
            )
        ).order_by("distance")[:fetch_k]
    )


# --------------------------------
# KEYWORD SEARCH (RANKED CANDIDATES)
# --------------------------------


def keyword_search(query, document=None, fetch_k=12):

    stop_words = {
        "what", "is", "the", "a", "an",
        "and", "or", "between", "does",
        "do", "how", "why", "when",
        "where", "which", "who", "of",
        "to", "in", "on", "for", "with",
        "explain", "difference","work"
    }


    raw_terms = [
        word.strip("?!.,:;()\"'")
        for word in query.lower().split()
    ]

    terms = []

    for word in raw_terms:

        if len(word) <= 1 or word in stop_words:
            continue

        terms.append(word)

        if "_" in word:
            terms.extend(word.split("_"))

    terms = list(dict.fromkeys(terms))
    

    if not terms:
        return []

    search_query = None

    for term in terms:

        term_query = SearchQuery(
            term,
            search_type="plain"
        )

        if search_query is None:
            search_query = term_query
        else:
            search_query |= term_query

    chunks = Chunk.objects.all()

    if document:
        chunks = chunks.filter(document=document)

    return list(
        chunks.annotate(
            search_rank=SearchRank(
                SearchVector("content"),
                search_query
            )
        )
        .filter(search_rank__gt=0)
        .order_by("-search_rank")[:fetch_k]
    )



# --------------------------------
# HYBRID RETRIEVAL USING RRF
# --------------------------------

def hybrid_retrieve_chunks(
    query,
    document=None,
    top_k=3,
    fetch_k=12,
    rrf_k=60
):

    vector_results = vector_search(
        query=query,
        document=document,
        fetch_k=fetch_k
    )

    keyword_results = keyword_search(
        query=query,
        document=document,
        fetch_k=fetch_k
    )

    rrf_scores = {}
    chunk_objects = {}

    for rank, chunk in enumerate(vector_results, start=1):

        rrf_scores[chunk.id] = (
            rrf_scores.get(chunk.id, 0)
            + 1 / (rrf_k + rank)
        )

        chunk_objects[chunk.id] = chunk

    for rank, chunk in enumerate(keyword_results, start=1):

        rrf_scores[chunk.id] = (
            rrf_scores.get(chunk.id, 0)
            + 1 / (rrf_k + rank)
        )

        chunk_objects[chunk.id] = chunk

    ranked_chunks = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    return [
        chunk_objects[chunk_id]
        for chunk_id in ranked_chunks[:top_k]
    ]
