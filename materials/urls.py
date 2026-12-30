from django.urls import path
from rest_framework.routers import DefaultRouter

from materials.views import (CourseViewSet, LessonListCreateAPIView,
                             LessonRetrieveUpdateDestroyAPIView,
                             SubscriptionAPIView)

app_name = "materials"

router = DefaultRouter()
router.register("courses", CourseViewSet, basename="course")

urlpatterns = [
    path("lessons/", LessonListCreateAPIView.as_view(), name="lesson-list"),
    path("lessons/<int:pk>/", LessonRetrieveUpdateDestroyAPIView.as_view(), name="lesson-detail"),
    path("course-subscription/", SubscriptionAPIView.as_view(), name="course-subscription"),
] + router.urls
