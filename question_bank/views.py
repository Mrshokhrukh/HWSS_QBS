from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import TestType
from .serializers import TestTypeSerializer


class TestTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TestType.objects.all()
    serializer_class = TestTypeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = TestType.objects.all()
        test_name = self.request.query_params.get('name', None)
        if test_name is not None:
            queryset = queryset.filter(name=test_name)
        return queryset


# test commit
