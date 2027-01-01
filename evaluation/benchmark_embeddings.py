
import os
import sys
import time
import statistics
from pathlib import Path

import numpy as np
import psutil

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from api.models import Chunk
from api.embeddings import get_model, generate_embeddings


DOCUMENT_ID = 22
BATCH_SIZE = 16
RUNS = 10
WARMUP_RUNS = 2

process = psutil.Process(os.getpid())

# Load the same 49 chunks for both implementations.
texts = list(
    Chunk.objects.filter(document_id=DOCUMENT_ID)
    .order_by("chunk_index")
    .values_list("content", flat=True)
)

if not texts:
    raise ValueError(f"No chunks found for document {DOCUMENT_ID}")

print(f"Chunks loaded: {len(texts)}")


def benchmark(name, embedding_function):
    # Warm-up
    for _ in range(WARMUP_RUNS):
        embedding_function(texts)

    durations = []

    memory_before = process.memory_info().rss / (1024 ** 2)

    for _ in range(RUNS):
        start = time.perf_counter()
        embedding_function(texts)
        durations.append(time.perf_counter() - start)

    memory_after = process.memory_info().rss / (1024 ** 2)

    print(f"\n========== {name} ==========")
    print(f"Average time: {statistics.mean(durations):.4f} seconds")
    print(f"Median time: {statistics.median(durations):.4f} seconds")
    print(f"Minimum time: {min(durations):.4f} seconds")
    print(f"Memory before: {memory_before:.2f} MB")
    print(f"Memory after: {memory_after:.2f} MB")
    print(f"Memory difference: {memory_after - memory_before:.2f} MB")


print("\nLoading Sentence Transformers model...")
model = get_model()

benchmark(
    "SENTENCE TRANSFORMERS",
    lambda batch: model.encode(
        batch,
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
        show_progress_bar=False,
    ),
)

print("\nBenchmarking ONNX...")
benchmark(
    "ONNX RUNTIME",
    lambda batch: generate_embeddings(batch),
)
