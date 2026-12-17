from rest_framework import serializers

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    # Show who created it, but never let the client set it.
    created_by = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Patient
        fields = (
            "id", "name", "age", "gender", "email", "phone", "address",
            "medical_history", "created_by", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Name must be at least 2 characters.")
        return value
