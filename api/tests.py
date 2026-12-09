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

    # Test 1: Unauthenticated access
    def test_unauthenticated_user_cannot_access_documents(self):
        response = self.client.get('/api/documents/')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # Test 2: User can only see their own documents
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

    # Test 3: Document creation assigns correct owner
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

    # Test 4: User cannot access another user's document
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