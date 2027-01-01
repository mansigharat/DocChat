
import os
import sys
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from api.models import Document, Chunk
from api.embeddings import generate_embeddings
from api.retrieval import retrieve_chunks
from pgvector.django import CosineDistance


TOP_K = 3

dataset_path = Path(__file__).with_name("dataset.json")

with open(dataset_path, "r", encoding="utf-8") as file:
    dataset = json.load(file)


# Find matching documents
documents = Document.objects.filter(
    title__icontains="Django_ORM_Notes"
)

print("\n========== MATCHING DOCUMENTS ==========")

for doc in documents:
    print(
        f"ID: {doc.id} | "
        f"Title: {doc.title} | "
        f"Owner: {doc.owner}"
    )

if not documents.exists():
    raise ValueError("No matching Django_ORM_Notes document found.")

# IMPORTANT:
# Set this to the ID of the correct evaluation document
DOCUMENT_ID = 6

if DOCUMENT_ID is None:
    raise ValueError(
        "Please set DOCUMENT_ID after inspecting the matching documents."
    )

document = documents.get(id=DOCUMENT_ID)


def retrieve_similarity(query, document, top_k=3):

    query_embedding = generate_embeddings([query])[0]

    return list(
        Chunk.objects.filter(document=document)
        .annotate(
            distance=CosineDistance("embedding", query_embedding)
        )
        .order_by("distance")[:top_k]
    )


def evaluate(method_name, retrieval_function):

    total_hits = 0
    total_recall = 0
    total_mrr = 0

    for item in dataset:

        question = item["question"]
        relevant_pages = set(item["relevant_pages"])

        retrieved_chunks = retrieval_function(
            query=question,
            document=document,
            top_k=TOP_K
        )

        retrieved_pages = [
            chunk.page_number for chunk in retrieved_chunks
        ]

        relevant_retrieved_pages = (
            set(retrieved_pages) & relevant_pages
        )

        hit = 1 if relevant_retrieved_pages else 0

        recall = (
            len(relevant_retrieved_pages) / len(relevant_pages)
            if relevant_pages else 0
        )

        reciprocal_rank = next(
            (
                1 / rank
                for rank, page in enumerate(retrieved_pages, start=1)
                if page in relevant_pages
            ),
            0
        )

        total_hits += hit
        total_recall += recall
        total_mrr += reciprocal_rank

    count = len(dataset)

    if count == 0:
        raise ValueError("Evaluation dataset is empty.")

    print(f"\n========== {method_name} ==========")
    print(f"Hit Rate@{TOP_K}: {total_hits / count:.2f}")
    print(f"Recall@{TOP_K}: {total_recall / count:.2f}")
    print(f"MRR@{TOP_K}: {total_mrr / count:.2f}")


evaluate("SIMILARITY SEARCH", retrieve_similarity)

for lambda_value in [0.3, 0.5, 0.7, 0.9]:

    evaluate(
        f"MMR lambda={lambda_value}",
        lambda query, document, top_k: retrieve_chunks(
            query=query,
            document=document,
            top_k=top_k,
            fetch_k=12,
            lambda_param=lambda_value
        )
    )
