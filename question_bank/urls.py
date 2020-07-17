from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TestTypeViewSet, assist_screening_questions, healthz

router = DefaultRouter()
router.register(r'screening-questions', TestTypeViewSet)
urlpatterns = [
    path('', include(router.urls)),
    path('assist-screening/', assist_screening_questions, name='assist_screening_questions'),
    path('healthz', healthz, name='healthz'),
]
