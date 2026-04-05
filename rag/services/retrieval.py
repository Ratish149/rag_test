from pgvector.django import CosineDistance

from rag.models import DocumentChunk

from .embeddings import embed_query


def search_chunks(kb, query, top_k=5):
    query_embedding = embed_query(query)

    return DocumentChunk.objects.filter(kb=kb).order_by(
        CosineDistance("embedding", query_embedding)
    )[:top_k]
