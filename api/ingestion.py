from api.models import Chunk
from api.chunking import chunk_text
from api.embeddings import generate_embeddings


def ingest_document(document):

    text = document.extracted_text

    if not text:
        raise ValueError("Document has no extracted text.")

    # 1. Split text into chunks
    chunks = chunk_text(text)

    # 2. Generate embeddings
    embeddings = generate_embeddings(chunks)

    # 3. Delete old chunks before re-ingestion
    Chunk.objects.filter(document=document).delete()

    # 4. Prepare database records
    chunk_objects = []

    for index, (content, embedding) in enumerate(zip(chunks, embeddings)):

        chunk_objects.append(
            Chunk(
                document=document,
                content=content,
                chunk_index=index,
                embedding=embedding
            )
        )

    # 5. Save all chunks
    Chunk.objects.bulk_create(chunk_objects)

    return len(chunk_objects)