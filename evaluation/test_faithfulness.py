import os
import sys
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness

# Project setup
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from api.models import Document
from api.rag import ask_document

# RAGAS evaluator setup
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

evaluator_llm = llm_factory(
    "openai/gpt-oss-120b",
    provider="openai",
    client=client
)

faithfulness = Faithfulness(llm=evaluator_llm)



def get_docchat_result():

    document = Document.objects.get(id=6)

    question = "What is Django ORM?"

    rag_result = ask_document(
        question=question,
        document=document
    )

    answer = rag_result["answer"]

    contexts = [
        source["content"]
        for source in rag_result["sources"]
    ]

    print("\nQuestion:", question)
    print("\nDocChat Answer:", answer)
    print("\nRetrieved Contexts:", len(contexts))

    return question, answer, contexts


async def evaluate_answer(question, answer, contexts):

    if not contexts:
        print("No contexts retrieved. Cannot evaluate.")
        return

    result = await faithfulness.ascore(
        user_input=question,
        response=answer,
        retrieved_contexts=contexts
    )

    print("\nFaithfulness Score:", result.value)


if __name__ == "__main__":

    question, answer, contexts = get_docchat_result()

    asyncio.run(
        evaluate_answer(question, answer, contexts)
    )
