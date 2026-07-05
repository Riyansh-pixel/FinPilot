from __future__ import annotations

import json
import math
import os
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List


class ProductRetriever:
    def __init__(self, products_path: str | None = None, chroma_path: str | None = None) -> None:
        self.products_path = Path(products_path or os.getenv("PRODUCTS_PATH", "../data/products.json"))
        self.chroma_path = chroma_path or os.getenv("CHROMA_PATH", "../vectorstore")
        self.products = self._load_products()
        self._try_seed_chroma()

    def _load_products(self) -> List[Dict[str, Any]]:
        with self.products_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _try_seed_chroma(self) -> None:
        try:
            import chromadb
        except Exception:
            return
        client = chromadb.PersistentClient(path=self.chroma_path)
        collection = client.get_or_create_collection("finpilot_products")
        existing = collection.count()
        if existing >= len(self.products):
            return
        ids = [str(index) for index, _ in enumerate(self.products)]
        docs = [self._product_text(product) for product in self.products]
        metadatas = [{key: ", ".join(value) if isinstance(value, list) else value for key, value in product.items()} for product in self.products]
        collection.upsert(ids=ids, documents=docs, metadatas=metadatas)

    def search(self, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        try:
            import chromadb
            client = chromadb.PersistentClient(path=self.chroma_path)
            collection = client.get_or_create_collection("finpilot_products")
            result = collection.query(query_texts=[query], n_results=limit)
            metadatas = result.get("metadatas", [[]])[0]
            if metadatas:
                return [dict(item) for item in metadatas]
        except Exception:
            pass
        return self._tfidf_search(query, limit)

    def _tfidf_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        query_terms = self._tokens(query)
        if not query_terms:
            return self.products[:limit]
        docs = [self._tokens(self._product_text(product)) for product in self.products]
        doc_freq = Counter(term for doc in docs for term in set(doc))
        scored = []
        for product, doc in zip(self.products, docs):
            tf = Counter(doc)
            score = 0.0
            for term in query_terms:
                if term in tf:
                    score += tf[term] * math.log((1 + len(docs)) / (1 + doc_freq[term])) + 1
            scored.append((score, product))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [product for score, product in scored[:limit] if score > 0] or self.products[:limit]

    @staticmethod
    def _tokens(text: str) -> List[str]:
        return [token.strip(".,:;()[]").lower() for token in text.split() if len(token.strip()) > 2]

    @staticmethod
    def _product_text(product: Dict[str, Any]) -> str:
        best_for = " ".join(product.get("best_for", []))
        return f"{product.get('name')} {product.get('category')} {product.get('description')} {best_for}"
