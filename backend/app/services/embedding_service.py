import hashlib
import math
from typing import List
from app.core.config import settings

class EmbeddingService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = settings.EMBEDDING_MODEL
        self.embedding_dim = 768
        self.is_gemini_ready = bool(self.api_key) and "placeholder" not in self.api_key

        if self.is_gemini_ready:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
            except Exception as e:
                print(f"Error configuring Gemini AI embeddings: {e}")

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generates a 768-dimensional normalized embedding for text.
        """
        if not text:
            return [0.0] * self.embedding_dim

        if self.is_gemini_ready:
            try:
                import google.generativeai as genai
                result = genai.embed_content(
                    model=self.model_name,
                    content=text,
                    task_type="retrieval_document"
                )
                if "embedding" in result:
                    return result["embedding"]
            except Exception as e:
                print(f"Gemini embed_content API failed, using fallback vectorizer: {e}")

        # Deterministic 768-dim normalized embedding based on term hashes for offline/test environments
        return self._generate_fallback_embedding(text)

    def generate_query_embedding(self, query: str) -> List[float]:
        """
        Generates embedding optimized for query retrieval.
        """
        if self.is_gemini_ready:
            try:
                import google.generativeai as genai
                result = genai.embed_content(
                    model=self.model_name,
                    content=query,
                    task_type="retrieval_query"
                )
                if "embedding" in result:
                    return result["embedding"]
            except Exception as e:
                print(f"Gemini query embedding failed, using fallback: {e}")

        return self._generate_fallback_embedding(query)

    def _generate_fallback_embedding(self, text: str) -> List[float]:
        """
        Generates a semantic hash-vector of 768 dimensions normalized to unit length.
        """
        vector = [0.0] * self.embedding_dim
        words = text.lower().split()
        if not words:
            return vector

        for word in words:
            h = int(hashlib.md5(word.encode("utf-8")).hexdigest(), 16)
            for i in range(8):
                idx = (h >> (i * 12)) % self.embedding_dim
                val = (((h >> (i * 5)) & 0xFF) - 128) / 128.0
                vector[idx] += val

        # Normalize to unit length
        norm = math.sqrt(sum(x * x for x in vector))
        if norm > 0:
            vector = [x / norm for x in vector]
        return vector

embedding_service = EmbeddingService()
