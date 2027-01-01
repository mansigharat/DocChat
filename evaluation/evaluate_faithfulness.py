import json
import os
import sys
import django
import asyncio

from pathlib import Path
from dotenv import load_dotenv
from asgiref.sync import sync_to_async

from openai import OpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "evaluation" / "dataset.json"
RESULTS_PATH = BASE_DIR / "evaluation" / "faithfulness_top5_results.json"

sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django.setup()

from api.models import Document
from api.rag import ask_document

with open(DATASET_PATH, "r", encoding="utf-8") as file:
    dataset = json.load(file)

print("Total questions:", len(dataset))

if RESULTS_PATH.exists():
    with open(RESULTS_PATH, "r", encoding="utf-8") as file:
        saved_results = json.load(file)
else:
    saved_results = []


client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

evaluator_llm = llm_factory(
    "openai/gpt-oss-120b",
    provider="openai",
    client=client,
    max_tokens=4096
)

faithfulness = Faithfulness(llm=evaluator_llm)

document = Document.objects.get(
    id=6,
    status=Document.Status.READY
)

print("\nDocument loaded:", document.title)


def save_checkpoint(results):
    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)


async def evaluate_all_questions():

    total_questions = len(dataset)

    for index, item in enumerate(dataset, start=1):

        # Skip questions already evaluated
        if any(r["index"] == index for r in saved_results):
            continue

        question = item["question"]

        print(f"\nEvaluating Question {index}/{total_questions}")
        print("Question:", question)

        # Generate answer using DocChat RAG
        rag_result = await sync_to_async(ask_document)(
            question=question,
            document=document
        )

        answer = rag_result["answer"]

        contexts = [
            source["content"]
            for source in rag_result["sources"]
        ]

        if not contexts:
            score = 0.0
        else:
            result = await faithfulness.ascore(
                user_input=question,
                response=answer,
                retrieved_contexts=contexts
            )
            score = result.value

        saved_results.append({
            "index": index,
            "question": question,
            "answer": answer,
            "contexts": contexts,
            "score": score
        })

        save_checkpoint(saved_results)

        print("Faithfulness Score:", score)

    average = sum(r["score"] for r in saved_results) / len(saved_results)

    print("\n========== FINAL FAITHFULNESS RESULT ==========")
    print("Evaluated questions:", len(saved_results))
    print("Average Faithfulness:", round(average, 4))


if __name__ == "__main__":
    asyncio.run(evaluate_all_questions())