from api.retrieval import retrieve_chunks
from api.llm_service import generate_rag_answer


def ask_document(question: str, document=None, top_k=3):

    # 1. Retrieve relevant chunks
    chunks = retrieve_chunks(
        query=question,
        document=document,
        top_k=top_k
    )

    if not chunks:
        return {
            "answer": "No relevant information found.",
            "sources": []
        }

    # 2. Combine retrieved content
    context = "\n\n".join(
        chunk.content for chunk in chunks
    )

    # 3. Generate answer using Groq
    answer = generate_rag_answer(
        question=question,
        context=context
    )

    # 4. Return answer and source information
    sources = [
        {
            "document_id": chunk.document_id,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content
        }
        for chunk in chunks
    ]

    return {
        "answer": answer,
        "sources": sources
    }