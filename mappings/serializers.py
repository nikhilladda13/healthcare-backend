from rest_framework import serializers

from doctors.models import Doctor
from doctors.serializers import DoctorSerializer
from patients.models import Patient

from .models import PatientDoctorMapping


class MappingSerializer(serializers.ModelSerializer):
    # Input: plain ids.   Output: ids + readable names.
    patient = serializers.PrimaryKeyRelatedField(queryset=Patient.objects.none())
    doctor = serializers.PrimaryKeyRelatedField(queryset=Doctor.objects.all())
    patient_name = serializers.ReadOnlyField(source="patient.name")
    doctor_name = serializers.ReadOnlyField(source="doctor.name")
    doctor_specialization = serializers.ReadOnlyField(source="doctor.specialization")

    class Meta:
        model = PatientDoctorMapping
        fields = (
            "id", "patient", "patient_name", "doctor", "doctor_name",
            "doctor_specialization", "notes", "created_at",
        )
        read_only_fields = ("id", "created_at")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            # A user may only assign doctors to THEIR OWN patients.
            # Any other patient id fails with "Invalid pk - object does not exist."
            self.fields["patient"].queryset = Patient.objects.filter(created_by=request.user)

    def validate(self, attrs):
        if PatientDoctorMapping.objects.filter(
            patient=attrs["patient"], doctor=attrs["doctor"]
        ).exists():
            raise serializers.ValidationError(
                {"non_field_errors": ["This doctor is already assigned to this patient."]}
            )
        return attrs


class PatientDoctorsSerializer(serializers.ModelSerializer):
    """Used by GET /api/mappings/<patient_id>/ : one row per assigned doctor."""

    mapping_id = serializers.ReadOnlyField(source="id")
    doctor = DoctorSerializer(read_only=True)  # nested full doctor details
    assigned_at = serializers.ReadOnlyField(source="created_at")

    class Meta:
        model = PatientDoctorMapping
        fields = ("mapping_id", "doctor", "notes", "assigned_at")
