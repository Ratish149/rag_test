from django.contrib import admin

from .models import DocumentChunk, KnowledgeBase

admin.site.register(KnowledgeBase)
admin.site.register(DocumentChunk)
