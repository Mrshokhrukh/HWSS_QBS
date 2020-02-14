from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# If using viewsets
router = DefaultRouter()
# router.register(r'questions', views.QuestionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    # path('questions/', views.QuestionList.as_view()),
]
