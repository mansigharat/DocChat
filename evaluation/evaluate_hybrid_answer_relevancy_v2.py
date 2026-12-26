import asyncio
import json
import os
import sys
from pathlib import Path

import django
from asgiref.sync import sync_to_async
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
EVAL_DIR = BASE_DIR / "evaluation"

DATASET_PATH = EVAL_DIR / "dataset.json"

RESULTS_PATH = (
    EVAL_DIR / "hybrid_answer_relevancy_v2_results.json"
)

ANSWERS_PATH = (
    EVAL_DIR / "hybrid_answers_cache.json"
)

DOCUMENT_ID = 6

STRICTNESS = 3



sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

django.setup()

from api.models import Document
from api.rag import ask_document


from openai import OpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import AnswerRelevancy
from ragas.embeddings import HuggingFaceEmbeddings


api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")


def load_json(path, default):
    if not path.exists():
        return default

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Invalid JSON file: {path}"
        ) from e


def save_json(path, data):
    temp_path = path.with_suffix(path.suffix + ".tmp")

    temp_path.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    temp_path.replace(path)

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
    max_retries=0
)


evaluator_llm = llm_factory(
    "openai/gpt-oss-120b",
    provider="openai",
    client=client,
    max_tokens=4096,
    max_retries=1
)


evaluator_embeddings = HuggingFaceEmbeddings(
    model="sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)


answer_relevancy = AnswerRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings,
    strictness=STRICTNESS
)


dataset = load_json(DATASET_PATH, [])
results = load_json(RESULTS_PATH, [])
answers_cache = load_json(ANSWERS_PATH, {})

document = Document.objects.get(id=DOCUMENT_ID)

print(f"Total questions: {len(dataset)}")
print(f"Completed evaluations: {len(results)}")
print(f"Cached answers: {len(answers_cache)}")
print(f"Document: {document.title}")


async def main():

    completed_questions = {
        item["question"] for item in results
    }

    for index, item in enumerate(dataset, start=1):

        question = item["question"]

        if question in completed_questions:
            print(f"Skipping completed question: {question}")
            continue

        print(f"\nProcessing {index}/{len(dataset)}")
        print(f"Question: {question}")

        try:
            if question in answers_cache:
                answer = answers_cache[question]
                print("Using cached answer")

            else:
                rag_result = await sync_to_async(
                    ask_document
                )(
                    question=question,
                    document=document,
                    max_retries=0
                )

                answer = rag_result["answer"]

                answers_cache[question] = answer
                save_json(ANSWERS_PATH, answers_cache)

            score = await answer_relevancy.ascore(
                user_input=question,
                response=answer
            )

            score_value = float(score.value)

            results.append({
                "question": question,
                "ground_truth": item["ground_truth"],
                "answer": answer,
                "answer_relevancy": score_value
            })

            save_json(RESULTS_PATH, results)

            completed_questions.add(question)

            print(f"Answer Relevancy: {score_value:.4f}")

        except Exception as e:
            error_message = str(e)
            print(f"Evaluation stopped: {error_message}")

            if "per day" in error_message.lower():
                print("Daily quota reached. Stopping evaluation.")
                break

            raise


if __name__ == "__main__":
    asyncio.run(main())

