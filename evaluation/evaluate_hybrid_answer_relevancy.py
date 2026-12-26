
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
from ragas.metrics.collections import AnswerRelevancy
from ragas.embeddings import HuggingFaceEmbeddings


# --------------------------------------------------
# 1. Project configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "evaluation" / "dataset.json"

RESULTS_PATH = (
    BASE_DIR
    / "evaluation"
    / "hybrid_answer_relevancy_results.json"
)

sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django.setup()


# --------------------------------------------------
# 2. Project imports
# --------------------------------------------------

from api.models import Document
from api.rag import ask_document


# --------------------------------------------------
# 3. Groq LLM configuration
# --------------------------------------------------

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")


client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

evaluator_llm = llm_factory(
    "openai/gpt-oss-120b",
    provider="openai",
    client=client,
    max_tokens=4096
)


# --------------------------------------------------
# 4. Local embedding configuration
# --------------------------------------------------

evaluator_embeddings = HuggingFaceEmbeddings(
    model="sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)


# --------------------------------------------------
# 5. Answer Relevancy metric
# --------------------------------------------------

answer_relevancy = AnswerRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)


# --------------------------------------------------
# 6. Load evaluation dataset
# --------------------------------------------------

with open(DATASET_PATH, "r", encoding="utf-8") as file:
    dataset = json.load(file)

print("Total questions:", len(dataset))


# --------------------------------------------------
# 7. Load previous checkpoint
# --------------------------------------------------

with open(RESULTS_PATH, "r", encoding="utf-8") as file:
    saved_results = json.load(file)

completed_indices = {
    item["index"] for item in saved_results
}

print("Already evaluated:", len(completed_indices))
print("Remaining:", len(dataset) - len(completed_indices))


# --------------------------------------------------
# 8. Load document
# --------------------------------------------------

document = Document.objects.get(id=6)

print("\nDocument loaded:")
print(document.title)


# --------------------------------------------------
# 9. Save checkpoint
# --------------------------------------------------

def save_checkpoint(results):

    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)


# --------------------------------------------------
# 10. Calculate average
# --------------------------------------------------

def print_summary():

    if not saved_results:
        print("\nNo questions have been evaluated yet.")
        return

    scores = [
        item["score"]
        for item in saved_results
    ]

    average_score = sum(scores) / len(scores)

    print("\n--------------------------")
    print("Evaluation progress")
    print("Evaluated questions:", len(scores))
    print("Average Answer Relevancy:", round(average_score, 4))


# --------------------------------------------------
# 11. Evaluate remaining questions
# --------------------------------------------------

async def evaluate_all_questions():

    for index, item in enumerate(dataset, start=1):

        # Skip completed questions
        if index in completed_indices:

            print(
                f"\nSkipping {index}/{len(dataset)} "
                "- Already evaluated"
            )

            continue

        question = item["question"]

        print(f"\nEvaluating {index}/{len(dataset)}")
        print("Question:", question)

        # ------------------------------------------
        # Generate RAG answer
        # ------------------------------------------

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

                if "requests per day" in error_message:

                    print("\nDaily Groq quota exceeded.")
                    print("Checkpoint is preserved.")

                    print_summary()
                    return

                if attempt == 2:
                    raise

                wait_time = 60 * (attempt + 1)

                print(
                    f"Rate limit reached during answer generation. "
                    f"Retrying in {wait_time} seconds..."
                )

                await asyncio.sleep(wait_time)

        answer = rag_result["answer"]

        # ------------------------------------------
        # Calculate Answer Relevancy
        # ------------------------------------------

        for attempt in range(3):

            try:

                result = await answer_relevancy.ascore(
                    user_input=question,
                    response=answer
                )

                break

            except Exception as error:

                error_message = str(error).lower()

                if "429" not in error_message:
                    raise

                if "requests per day" in error_message:

                    print("\nDaily Groq quota exceeded.")
                    print("Checkpoint is preserved.")

                    print_summary()
                    return

                if attempt == 2:
                    raise

                wait_time = 60 * (attempt + 1)

                print(
                    f"Rate limit reached during answer relevancy "
                    f"evaluation. Retrying in {wait_time} seconds..."
                )

                await asyncio.sleep(wait_time)

        score = result.value

        # ------------------------------------------
        # Save successful result
        # ------------------------------------------

        saved_results.append({
            "index": index,
            "question": question,
            "score": score
        })

        save_checkpoint(saved_results)

        completed_indices.add(index)

        print("Answer Relevancy Score:", score)
        print("Checkpoint saved!")

    # ----------------------------------------------
    # Final evaluation summary
    # ----------------------------------------------

    print("\n==========================")
    print("Evaluation completed!")
    print_summary()
    print("==========================")


# --------------------------------------------------
# 12. Run evaluation
# --------------------------------------------------

if __name__ == "__main__":

    asyncio.run(evaluate_all_questions())
