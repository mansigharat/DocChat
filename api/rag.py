from api.retrieval import retrieve_chunks
from api.llm_service import generate_rag_answer


def ask_document(question: str, document=None, top_k=3):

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

    context = "\n\n".join(
        chunk.content for chunk in chunks
    )

    answer = generate_rag_answer(
        question=question,
        context=context
    )

    sources = [
    {
        "document_id": chunk.document_id,
        "document_title": chunk.document.title,
        "page_number": chunk.page_number,
        "content": chunk.content
    }
    for chunk in chunks
]

    return {
        "answer": answer,
        "sources": sources
    }