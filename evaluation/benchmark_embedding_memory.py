import os
import sys
import json
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PYTHON = sys.executable

WORKER_CODE = r"""
import os
import sys
import time
import json
import psutil

BASE_DIR = os.getcwd()
sys.path.insert(0, BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from api.models import Chunk
from api.embeddings import get_model, generate_embeddings

process = psutil.Process(os.getpid())

DOCUMENT_ID = 22
BATCH_SIZE = 16

texts = list(
    Chunk.objects.filter(document_id=DOCUMENT_ID)
    .order_by("chunk_index")
    .values_list("content", flat=True)
)

if not texts:
    raise ValueError("No chunks found.")

implementation = sys.argv[1]

# Measure memory before model loading.
memory_before = process.memory_info().rss / (1024 ** 2)

# Measure model loading time.
start = time.perf_counter()

if implementation == "sentence_transformers":
    model = get_model()

elif implementation == "onnx":
    from api.embeddings import _get_onnx
    _get_onnx()

else:
    raise ValueError("Unknown implementation.")

load_time = time.perf_counter() - start

memory_after_load = process.memory_info().rss / (1024 ** 2)

# Warm-up inference.
if implementation == "sentence_transformers":
    model.encode(
        texts[:BATCH_SIZE],
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
else:
    generate_embeddings(texts[:BATCH_SIZE])

# Measure inference time.
start = time.perf_counter()

if implementation == "sentence_transformers":
    model.encode(
        texts,
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
else:
    generate_embeddings(texts)

inference_time = time.perf_counter() - start

memory_after_inference = process.memory_info().rss / (1024 ** 2)

print(json.dumps({
    "implementation": implementation,
    "chunks": len(texts),
    "memory_before_mb": memory_before,
    "memory_after_load_mb": memory_after_load,
    "memory_after_inference_mb": memory_after_inference,
    "model_load_seconds": load_time,
    "inference_seconds": inference_time,
}))
"""


def run_worker(implementation):
    result = subprocess.run(
        [PYTHON, "-c", WORKER_CODE, implementation],
        capture_output=True,
        text=True,
        cwd=BASE_DIR,
        env=os.environ.copy(),
    )

    if result.returncode != 0:
        print(f"\n{implementation} failed:")
        print(result.stderr)
        return

    lines = result.stdout.strip().splitlines()
    data = json.loads(lines[-1])

    print(f"\n========== {implementation.upper()} ==========")
    print(f"Chunks: {data['chunks']}")
    print(f"Model load time: {data['model_load_seconds']:.4f} seconds")
    print(f"Inference time: {data['inference_seconds']:.4f} seconds")
    print(f"Memory before load: {data['memory_before_mb']:.2f} MB")
    print(f"Memory after load: {data['memory_after_load_mb']:.2f} MB")
    print(f"Memory after inference: {data['memory_after_inference_mb']:.2f} MB")


if __name__ == "__main__":
    run_worker("sentence_transformers")
    run_worker("onnx")
