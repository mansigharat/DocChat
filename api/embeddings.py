import numpy as np

REPO = "sentence-transformers/all-MiniLM-L6-v2"
_model = None
_onnx = None
_chunk_tokenizer = None


def get_model():
    
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(REPO)
    return _model


def _get_onnx():
    global _onnx
    if _onnx is None:
        import onnxruntime as ort
        from huggingface_hub import hf_hub_download
        from tokenizers import Tokenizer

        tokenizer = Tokenizer.from_file(hf_hub_download(REPO, "tokenizer.json"))
        tokenizer.enable_truncation(max_length=256)
        tokenizer.enable_padding(pad_id=0, pad_token="[PAD]")
        session = ort.InferenceSession(
            hf_hub_download(REPO, "onnx/model.onnx"),
            providers=["CPUExecutionProvider"],
        )
        _onnx = (tokenizer, session)
    return _onnx


def generate_embeddings(texts):
    single = isinstance(texts, str)
    texts = [texts] if single else list(texts)
    tokenizer, session = _get_onnx()
    names = {i.name for i in session.get_inputs()}
    results = []

    for start in range(0, len(texts), 16):
        batch = tokenizer.encode_batch(texts[start:start + 16])
        mask = np.array([e.attention_mask for e in batch], dtype=np.int64)
        inputs = {
            "input_ids": np.array([e.ids for e in batch], dtype=np.int64),
            "attention_mask": mask,
            "token_type_ids": np.array([e.type_ids for e in batch], dtype=np.int64),
        }
        hidden = session.run(None, {k: v for k, v in inputs.items() if k in names})[0]
        weights = mask[..., None].astype(np.float32)
        pooled = (hidden * weights).sum(axis=1) / weights.sum(axis=1)
        pooled /= np.linalg.norm(pooled, axis=1, keepdims=True)
        results.extend(pooled.tolist())

    return results[0] if single else results

def get_tokenizer():
    """Tokenizer for chunking: no truncation or padding."""
    global _chunk_tokenizer
    if _chunk_tokenizer is None:
        from huggingface_hub import hf_hub_download
        from tokenizers import Tokenizer

        tokenizer = Tokenizer.from_file(hf_hub_download(REPO, "tokenizer.json"))
        tokenizer.no_truncation()  # the file may enable it by default
        tokenizer.no_padding()
        _chunk_tokenizer = tokenizer
    return _chunk_tokenizer