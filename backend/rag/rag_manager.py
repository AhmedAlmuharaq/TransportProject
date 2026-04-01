from __future__ import annotations

import logging
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from backend.config import settings

logger = logging.getLogger(__name__)

SEED_DOCUMENTS = [
    ("doc-001", "Traffic congestion increases CO2 emissions by up to 40% due to idling vehicles."),
    ("doc-002", "Electric buses reduce urban emissions by 50-70% compared to diesel alternatives."),
    ("doc-003", "Real-time route optimization can cut average journey time by 15-25%."),
    ("doc-004", "Cold chain integrity failures cost the pharmaceutical industry $35B annually."),
    ("doc-005", "Last-mile delivery accounts for 53% of total shipping costs."),
    ("doc-006", "Predictive maintenance reduces vehicle downtime by up to 30%."),
    ("doc-007", "Green corridors with synchronized traffic lights reduce fuel consumption by 12%."),
    ("doc-008", "Crowd density monitoring at transit hubs improves passenger flow by 20%."),
    ("doc-009", "Supply chain disruptions in Europe average 2.5 days resolution time."),
    ("doc-010", "Solar-powered charging depots can offset 60% of electric fleet energy needs."),
]


class RAGManager:
    def __init__(self) -> None:
        persist_path = Path(settings.chroma_persist_path)
        persist_path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(persist_path))
        self.collection = self.client.get_or_create_collection(
            "transport_knowledge",
            metadata={"hnsw:space": "cosine"},
        )
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")
        self._seed()

    def _seed(self) -> None:
        existing = self.collection.get(ids=[d[0] for d in SEED_DOCUMENTS])
        existing_ids = set(existing.get("ids", []))
        to_add = [(id_, text) for id_, text in SEED_DOCUMENTS if id_ not in existing_ids]
        if to_add:
            ids, docs = zip(*to_add)
            embeddings = self.encoder.encode(list(docs)).tolist()
            self.collection.add(documents=list(docs), embeddings=embeddings, ids=list(ids))
            logger.info("Seeded %d documents into RAG", len(to_add))

    def ingest(self, documents: list[str], ids: list[str]) -> None:
        embeddings = self.encoder.encode(documents).tolist()
        self.collection.upsert(documents=documents, embeddings=embeddings, ids=ids)

    def query(self, text: str, n_results: int = 5) -> list[str]:
        embedding = self.encoder.encode([text]).tolist()
        results = self.collection.query(query_embeddings=embedding, n_results=n_results)
        return results["documents"][0] if results.get("documents") else []


rag_manager = RAGManager()
