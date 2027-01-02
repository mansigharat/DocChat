import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, ValidationError

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

MODEL = "openai/gpt-oss-120b"


class DocumentSummary(BaseModel):
    summary: str
    key_points: List[str]
    topics: List[str]


def summarize_document(text: str) -> DocumentSummary:

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing")

    if not text or not text.strip():
        raise ValueError("Document text cannot be empty")

    client = Groq(api_key=api_key)

    schema = DocumentSummary.model_json_schema()

    system_prompt = f"""
    You are a document analysis assistant.

    Read the document and produce a structured summary.

    Return ONLY valid JSON matching this schema:
    {schema}

    Rules:
    - summary must be 2-3 sentences.
    - key_points must contain 3-5 short points.
    - topics must contain 2-5 short topics.
    - Use only information from the document.
    - Do not invent information.
    """

    user_prompt = f"Document:\n{text}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            response_format={"type": "json_object"},
            timeout=30
        )

        result = response.choices[0].message.content

    except Exception as e:
        raise RuntimeError(f"Groq API error: {e}") from e

    try:
        return DocumentSummary.model_validate_json(result)

    except ValidationError as e:
        raise ValueError(f"Invalid summary response: {e}") from e


RAG_SYSTEM_PROMPT = """
    You are a helpful RAG assistant.

    Answer the user's question using ONLY the provided context.

    Rules:
    - Do not invent information.
    - Start directly with the answer. Do not include conversational filler, pleasantries, or introductory remarks.
    - If the answer is not present in the context,
      say "The provided documents do not contain this information."
    - Give clear and concise answers.
    """


def generate_rag_answer(question: str, context: str, max_retries: int = 2) -> str:

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing")

    if not context or not context.strip():
        raise ValueError("Retrieved context cannot be empty")

    client = Groq(api_key=api_key,max_retries=max_retries)

    system_prompt = """
    You are a helpful RAG assistant.

    Answer the user's question using ONLY the provided context.

    Rules:
    - Do not invent information.
    - Start directly with the answer. Do not include conversational filler, pleasantries, or introductory remarks.
    - If the answer is not present in the context,
      say "The provided documents do not contain this information."
    - Give clear and concise answers.
    """

    user_prompt = f"""
    Context:
    {context}

    Question:
    {question}
    """

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            timeout=30
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        raise RuntimeError(f"Groq API error: {e}") from e
