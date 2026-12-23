from celery import shared_task
from pypdf import PdfReader
from django.core.exceptions import ObjectDoesNotExist
from .models import Document
from .llm_service import summarize_document
from api.ingestion import ingest_document

@shared_task
def process_document(document_id):
    try:
        document = Document.objects.get(id=document_id)
        document.status = Document.Status.PROCESSING
        document.save(update_fields=['status'])

        reader = PdfReader(document.file.path)

        page_texts = []
        for page in reader.pages:
            page_texts.append(page.extract_text() or "")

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
        raise e


@shared_task
def summarize_document_task(document_id):

    document = Document.objects.get(id=document_id)

    try:
        text = document.extracted_text

        if not text or not text.strip():
            raise ValueError("Document text is empty")

        document.summary_status = "processing"
        document.summary_error = ""

        document.save(
            update_fields=["summary_status", "summary_error"]
        )

        result = summarize_document(text)

        document.summary = result.model_dump()
        document.summary_status = "completed"
        document.summary_error = ""

        document.save(
            update_fields=[
                "summary",
                "summary_status",
                "summary_error"
            ]
        )

        return "Summary generated successfully"

    except Exception as e:

        document.summary_status = "failed"
        document.summary_error = str(e)

        document.save(
            update_fields=["summary_status", "summary_error"]
        )

        raise RuntimeError(f"Summarization failed: {e}") from e
