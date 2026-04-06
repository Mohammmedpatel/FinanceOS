from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import FinancialRecord
from .serializers import FinancialRecordSerializer, FinancialRecordUpdateSerializer
from .filters import FinancialRecordFilter
from apps.users.permissions import IsAdmin, IsAnalystOrAbove


class FinancialRecordListCreateView(generics.ListCreateAPIView):
    """
    GET  /records/  -> List all records (Analyst, Admin)
    POST /records/  -> Create a record (Admin only)
    Supports filtering, searching, ordering, and pagination.
    """
    queryset = FinancialRecord.objects.all()
    serializer_class = FinancialRecordSerializer
    filterset_class = FinancialRecordFilter
    search_fields = ['category', 'notes']
    ordering_fields = ['date', 'amount', 'created_at']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [IsAnalystOrAbove()]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class FinancialRecordDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /records/<id>/  -> View record (Analyst, Admin)
    PATCH  /records/<id>/  -> Update record (Admin only)
    DELETE /records/<id>/  -> Soft delete record (Admin only)
    """
    queryset = FinancialRecord.objects.all()

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAnalystOrAbove()]
        return [IsAdmin()]

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return FinancialRecordUpdateSerializer
        return FinancialRecordSerializer

    def destroy(self, request, *args, **kwargs):
        """Override DELETE to perform soft delete instead of hard delete."""
        instance = self.get_object()
        instance.soft_delete()
        return Response(
            {"message": "Record deleted successfully."},
            status=status.HTTP_200_OK
        )
