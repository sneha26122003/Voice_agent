import chromadb
from chromadb.utils import embedding_functions
from typing import Optional
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../"))
from config.settings import CHROMA_PERSIST_DIR, GEMINI_API_KEY

class ChromaMemory:
    """
    Knowledge memory / RAG — semantic search over past interactions,
    user documents, learned facts. Uses sentence embeddings.
    """

    def __init__(self):
        self._client = None
        self._collection = None

    async def connect(self):
        os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
        self._client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)

        embedding_fn = embedding_functions.DefaultEmbeddingFunction()

        self._collection = self._client.get_or_create_collection(
            name="voice_agent_memory",
            embedding_function=embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )
        print(f"[ChromaDB] Connected — {self._collection.count()} documents loaded")

    async def add_document(self, doc_id: str, text: str,
                           metadata: dict = None) -> bool:
        try:
            self._collection.upsert(
                ids=[doc_id],
                documents=[text],
                metadatas=[metadata or {}]
            )
            return True
        except Exception as e:
            print(f"[ChromaDB] Add error: {e}")
            return False

    async def search(self, query: str, n_results: int = 5) -> list[dict]:
        try:
            count = self._collection.count()
            if count == 0:
                return []
            results = self._collection.query(
                query_texts=[query],
                n_results=min(n_results, count)
            )
            output = []
            for i, doc in enumerate(results["documents"][0]):
                output.append({
                    "id": results["ids"][0][i],
                    "text": doc,
                    "distance": results["distances"][0][i],
                    "metadata": results["metadatas"][0][i],
                })
            return output
        except Exception as e:
            print(f"[ChromaDB] Search error: {e}")
            return []

    async def delete_document(self, doc_id: str) -> bool:
        try:
            self._collection.delete(ids=[doc_id])
            return True
        except Exception as e:
            return False

    async def add_interaction(self, command: str, response: str,
                              session_id: str = "default"):
        """Store a voice interaction for future RAG retrieval."""
        import hashlib
        doc_id = hashlib.md5(f"{session_id}:{command}".encode()).hexdigest()
        text = f"User command: {command}\nAgent response: {response}"
        await self.add_document(
            doc_id=doc_id,
            text=text,
            metadata={"session_id": session_id, "type": "interaction"}
        )

    async def get_relevant_context(self, query: str, n: int = 3) -> str:
        """Get semantically relevant past interactions for context injection."""
        results = await self.search(query, n_results=n)
        if not results:
            return ""
        parts = [r["text"] for r in results if r["distance"] < 0.8]
        return "\n---\n".join(parts)

    def count(self) -> int:
        try:
            return self._collection.count()
        except:
            return 0