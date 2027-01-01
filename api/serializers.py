import os
from rest_framework import serializers
from .models import Document, User
from django.contrib.auth.password_validation import validate_password

class DocumentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Document

        fields = '__all__'

        read_only_fields = (
            'id',
            'owner',
            'status',
            'created_at',
            'updated_at',
            'extracted_text',
            'summary',
            'summary_status',
            'summary_error',
        )

    def validate_file(self, value):

        allowed_extensions = ['.pdf', '.txt', '.docx']
        extension = os.path.splitext(value.name)[1].lower()

        if extension not in allowed_extensions:
            raise serializers.ValidationError(
                "Unsupported file type. Upload PDF, TXT or DOCX."
            )

        max_size = 10 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError(
                "File size cannot exceed 10 MB."
            )

        return value

    def validate_title(self, value):
        request = self.context.get('request')

        if request and Document.objects.filter(
            owner=request.user,
            title=value
        ).exists():
            raise serializers.ValidationError(
                "You already have a document with this title."
            )

        return value

class AskDocumentSerializer(serializers.Serializer):
    question = serializers.CharField(
        required=True,
        max_length=2000
    )

    top_k = serializers.IntegerField(
        required=False,
        default=3,
        min_value=1,
        max_value=10
    )


class RAGResponseSerializer(serializers.Serializer):
    answer = serializers.CharField()

    sources = serializers.ListField(
        child=serializers.DictField()
    )

class RegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )

    class Meta:
        model = User

        fields = (
            "username",
            "email",
            "password"
        )

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user