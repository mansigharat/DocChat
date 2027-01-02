from django.db import transaction
from .permissions import NotDemoUser
from rest_framework import generics, status
import logging
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Document
from .serializers import DocumentSerializer, RegistrationSerializer, AskDocumentSerializer,RAGResponseSerializer
from .tasks import process_document, summarize_document_task
from .rag import ask_document
from datetime import timedelta
from django.utils import timezone
from rest_framework.exceptions import APIException
from .models import WorkerHeartbeat
from rest_framework.views import APIView

logger = logging.getLogger(__name__)

class DocumentListView(generics.ListCreateAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated, NotDemoUser]
    parser_classes = [MultiPartParser, FormParser]

    filterset_fields = {
        'title': ['exact', 'contains', 'icontains', 'startswith'],
        'status': ['exact'],
    }
    search_fields = ['title']
    ordering_fields = ['title', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        document = serializer.save(owner=self.request.user)

        transaction.on_commit(
            lambda: process_document.delay(document.id)
        )
    
    def create(self, request, *args, **kwargs):
        if not worker_online():
            raise WorkerOffline()
        return super().create(request, *args, **kwargs)


class DocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated, NotDemoUser]

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user)


class SummarizeDocumentView(generics.GenericAPIView):
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated, NotDemoUser]

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user)

    def get(self, request, *args, **kwargs):
        document = self.get_object()
        if document.status != Document.Status.READY:
            return Response(
        {"message": "Document is not ready for summarization."},
        status=status.HTTP_409_CONFLICT
    )

        return Response({
            "summary": document.summary,
            "summary_status": document.summary_status,
            "summary_error": document.summary_error
        })

    def post(self, request, *args, **kwargs):
        document = self.get_object()

        if document.summary_status == Document.SummaryStatus.PROCESSING:
            return Response(
                {"message": "Summarization is already in progress."},
                status=status.HTTP_409_CONFLICT
            )

        document.summary_status = Document.SummaryStatus.PROCESSING
        document.summary_error = ""

        document.save(
            update_fields=["summary_status", "summary_error"]
        )

        transaction.on_commit(
            lambda: summarize_document_task.delay(document.id)
        )

        return Response(
            {"message": "Summarization started successfully."},
            status=status.HTTP_202_ACCEPTED
        )


class RegistrationView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]



class AskDocumentView(generics.GenericAPIView):
    serializer_class = AskDocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(owner=self.request.user)

    def post(self, request, *args, **kwargs):
        document = self.get_object()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if document.status != Document.Status.READY:
            return Response(
                {"error": "Document is not ready for questions."},
                status=status.HTTP_409_CONFLICT
            )

        try:
            result = ask_document(
                question=serializer.validated_data["question"],
                document=document,
                top_k=serializer.validated_data["top_k"],
                user=request.user
            )

            response_serializer = RAGResponseSerializer(data=result)
            response_serializer.is_valid(raise_exception=True)

            data = dict(response_serializer.validated_data)

            if "do not contain this information" in data.get("answer", "").lower():
                data["sources"] = []

            return Response(data, status=status.HTTP_200_OK)

        except Exception:
            logger.exception("Failed to generate answer for document %s", document.id)

            return Response(
                {"error": "Unable to generate an answer. Please try again."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

def worker_online():
    limit = timezone.now() - timedelta(seconds=90)
    return WorkerHeartbeat.objects.filter(last_seen__gte=limit).exists()


class WorkerOffline(APIException):
    status_code = 503
    default_detail = (
        "Uploads are offline on this free demo. "
        "You can still chat with processed documents."
    )


class WorkerStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"online": worker_online()})
    