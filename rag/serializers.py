from rest_framework import serializers


class PDFUploadSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    pdf = serializers.FileField()

    def validate_pdf(self, value):
        if not value.name.lower().endswith(".pdf"):
            raise serializers.ValidationError("Only PDF files are allowed.")
        return value


class ChatSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    question = serializers.CharField()

    def validate_question(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Question cannot be empty.")
        return value


class StatusSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
