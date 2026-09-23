from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response


class ArchivableModelViewSet(viewsets.ModelViewSet):
    """
    Standard CRUD viewset for BaseModel-derived entities, except DELETE
    archives instead of destroying the row (spec section 7: "Do not
    physically delete historical rental records..."; the same discipline is
    applied to reference data so relationships to it — e.g. movies pointing
    at a genre — never dangle). Adds POST .../{id}/reactivate/.
    """

    def perform_destroy(self, instance):
        instance.archive()

    @action(detail=True, methods=["post"])
    def reactivate(self, request, pk=None):
        instance = self.get_object()
        instance.is_archived = False
        instance.is_active = True
        instance.save(update_fields=["is_archived", "is_active", "updated_at"])
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
