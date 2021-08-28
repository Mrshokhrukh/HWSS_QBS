from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import TestType, QuestionSet
from .serializers import TestTypeSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .serializers import QuestionSerializer
from django.http import HttpResponse
from rest_framework import status

def healthz(request):
    return HttpResponse("OK")

class TestTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TestType.objects.all()
    serializer_class = TestTypeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = TestType.objects.all()
        test_name = self.request.query_params.get('name', None)
        is_gyalsung = self.request.query_params.get('is_gyalsung', 'false').lower() == 'true'
        
        # Filter queryset based on user type
        if not is_gyalsung:
            # Non-Gyalsung users can only access HWSS test types
            queryset = queryset.filter(test_for='HWSS')
        # If is_gyalsung is True, no filtering is needed - they can access everything
        
        if test_name is not None:
            queryset = queryset.filter(name=test_name)
            
        return queryset

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        is_gyalsung = request.query_params.get('is_gyalsung', 'false').lower() == 'true'
        
        # Check if user can access this test type
        if not instance.can_user_access(is_gyalsung):
            return Response(
                {"detail": "Access denied. You don't have permission to access this test type."},
                status=status.HTTP_403_FORBIDDEN
            )
            
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

@api_view(['GET'])
def assist_screening_questions(request):
    """
    Get questions from ASSIST question set
    Note: Access depends on user type - check if ASSIST is accessible to the requesting user
    """
    try:
        assist_question_set = QuestionSet.objects.get(name='ASSIST')
        assist_test_type = TestType.objects.filter(question_sets=assist_question_set).first()
        
        if assist_test_type:
            # Check user access for the test type
            is_gyalsung = request.query_params.get('is_gyalsung', 'false').lower() == 'true'
            
            if not assist_test_type.can_user_access(is_gyalsung):
                return Response(
                    {"detail": "Access denied. You don't have permission to access this test type."},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            questions = assist_question_set.questions.all()
            serializer = QuestionSerializer(questions, many=True)
            return Response(serializer.data)
        else:
            return Response(
                {"detail": "No test type found for the ASSIST question set."}, 
                status=status.HTTP_404_NOT_FOUND
            )
    except QuestionSet.DoesNotExist:
        return Response(
            {"detail": "ASSIST question set not found."}, 
            status=status.HTTP_404_NOT_FOUND
        )