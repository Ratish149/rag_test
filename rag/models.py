from django.db import models
from pgvector.django import VectorField


class KnowledgeBase(models.Model):
    STATUS_CHOICES = [
        ("processing", "Processing"),
        ("ready", "Ready"),
        ("error", "Error"),
    ]

    name = models.CharField(max_length=255, unique=True)
    pdf_file = models.FileField(upload_to="pdfs/")
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=50, choices=STATUS_CHOICES, default="processing"
    )
    error_message = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class DocumentChunk(models.Model):
    kb = models.ForeignKey(
        KnowledgeBase, on_delete=models.CASCADE, related_name="chunks"
    )
    chunk_index = models.IntegerField()
    page_number = models.IntegerField(null=True, blank=True)
    text = models.TextField()
    embedding = VectorField(dimensions=3072)

    def __str__(self):
        return f"{self.kb.name} - chunk {self.chunk_index}"
