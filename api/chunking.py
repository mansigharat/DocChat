from api.embeddings import get_model

def chunk_text(text, chunk_size=200, overlap=30):

    if not text:
        return []

    model = get_model()

    encoding = model.tokenizer(
        text,
        add_special_tokens=False,
        return_offsets_mapping=True
    )

    offsets = encoding["offset_mapping"]

    chunks = []
    start = 0

    while start < len(offsets):

        end = min(start + chunk_size, len(offsets))

        char_start = offsets[start][0]
        char_end = offsets[end - 1][1]

        chunk = text[char_start:char_end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks
