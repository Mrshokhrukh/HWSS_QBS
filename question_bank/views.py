from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import TestType, QuestionSet
from .serializers import TestTypeSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .serializers import QuestionSerializer
from django.http import HttpResponse

def healthz(request):
    return HttpResponse("OK")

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

@api_view(['GET'])
def assist_screening_questions(request):
    # Assuming 'ASSIST' is the name of the QuestionSet you want to expose
    assist_question_set = QuestionSet.objects.get(name='ASSIST')
    # Get the TestType associated with the ASSIST question set
    assist_test_type = TestType.objects.filter(question_sets=assist_question_set).first()
    # Serialize questions from the ASSIST question set
    if assist_test_type:
        questions = assist_question_set.questions.all()
        serializer = QuestionSerializer(questions, many=True)
        return Response(serializer.data)
    else:
        return Response({"detail": "No questions found for the ASSIST question set."}, status=404)
