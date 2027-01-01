from rest_framework.test import APITestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from unittest import TestCase
from unittest.mock import patch, MagicMock
from .models import User, Document


class DocumentAPITests(APITestCase):

    def setUp(self):
        self.user_a = User.objects.create_user(
            username='user_a',
            password='test12345'
        )

        self.user_b = User.objects.create_user(
            username='user_b',
            password='test12345'
        )

        self.document_a = Document.objects.create(
            title='User A Document',
            owner=self.user_a,
            file=SimpleUploadedFile(
                'user_a.pdf',
                b'Test PDF content',
                content_type='application/pdf'
            )
        )

        self.document_b = Document.objects.create(
            title='User B Document',
            owner=self.user_b,
            file=SimpleUploadedFile(
                'user_b.pdf',
                b'Test PDF content',
                content_type='application/pdf'
            )
        )

    def test_unauthenticated_user_cannot_access_documents(self):
        response = self.client.get('/api/documents/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_user_can_only_see_own_documents(self):
        self.client.force_authenticate(user=self.user_a)

        response = self.client.get('/api/documents/')

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        returned_ids = [document['id'] for document in response.data]

        self.assertIn(self.document_a.id, returned_ids)
        self.assertNotIn(self.document_b.id, returned_ids)

    def test_create_document_assigns_logged_in_user_as_owner(self):
        self.client.force_authenticate(user=self.user_a)

        file = SimpleUploadedFile(
            'new_document.pdf',
            b'Test PDF content',
            content_type='application/pdf'
        )

        response = self.client.post(
            '/api/documents/',
            {
                'title': 'New User A Document',
                'file': file
            },
            format='multipart'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            response.data['owner'],
            self.user_a.id
        )

    def test_user_cannot_access_another_users_document(self):
        self.client.force_authenticate(user=self.user_a)

        response = self.client.get(
            f'/api/documents/{self.document_b.id}/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_user_can_update_own_document(self):
        self.client.force_authenticate(user=self.user_a)
        data = {
            'title': 'Updated User A Document'
        }
        response = self.client.patch(
    f'/api/documents/{self.document_a.id}/',
    data
)
        self.assertEqual(
    response.status_code,
    status.HTTP_200_OK
)

    def test_user_cannot_update_another_users_document(self):
        self.client.force_authenticate(user=self.user_a)

        response = self.client.patch(
            f'/api/documents/{self.document_b.id}/',
            {'title': 'Hacked Document'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
    def test_user_can_delete_own_document(self):
        self.client.force_authenticate(user=self.user_a)

        response = self.client.delete(
            f'/api/documents/{self.document_a.id}/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Document.objects.filter(id=self.document_a.id).exists()
        )

    def test_user_cannot_delete_another_users_document(self):
        self.client.force_authenticate(user=self.user_a)

        response = self.client.delete(
            f'/api/documents/{self.document_b.id}/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.assertTrue(
            Document.objects.filter(id=self.document_b.id).exists()
        )

class IngestionUnitTests(TestCase):

    def test_empty_document_raises_error(self):
        from .ingestion import ingest_document

        with self.assertRaises(ValueError):
            ingest_document(
                document=MagicMock(),
                page_texts=["   "]
            )

    @patch("api.ingestion.chunk_text")
    @patch("api.ingestion.generate_embeddings")
    def test_mismatched_embeddings_raise_error(
        self, mock_embeddings, mock_chunk_text
    ):
        from .ingestion import ingest_document

        mock_chunk_text.return_value = ["chunk 1", "chunk 2"]
        mock_embeddings.return_value = [[0.1] * 384]

        with self.assertRaises(ValueError):
            ingest_document(
                document=MagicMock(),
                page_texts=["Some document text"]
            )

    @patch("api.ingestion.Chunk")
    @patch("api.ingestion.transaction.atomic")
    @patch("api.ingestion.generate_embeddings")
    @patch("api.ingestion.chunk_text")
    def test_valid_chunks_are_inserted(
        self, mock_chunk_text, mock_embeddings,
        mock_atomic, mock_chunk
    ):
        from .ingestion import ingest_document

        mock_chunk_text.return_value = ["chunk 1", "chunk 2"]
        mock_embeddings.return_value = [
            [0.1] * 384,
            [0.2] * 384
        ]

        document = MagicMock()

        result = ingest_document(
            document=document,
            page_texts=["Some document text"]
        )

        self.assertEqual(result, 2)

        mock_chunk.objects.filter.assert_called_once_with(
            document=document
        )
        mock_chunk.objects.filter.return_value.delete.assert_called_once()
        mock_chunk.objects.bulk_create.assert_called_once()
        mock_atomic.assert_called_once()
        