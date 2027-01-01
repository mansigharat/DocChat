
from django.db import transaction
from api.models import Chunk
from api.chunking import chunk_text
from api.embeddings import generate_embeddings


def ingest_document(document, page_texts):

    chunk_data = []

    for page_number, page_text in enumerate(page_texts, start=1):

        if not page_text.strip():
            continue

        chunks = chunk_text(page_text)

        for content in chunks:
            chunk_data.append({
                "content": content,
                "page_number": page_number
            })

    if not chunk_data:
        raise ValueError("Document has no extractable text.")

    texts = [item["content"] for item in chunk_data]
    embeddings = generate_embeddings(texts)

    if len(embeddings) != len(chunk_data):
        raise ValueError(
            "Number of embeddings does not match number of chunks."
        )

    chunk_objects = []

    for index, (item, embedding) in enumerate(zip(chunk_data, embeddings)):

        chunk_objects.append(
            Chunk(
                document=document,
                content=item["content"],
                chunk_index=index,
                page_number=item["page_number"],
                embedding=embedding
            )
        )

    with transaction.atomic():

        Chunk.objects.filter(document=document).delete()

        Chunk.objects.bulk_create(chunk_objects)

    return len(chunk_objects)
