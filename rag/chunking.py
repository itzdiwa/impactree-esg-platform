
import re


def chunk_text(
    text: str,
    metadata: dict | None = None,
    chunk_size: int = 900,
    overlap: int = 150,
) -> list[dict]:

    if not isinstance(text, str) or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size")

    # Normalize line indentation and whitespace.
    text = "\n".join(
        line.strip() for line in text.replace("\r\n", "\n").splitlines()
    )

    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    chunks = []
    start = 0
    chunk_index = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        if end < len(text):
            # Prefer paragraph or sentence boundaries.
            boundaries = [
                text.rfind("\n\n", start, end),
                text.rfind(". ", start, end),
                text.rfind("\n", start, end),
                text.rfind(" ", start, end),
            ]

            boundary = max(boundaries)

            if boundary > start + chunk_size // 2:
                end = boundary + 1

        chunk = text[start:end].strip()

        if chunk:
            chunk_metadata = dict(metadata or {})
            chunk_metadata["chunk_index"] = chunk_index
            chunk_metadata["start_character"] = start
            chunk_metadata["end_character"] = end

            chunks.append({
                "chunk_id": f"chunk_{chunk_index}",
                "text": chunk,
                "metadata": chunk_metadata,
            })

            chunk_index += 1

        if end >= len(text):
            break

        # Retain overlap, but move forward to a word boundary.
        next_start = max(start + 1, end - overlap)

        while (
            next_start < len(text)
            and next_start > 0
            and not text[next_start - 1].isspace()
            and not text[next_start].isspace()
        ):
            next_start += 1

        start = next_start

    return chunks
