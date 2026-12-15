import os
from pydantic import BaseModel, ValidationError
from groq import Groq
from dotenv import load_dotenv
import json
from typing import List

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
model = "openai/gpt-oss-120b"

class DocumentSummary(BaseModel):
    summary : str
    key_points : List[str]
    topics : List[str]
    
schema =  DocumentSummary.model_json_schema()


def summarize_document(text: str) -> DocumentSummary:
    
    if not my_api_key:
        raise ValueError("Api is not found")

    if not text.strip():
        raise ValueError("Document text cannot be empty")
    
    client = Groq(api_key=my_api_key)

    system_prompt = f"""
            You are a document analysis assistant.
            Read the document the user gives you and produce a summary.
            Return ONLY valid JSON that matches this schema, with no extra text,
            no markdown, and no code fences:
            {schema}

            Rules:
            - "summary" must be 2-3 sentences.
            - "key_points" must be a list of 3-5 short points.
            - "topics" must be a list of 2-5 single-word or short-phrase topics.
            - Use only information from the document. Do not make things up.
        """
    
    user_prompt = f"Document:\n{text}"

    response_format = {
    "type":"json_object"
    }

    messages= [ 
        {"role": "system", "content": system_prompt},
        {"role" : "user","content": user_prompt}
    ]
    try :
        response= client.chat.completions.create(model=model, messages=messages, response_format= response_format, timeout=30)
        result = response.choices[0].message.content

    except Exception as e:
        raise RuntimeError(f"Groq API error: {e}") from e

    try:
        summary = DocumentSummary.model_validate_json(result)
        return summary

    except ValidationError as e:
        raise ValueError(f"Invalid summary response: {e}") from e


if __name__ == "__main__":
    print(summarize_document("Artificial intelligence helps machines learn from data."))