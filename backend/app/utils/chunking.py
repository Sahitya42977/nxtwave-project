from typing import List, Dict, Tuple, Any

def create_page_chunks(
    pages_text: List[Tuple[int, str]],
    chunk_size: int = 650,
    overlap: int = 120
) -> List[Dict[str, Any]]:
    """
    Split page-extracted texts into overlapping chunks while preserving page numbers.
    Returns a list of dicts:
    [
      {
        "chunk_index": 0,
        "page_number": 1,
        "content": "...",
        "metadata": {"length": ...}
      },
      ...
    ]
    """
    chunks: List[Dict[str, Any]] = []
    global_chunk_idx = 0

    for page_num, raw_text in pages_text:
        text = raw_text.strip()
        if not text:
            continue

        if len(text) <= chunk_size:
            chunks.append({
                "chunk_index": global_chunk_idx,
                "page_number": page_num,
                "content": text,
                "metadata": {"page": page_num, "char_count": len(text)}
            })
            global_chunk_idx += 1
            continue

        # Sliding window chunking
        start = 0
        while start < len(text):
            end = start + chunk_size
            
            # If not at the end, try to find a natural break (period, newline, question mark, semicolon)
            if end < len(text):
                break_point = -1
                for punct in ['\n\n', '. ', '.\n', '?\n', '!\n', '; ']:
                    pos = text.rfind(punct, start + int(chunk_size * 0.5), end)
                    if pos != -1:
                        break_point = pos + len(punct)
                        break
                if break_point != -1:
                    end = break_point

            chunk_str = text[start:end].strip()
            if chunk_str:
                chunks.append({
                    "chunk_index": global_chunk_idx,
                    "page_number": page_num,
                    "content": chunk_str,
                    "metadata": {"page": page_num, "char_count": len(chunk_str)}
                })
                global_chunk_idx += 1

            if end >= len(text):
                break

            # Slide window with overlap
            start = end - overlap if end - overlap > start else end

    return chunks
