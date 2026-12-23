
import os
import asyncio

from dotenv import load_dotenv
from groq import Groq
from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

evaluator_llm = llm_factory(
    "openai/gpt-oss-120b",
    provider="groq",
    client=client
)

faithfulness = Faithfulness(llm=evaluator_llm)


async def evaluate_answer():

    result = await faithfulness.ascore(
        user_input="What is Django ORM?",
        response=(
            "Django ORM allows developers to interact "
            "with databases using Python objects."
        ),
        retrieved_contexts=[
            (
                "Django ORM is an abstraction layer that "
                "allows developers to interact with databases "
                "using Python objects instead of writing SQL."
            )
        ]
    )

    print("Faithfulness Score:", result.value)


if __name__ == "__main__":
    asyncio.run(evaluate_answer())
