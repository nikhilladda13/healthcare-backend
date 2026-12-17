from django.conf import settings
from django.db import models

from core.models import TimeStampedModel
from doctors.models import Doctor
from patients.models import Patient


class PatientDoctorMapping(TimeStampedModel):
    """
    The "join table" for a many-to-many relationship:
    one patient can have many doctors, one doctor can have many patients.
    """

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="doctor_mappings")
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="patient_mappings")
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mappings"
    )
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            # The same doctor can't be assigned to the same patient twice.
            models.UniqueConstraint(fields=["patient", "doctor"], name="unique_patient_doctor"),
        ]

    def __str__(self):
        return f"{self.patient} -> {self.doctor}"
