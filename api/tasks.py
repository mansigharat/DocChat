from celery import shared_task
from pypdf import PdfReader
import logging
from django.core.exceptions import ObjectDoesNotExist
from .models import Document
from .llm_service import summarize_document
from api.ingestion import ingest_document
from pathlib import Path
from docx import Document as DocxDocument
import threading
import time
from celery.signals import worker_ready
from django.db import close_old_connections
from django.utils import timezone
from api.models import Chunk
from .models import WorkerHeartbeat


def extract_document_text(file):
    extension = Path(file.name).suffix.lower()

    with file.open("rb") as file_obj:

        if extension == ".pdf":
            reader = PdfReader(file_obj)

            page_texts = [
                page.extract_text() or ""
                for page in reader.pages
            ]

        elif extension == ".txt":
            content = file_obj.read().decode("utf-8-sig")
            page_texts = [content]

        elif extension == ".docx":
            doc = DocxDocument(file_obj)

            content_parts = []

            # Extract paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content_parts.append(paragraph.text)

            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = [
                        cell.text.strip()
                        for cell in row.cells
                        if cell.text.strip()
                    ]

                    if row_text:
                        content_parts.append(" | ".join(row_text))

            page_texts = ["\n".join(content_parts)]

        else:
            raise ValueError("Unsupported document format.")

    if not any(text.strip() for text in page_texts):
        raise ValueError("Document contains no extractable text.")

    return page_texts



@shared_task(
    bind=True,
    autoretry_for=(Exception,), 
    retry_backoff=True,
    retry_kwargs={'max_retries': 3}
)
def process_document(self, document_id):
    try:
        document = Document.objects.get(id=document_id)
        document.status = Document.Status.PROCESSING
        document.save(update_fields=['status'])

        page_texts = extract_document_text(document.file)

        extracted_text = "\n".join(page_texts)

        document.extracted_text = extracted_text
        document.save(update_fields=['extracted_text', 'updated_at'])

        total_chunks = ingest_document(document, page_texts)

        document.status = Document.Status.READY
        document.save(update_fields=['status', 'updated_at'])

        return f"Document {document_id} processed successfully. Created {total_chunks} chunks."

    except Document.DoesNotExist:
        return f"Document {document_id} does not exist."

    except Exception as e:
        Document.objects.filter(id=document_id).update(
            status=Document.Status.FAILED
        )
        
        Chunk.objects.filter(document_id=document_id).delete()

        raise 

@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={'max_retries': 3}
)
def summarize_document_task(self, document_id):
    try:
        document = Document.objects.get(id=document_id)
    except Document.DoesNotExist:
        return f"Document {document_id} does not exist."

    try:
        text = document.extracted_text

        if not text or not text.strip():
            raise ValueError("Document text is empty")

        document.summary_status = "processing"
        document.summary_error = ""
        document.save(update_fields=["summary_status", "summary_error"])

        result = summarize_document(text)

        document.summary = result.model_dump()
        document.summary_status = "completed"
        document.summary_error = ""
        document.save(
            update_fields=["summary", "summary_status", "summary_error"]
        )

        return "Summary generated successfully"

    except Exception as e:
        document.summary_status = "failed"
        document.summary_error = str(e)
        document.save(update_fields=["summary_status", "summary_error"])

        raise RuntimeError(f"Summarization failed: {e}") from e

logger = logging.getLogger(__name__)

def _beat():
    while True:
        try:
            close_old_connections()

            WorkerHeartbeat.objects.update_or_create(
                pk=1,
                defaults={"last_seen": timezone.now()}
            )

        except Exception:
            logger.exception("Heartbeat failed")

        finally:
            close_old_connections()

        time.sleep(30)


@worker_ready.connect
def start_heartbeat(**kwargs):
    threading.Thread(target=_beat, daemon=True).start()