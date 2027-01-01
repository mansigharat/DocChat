from api.embeddings import get_tokenizer

def chunk_text(text, chunk_size=200, overlap=30):

    if not text:
        return []

    tokenizer = get_tokenizer()

    encoding = tokenizer.encode(text, add_special_tokens=False)

    offsets = encoding.offsets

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