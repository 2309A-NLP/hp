from __future__ import annotations


class LightRAGRetriever:
    def search(self, query: str, graph_payload: dict, top_k: int = 5) -> dict:
        entities = graph_payload.get("entities", [])
        relations = graph_payload.get("relations", [])
        query_terms = set(query.lower().split())
        entity_hits = [entity for entity in entities if query_terms.intersection(set(entity["name"].lower().split()))]
        topic_hits = [relation for relation in relations if query_terms.intersection(set(relation["predicate"].lower().split()))]
        return {
            "entity_hits": entity_hits[:top_k],
            "topic_hits": topic_hits[:top_k],
        }
