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
RESULTS_PATH = BASE_DIR / "evaluation" / "faithfulness_results.json"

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


# 5. Load existing checkpoint results
with open(RESULTS_PATH, "r", encoding="utf-8") as file:
    saved_results = json.load(file)

completed_indices = {
    item["index"] for item in saved_results
}

print("Already evaluated:", len(completed_indices))
print("Remaining:", len(dataset) - len(completed_indices))


# 6. Load Django document
document = Document.objects.get(id=6)

print("\nDocument loaded:")
print(document.title)


# 7. Save checkpoint after every successful evaluation
def save_checkpoint(results):

    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)


# 8. Evaluate remaining questions
async def evaluate_all_questions():

    for index, item in enumerate(dataset, start=1):

        # Skip previously evaluated questions
        if index in completed_indices:
            print(f"\nSkipping {index}/{len(dataset)} - Already evaluated")
            continue

        question = item["question"]

        print(f"\nEvaluating {index}/{len(dataset)}")
        print("Question:", question)

        # Generate RAG answer with retry
        for attempt in range(3):

            try:
                rag_result = await sync_to_async(ask_document)(
                    question=question,
                    document=document
                )
                break

            except Exception as error:

                error_message = str(error).lower()

                if "429" not in error_message:
                    raise

                # Stop if daily quota is exhausted
                if "requests per day" in error_message:
                    print("Daily Groq quota exceeded.")
                    print("Stopping evaluation. Checkpoint is preserved.")
                    raise

                if attempt == 2:
                    raise

                wait_time = 60 * (attempt + 1)

                print(
                    f"Rate limit reached during answer generation. "
                    f"Retrying in {wait_time} seconds..."
                )

                await asyncio.sleep(wait_time)

        answer = rag_result["answer"]

        # Extract retrieved contexts
        contexts = [
            source["content"]
            for source in rag_result["sources"]
        ]

        if not contexts:
            print("No contexts retrieved. Skipping.")
            continue

        # Calculate Faithfulness with retry
        for attempt in range(3):

            try:
                result = await faithfulness.ascore(
                    user_input=question,
                    response=answer,
                    retrieved_contexts=contexts
                )
                break

            except Exception as error:

                error_message = str(error).lower()

                if "429" not in error_message:
                    raise

                # Stop if daily quota is exhausted
                if "requests per day" in error_message:
                    print("Daily Groq quota exceeded.")
                    print("Stopping evaluation. Checkpoint is preserved.")
                    raise

                if attempt == 2:
                    raise

                wait_time = 60 * (attempt + 1)

                print(
                    f"Rate limit reached during faithfulness evaluation. "
                    f"Retrying in {wait_time} seconds..."
                )

                await asyncio.sleep(wait_time)

        score = result.value

        # Store successful result
        saved_results.append({
            "index": index,
            "question": question,
            "score": score
        })

        # Save immediately after each successful evaluation
        save_checkpoint(saved_results)

        completed_indices.add(index)

        print("Faithfulness Score:", score)
        print("Checkpoint saved!")

    # 9. Calculate average using all saved scores
    if saved_results:

        scores = [
            item["score"]
            for item in saved_results
        ]

        average_score = sum(scores) / len(scores)

        print("\n--------------------------")
        print("Evaluation completed!")
        print("Evaluated questions:", len(scores))
        print("Average Faithfulness:", round(average_score, 4))


if __name__ == "__main__":
    asyncio.run(evaluate_all_questions())
