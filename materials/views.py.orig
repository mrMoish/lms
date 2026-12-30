from rest_framework import generics, viewsets
from rest_framework.permissions import IsAuthenticated

from materials.models import Course, Lesson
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
