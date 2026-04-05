# rag/tasks.py
import traceback

from rag_test.celery import app

from .models import KnowledgeBase
from .services.ingest import ingest_pdf


@app.task(name="rag.tasks.ingest_pdf_task", bind=True, max_retries=0)
def ingest_pdf_task(self, kb_id):
    print(f"Task started for KB id={kb_id}", flush=True)
    try:
        kb = KnowledgeBase.objects.get(id=kb_id)
        kb.status = "processing"
        kb.save(update_fields=["status"])
        ingest_pdf(kb)
        print(f"Task finished for KB id={kb_id}", flush=True)
    except Exception as exc:
        error_msg = traceback.format_exc()
        print(f"Task FAILED for KB id={kb_id}:\n{error_msg}", flush=True)
        try:
            kb = KnowledgeBase.objects.get(id=kb_id)
            kb.status = "error"
            kb.error_message = str(exc)
            kb.save(update_fields=["status", "error_message"])
        except Exception:
            pass
        raise self.retry(exc=exc, countdown=0)
