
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


# 1. Project setup
BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "evaluation" / "dataset.json"

sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django.setup()


# 2. Import Django modules
from api.models import Document
from api.rag import ask_document


# 3. Configure RAGAS evaluator using Groq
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


# 4. Load evaluation dataset
with open(DATASET_PATH, "r", encoding="utf-8") as file:
    dataset = json.load(file)

print("Total questions:", len(dataset))


# 5. Load Django document
document = Document.objects.get(id=6)

print("\nDocument loaded:")
print(document.title)


# 6. Evaluate all questions
async def evaluate_all_questions():

    scores = []

    for index, item in enumerate(dataset, start=1):

        question = item["question"]

        print(f"\nEvaluating {index}/{len(dataset)}")
        print("Question:", question)

        # Run synchronous Django RAG pipeline safely
        rag_result = await sync_to_async(ask_document)(
            question=question,
            document=document
        )

        answer = rag_result["answer"]

        # Extract retrieved contexts
        contexts = [
            source["content"]
            for source in rag_result["sources"]
        ]

        if not contexts:
            print("No contexts retrieved. Skipping.")
            continue

        for attempt in range(3):
            try:
                result = await faithfulness.ascore(
                    user_input=question,
                    response=answer,
                    retrieved_contexts=contexts
                )
                break

            except Exception as error:
                if "429" not in str(error):
                    raise

                if attempt == 2:
                    raise

        wait_time = 60
        print(f"Rate limit reached. Retrying in {wait_time} seconds...")
        await asyncio.sleep(wait_time)

        score = result.value
        scores.append(score)

        print("Faithfulness Score:", score)

    # Calculate average
    if scores:
        average_score = sum(scores) / len(scores)

        print("\n--------------------------")
        print("Evaluation completed!")
        print("Evaluated questions:", len(scores))
        print("Average Faithfulness:", round(average_score, 4))


if __name__ == "__main__":
    asyncio.run(evaluate_all_questions())
