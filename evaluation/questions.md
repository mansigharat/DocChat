Yess! This is actually a very good next milestone. We have a working RAG pipeline. Now we need to prove **how well it works**, identify weaknesses, and monitor its performance.

Let's make DocChat more like a production-grade AI application.

## **Next milestone: RAG Evaluation + Observability**

I'd divide this into four parts.

**1. RAG Evaluation**

Start here

Measure whether retrieval and generated answers are good.

- Retrieval precision / Recall\@K
- Mean Reciprocal Rank (MRR)
- Answer relevance
- Faithfulness (does the answer stay grounded in retrieved context?)
- Citation correctness

  **2. LLM Evaluation**

Evaluate answer quality using test questions and expected answers.

- Correctness
- Completeness
- Hallucination detection

  **3. Observability**

Track what happens inside the RAG pipeline.

- Retrieval latency
- LLM response latency
- Retrieved chunks and similarity scores
- Errors and failures
- Token usage and API cost, where available

  **4. Performance Testing**

Test how the application behaves under load.

- Response time
- Concurrent requests
- Database query performance
- Background task performance

## **Tools we'll consider**

| Tool                     | Purpose                         |
| ------------------------ | ------------------------------- |
| Custom Python evaluation | Our first evaluation pipeline   |
| RAGAS                    | RAG-specific evaluation metrics |
| Langfuse                 | LLM tracing and observability   |
| Locust                   | Load testing                    |

We don't need to install everything immediately. We'll build the fundamentals first and avoid unnecessary API costs.

## **Let's start with RAG Evaluation**

Our first task will be to create an evaluation dataset.

For example:

| Question            | Expected answer                                                     |
| ------------------- | ------------------------------------------------------------------- |
| What is Django ORM? | An abstraction for interacting with databases using Python objects. |
| What is a QuerySet? | A collection of database queries representing objects.              |

We'll use this dataset to test DocChat and measure its retrieval and answer quality.

**One important principle:** We should evaluate retrieval separately from answer generation. Otherwise, we won't know which part of the RAG pipeline is failing.

Let's build this step by step, starting with the evaluation dataset.

1. Hit Rate@3: Did at least one relevant chunk appear in the top 3?
Question: Did DocChat find at least one correct chunk in its top 3 results?

2. Recall@3: What fraction of all relevant chunks were retrieved?
It measures how much of the relevant information DocChat successfully retrieved.
Imagine a question has 4 relevant chunks in our evaluation labels.
DocChat retrieves 3 chunks, and 2 of them are relevant.

3. MRR@3: How high was the first relevant chunk ranked?
MRR means Mean Reciprocal Rank.
It measures how high the first correct result appears.

Metric	What does it tell us?
Hit Rate@3	Did we find at least one correct result?
MRR@3	How high did the first correct result appear?
Recall@3	How much relevant information did we retrieve?

**MMR = Maximum Marginal Relevance.**

It is a retrieval technique that balances:

- **Relevance:** How closely a chunk matches the user's question.
- **Diversity:** How much new information a chunk provides compared with already selected chunks.


Retrieval method	What it finds
Vector search	Meaning and semantic similarity
Keyword search	Exact words and technical terms
Hybrid retrieval	Combines both results

The LLM does not decide when to use vector search or keyword search. Our retrieval system runs both searches before the LLM receives any context.
