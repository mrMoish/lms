from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from materials.models import Course, Lesson, Subscription
from materials.paginators import CoursesLessonsPagination
from materials.serializers import CourseSerializer, LessonSerializer
from users.permissions import IsModer, IsOwner, is_moderator


def visible_to(queryset, user):
    """Модератор видит все объекты, остальные — только свои."""
    if is_moderator(user):
        return queryset
    return queryset.filter(owner=user)


class CourseViewSet(viewsets.ModelViewSet):
    """
    CRUD курсов с правами по action:
    - list: все авторизованные (в выдаче только свои, для модератора — все);
    - retrieve, update, partial_update: модератор или владелец;
    - create: авторизованный, но не модератор;
    - destroy: не модератор и владелец.
    """

    serializer_class = CourseSerializer
    pagination_class = CoursesLessonsPagination

    action_permissions = {
        "list": [IsAuthenticated],
        "retrieve": [IsAuthenticated, IsModer | IsOwner],
        "update": [IsAuthenticated, IsModer | IsOwner],
        "partial_update": [IsAuthenticated, IsModer | IsOwner],
        "create": [IsAuthenticated, ~IsModer],
        "destroy": [IsAuthenticated, ~IsModer, IsOwner],
    }

    def get_permissions(self):
        classes = self.action_permissions.get(self.action, [IsAuthenticated])
        return [permission() for permission in classes]

    def get_queryset(self):
        return visible_to(Course.objects.all(), self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonListCreateAPIView(generics.ListCreateAPIView):
    """Список уроков (все авторизованные) и создание урока (не модератор)."""

    serializer_class = LessonSerializer
    pagination_class = CoursesLessonsPagination

    def get_permissions(self):
        classes = [IsAuthenticated, ~IsModer] if self.request.method == "POST" else [IsAuthenticated]
        return [permission() for permission in classes]

    def get_queryset(self):
        return visible_to(Lesson.objects.all(), self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """Просмотр и редактирование (модератор или владелец), удаление (не модератор и владелец)."""

    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.request.method == "DELETE":
            classes = [IsAuthenticated, ~IsModer, IsOwner]
        else:
            classes = [IsAuthenticated, IsModer | IsOwner]
        return [permission() for permission in classes]

    def get_queryset(self):
        return visible_to(Lesson.objects.all(), self.request.user)


class SubscriptionAPIView(APIView):
    """
    Подписка на обновления курса.
    Если подписки нет — создает ее, если есть — удаляет.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        course_id = request.data.get("course_id")
        try:
            course_id = int(course_id)
        except (TypeError, ValueError):
            return Response({"error": "Укажите course_id — номер курса."}, status=400)

        course_item = get_object_or_404(Course, pk=course_id)
        subs_item = Subscription.objects.filter(user=request.user, course=course_item)

        if subs_item.exists():
            subs_item.delete()
            message = "подписка удалена"
        else:
            Subscription.objects.get_or_create(user=request.user, course=course_item)
            message = "подписка добавлена"

        return Response({"message": message})
