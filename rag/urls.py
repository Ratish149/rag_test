from django.urls import path

from .views import chat_pdf, kb_status, upload_pdf

urlpatterns = [
    path("upload/", upload_pdf, name="upload_pdf"),
    path("chat/", chat_pdf, name="chat_pdf"),
    path("status/<str:name>/", kb_status, name="kb_status"),
]
