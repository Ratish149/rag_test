from rag.models import DocumentChunk

from .chunking import chunk_text
from .embeddings import embed_texts
from .pdf_parser import extract_pdf_pages


def ingest_pdf(kb):
    # remove any old chunks for this KB
    DocumentChunk.objects.filter(kb=kb).delete()

    pages = extract_pdf_pages(kb.pdf_file.path)

    all_chunks = []
    chunk_meta = []

    for page in pages:
        page_chunks = chunk_text(page["text"])
        for idx, chunk in enumerate(page_chunks):
            all_chunks.append(chunk)
            chunk_meta.append({
                "page_number": page["page_number"],
                "chunk_index": idx,
            })

    if not all_chunks:
        raise ValueError("No extractable text found in the PDF.")

    embeddings = embed_texts(all_chunks)

    objs = []
    for i, (chunk, emb) in enumerate(zip(all_chunks, embeddings)):
        objs.append(
            DocumentChunk(
                kb=kb,
                chunk_index=i,
                page_number=chunk_meta[i]["page_number"],
                text=chunk,
                embedding=emb,
            )
        )

    DocumentChunk.objects.bulk_create(objs)

    kb.status = "ready"
    kb.error_message = ""
    kb.save(update_fields=["status", "error_message"])
