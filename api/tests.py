
from rest_framework.test import APITestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status

from .models import User, Document


class DocumentAPITests(APITestCase):

    def setUp(self):
        # Create User A
        self.user_a = User.objects.create_user(
            username='user_a',
            password='test12345'
        )

        # Create User B
        self.user_b = User.objects.create_user(
            username='user_b',
            password='test12345'
        )

        # Create a document for User A
        self.document_a = Document.objects.create(
            title='User A Document',
            owner=self.user_a,
            file=SimpleUploadedFile(
                'user_a.pdf',
                b'Test PDF content',
                content_type='application/pdf'
            )
        )

        # Create a document for User B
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
        # Authenticate as User A
        self.client.force_authenticate(user=self.user_a)

        # Create a fake uploaded file
        file = SimpleUploadedFile(
            'new_document.pdf',
            b'Test PDF content',
            content_type='application/pdf'
        )

        # Send POST request
        response = self.client.post(
            '/api/documents/',
            {
                'title': 'New User A Document',
                'file': file
            },
            format='multipart'
        )

        # Check response status
        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        # Check document owner
        self.assertEqual(
            response.data['owner'],
            self.user_a.id
        )
