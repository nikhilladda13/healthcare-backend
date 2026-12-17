from rest_framework import permissions


class IsCreatorOrReadOnly(permissions.BasePermission):
    """
    Anyone authenticated may READ (GET/HEAD/OPTIONS).
    Only the user who created the object may change or delete it.
    """

    message = "You can only modify records that you created."

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.created_by_id == request.user.id
