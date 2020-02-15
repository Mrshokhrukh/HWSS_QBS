from django.urls import path, include
from rest_framework.routers import DefaultRouter
# from question_bank.views import ScreeningQuestionsViewSet

router = DefaultRouter()
# router.register(r'screening-questions', ScreeningQuestionsViewSet, basename='screening-questions')

urlpatterns = [
    path('', include(router.urls)),
]
