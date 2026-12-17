from rest_framework import permissions, viewsets

from core.permissions import IsCreatorOrReadOnly

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorViewSet(viewsets.ModelViewSet):
    """
    Doctors are a shared directory: every authenticated user can list/view
    ALL doctors (spec: "Retrieve all doctors"), but only the user who added
    a doctor may update or delete it.

    Optional filter:  GET /api/doctors/?specialization=cardiology
    """

    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated, IsCreatorOrReadOnly]

    def get_queryset(self):
        qs = Doctor.objects.select_related("created_by")
        spec = self.request.query_params.get("specialization")
        if spec:
            qs = qs.filter(specialization__iexact=spec)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
