from rest_framework import viewsets
from .models import TestType
from .serializers import TestTypeSerializer

# class ScreeningQuestionsViewSet(viewsets.ReadOnlyModelViewSet):
#     queryset = TestType.objects.all().prefetch_related('question_sets__questions__answers', 'question_sets__substances__substanceansweroption_set')
#     serializer_class = TestTypeSerializer
