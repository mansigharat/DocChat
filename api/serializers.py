from rest_framework import serializers
from .models import Document,User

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
        )

    def validate_file(self, value):
        max_size = 5 * 1024 * 1024  # 10 MB

        if value.size > max_size:
            raise serializers.ValidationError(
                "File size cannot exceed 10 MB."
            )

        return value

class RegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = User

        fields = (
            "username",
            "email",
            "password"
        )

        extra_kwargs = {
        "password": {"write_only": True}
        }

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user
