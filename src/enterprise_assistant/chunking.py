from dataclasses import dataclass


@dataclass
class Chunk:
    text: str
    chunk_index: int


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list[Chunk]:
    """Split on paragraphs first, then fall back to character windows."""
    paragraphs = [part.strip() for part in text.replace("\r\n", "\n").split("\n\n") if part.strip()]
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        if current and len(current) + len(paragraph) + 2 > chunk_size:
            chunks.append(current)
            current = ""
        if len(paragraph) <= chunk_size:
            if current:
                current += "\n\n" + paragraph
            else:
                current = paragraph
        else:
            if current:
                chunks.append(current)
                current = ""
            start = 0
            while start < len(paragraph):
                end = min(start + chunk_size, len(paragraph))
                chunks.append(paragraph[start:end].strip())
                if end == len(paragraph):
                    break
                start = max(0, end - overlap)

    if current:
        chunks.append(current)

    overlap_chunks: list[str] = []
    for index, chunk in enumerate(chunks):
        if index == 0:
            overlap_chunks.append(chunk)
        else:
            overlap_text = overlap_chunks[-1][-overlap:].strip()
            overlap_chunks.append((overlap_text + "\n" + chunk).strip())

    return [Chunk(text=chunk, chunk_index=index) for index, chunk in enumerate(overlap_chunks)]
