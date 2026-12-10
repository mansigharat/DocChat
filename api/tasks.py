from celery import shared_task # Makes function a Celery task
from pypdf import PdfReader
from django.core.exceptions import ObjectDoesNotExist

from .models import Document


@shared_task
def process_document(document_id):

    try:
        document = Document.objects.get(id=document_id)

        document.status = Document.Status.PROCESSING
        document.save(update_fields=['status'])

        reader = PdfReader(document.file.path)

        extracted_text = ""

        for page in reader.pages:
            extracted_text += page.extract_text() or ""

        document.extracted_text = extracted_text
        document.status = Document.Status.READY

        document.save(
            update_fields=['extracted_text', 'status', 'updated_at']
        )

        return f"Document {document_id} processed successfully."

    except Document.DoesNotExist:
        return f"Document {document_id} does not exist."

    except Exception as e:
        Document.objects.filter(id=document_id).update(
            status=Document.Status.FAILED
        )
        raise e
