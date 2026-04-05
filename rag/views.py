from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from .models import KnowledgeBase
from .serializers import ChatSerializer, PDFUploadSerializer
from .services.llm import answer_question
from .services.retrieval import search_chunks
from .tasks import ingest_pdf_task


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def upload_pdf(request):
    serializer = PDFUploadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    name = serializer.validated_data["name"]
    pdf = serializer.validated_data["pdf"]

    if KnowledgeBase.objects.filter(name=name).exists():
        return Response(
            {"error": "A knowledge base with this name already exists."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    kb = KnowledgeBase.objects.create(
        name=name,
        pdf_file=pdf,
        status="processing",
    )

    print("About to queue task", kb.id)
    result = ingest_pdf_task.delay(kb.id)
    print("Queued task id:", result.id)

    return Response(
        {
            "message": "PDF uploaded successfully. Ingestion started in background.",
            "kb_id": kb.id,
            "name": kb.name,
            "status": kb.status,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@parser_classes([JSONParser])
def chat_pdf(request):
    serializer = ChatSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    name = serializer.validated_data["name"]
    question = serializer.validated_data["question"]

    kb = get_object_or_404(KnowledgeBase, name=name)

    if kb.status != "ready":
        return Response(
            {
                "error": "Knowledge base is not ready yet.",
                "status": kb.status,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    chunks = search_chunks(kb, question, top_k=5)

    context = "\n\n".join(
        f"[Page {chunk.page_number}] {chunk.text}" for chunk in chunks
    )

    answer = answer_question(context, question)

    return Response(
        {
            "name": name,
            "question": question,
            "answer": answer,
            "sources": [
                {
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.text,
                }
                for chunk in chunks
            ],
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
def kb_status(request, name):
    kb = get_object_or_404(KnowledgeBase, name=name)
    return Response({
        "name": kb.name,
        "status": kb.status,
        "error_message": kb.error_message,
        "created_at": kb.created_at,
    })
