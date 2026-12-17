from rest_framework import viewsets

from .models import Patient
from .serializers import PatientSerializer


class PatientViewSet(viewsets.ModelViewSet):
    """
    POST   /api/patients/        create
    GET    /api/patients/        list   (only the current user's patients)
    GET    /api/patients/<id>/   detail
    PUT    /api/patients/<id>/   full update   (PATCH = partial update)
    DELETE /api/patients/<id>/   delete

    Authentication is required globally (settings.REST_FRAMEWORK).
    """

    serializer_class = PatientSerializer

    def get_queryset(self):
        # Row-level security: a user only ever "sees" their own patients,
        # so another user's patient id simply returns 404.
        return Patient.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        # The owner comes from the token, never from the request body.
        serializer.save(created_by=self.request.user)
