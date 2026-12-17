from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from patients.models import Patient

from .models import PatientDoctorMapping
from .serializers import MappingSerializer, PatientDoctorsSerializer


def user_mappings(user):
    """Mappings that belong to patients owned by `user`."""
    return PatientDoctorMapping.objects.select_related("patient", "doctor").filter(
        patient__created_by=user
    )


class MappingListCreateView(generics.ListCreateAPIView):
    """
    POST /api/mappings/   body: {"patient": 1, "doctor": 2, "notes": "..."}
    GET  /api/mappings/   all mappings for the current user's patients
    """

    serializer_class = MappingSerializer

    def get_queryset(self):
        return user_mappings(self.request.user)

    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)


class MappingDetailView(APIView):
    """
    The assignment uses ONE url, /api/mappings/<pk>/, with two meanings:

      GET    /api/mappings/<patient_id>/  -> all doctors assigned to that patient
      DELETE /api/mappings/<mapping_id>/  -> remove one patient-doctor mapping

    So we route both HTTP methods to this view and interpret `pk` per method.
    """

    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk, created_by=request.user)
        mappings = patient.doctor_mappings.select_related("doctor", "doctor__created_by")
        return Response(
            {
                "patient_id": patient.id,
                "patient_name": patient.name,
                "doctor_count": mappings.count(),
                "doctors": PatientDoctorsSerializer(mappings, many=True).data,
            }
        )

    def delete(self, request, pk):
        mapping = get_object_or_404(user_mappings(request.user), pk=pk)
        mapping.delete()
        return Response(
            {"success": True, "message": "Doctor removed from patient."},
            status=status.HTTP_200_OK,
        )
