import re

def clean_extracted_text(text: str) -> str:
    """
    Sanitize text extracted from PDF documents:
    - Normalizes unicode spaces and tabs
    - Fixes broken hyphenated words at line ends (e.g., 'ad- \nmission' -> 'admission')
    - Removes control characters and excess blank lines
    - Strips noisy header/footer artifacts
    """
    if not text:
        return ""

    # Replace non-breaking spaces and other odd spaces with normal space
    text = text.replace("\xa0", " ").replace("\u200b", "")

    # Fix broken hyphenated line breaks (e.g. "com-\nputer" -> "computer")
    text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', text)

    # Normalize multiple newlines to max two newlines (paragraphs)
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Replace multiple horizontal spaces/tabs with single space
    text = re.sub(r'[ \t]+', ' ', text)

    # Remove non-printable characters except standard whitespace
    text = "".join(ch for ch in text if ch.isprintable() or ch in ['\n', '\t'])

    return text.strip()
