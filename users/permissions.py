from rest_framework.permissions import BasePermission

MODERATORS_GROUP = "moderators"


def is_moderator(user):
    """Пользователь авторизован и входит в группу модераторов."""
    return bool(user and user.is_authenticated and user.groups.filter(name=MODERATORS_GROUP).exists())


class IsModer(BasePermission):
    """Пользователь входит в группу модераторов."""

    message = "Доступно только модераторам."

    def has_permission(self, request, view):
        return is_moderator(request.user)

    def has_object_permission(self, request, view, obj):
        # Совпадает с has_permission, чтобы корректно работать с ~IsModer и IsModer | IsOwner
        return self.has_permission(request, view)


class IsOwner(BasePermission):
    """Объект создан текущим пользователем."""

    message = "Доступно только владельцу объекта."

    def has_object_permission(self, request, view, obj):
        return getattr(obj, "owner_id", None) == request.user.id


class IsSelf(BasePermission):
    """Объект — сам текущий пользователь."""

    message = "Доступно только самому пользователю."

    def has_object_permission(self, request, view, obj):
        return obj.pk == request.user.pk
from rest_framework.permissions import BasePermission

MODERATORS_GROUP = "moderators"


def is_moderator(user):
    """Пользователь авторизован и входит в группу модераторов."""
    return bool(user and user.is_authenticated and user.groups.filter(name=MODERATORS_GROUP).exists())


class IsModer(BasePermission):
    """Пользователь входит в группу модераторов."""

    message = "Доступно только модераторам."

    def has_permission(self, request, view):
        return is_moderator(request.user)

    def has_object_permission(self, request, view, obj):
        # Совпадает с has_permission, чтобы корректно работать с ~IsModer и IsModer | IsOwner
        return self.has_permission(request, view)


class IsOwner(BasePermission):
    """Объект создан текущим пользователем."""

    message = "Доступно только владельцу объекта."

    def has_object_permission(self, request, view, obj):
        return getattr(obj, "owner_id", None) == request.user.id


class IsSelf(BasePermission):
    """Объект — сам текущий пользователь."""

    message = "Доступно только самому пользователю."

    def has_object_permission(self, request, view, obj):
        return obj.pk == request.user.pk
from rest_framework.permissions import BasePermission

MODERATORS_GROUP = "moderators"


def is_moderator(user):
    """Пользователь авторизован и входит в группу модераторов."""
    return bool(user and user.is_authenticated and user.groups.filter(name=MODERATORS_GROUP).exists())


class IsModer(BasePermission):
    """Пользователь входит в группу модераторов."""

    message = "Доступно только модераторам."

    def has_permission(self, request, view):
        return is_moderator(request.user)

    def has_object_permission(self, request, view, obj):
        # Совпадает с has_permission, чтобы корректно работать с ~IsModer и IsModer | IsOwner
        return self.has_permission(request, view)


class IsOwner(BasePermission):
    """Объект создан текущим пользователем."""

    message = "Доступно только владельцу объекта."

    def has_object_permission(self, request, view, obj):
        return getattr(obj, "owner_id", None) == request.user.id


class IsSelf(BasePermission):
    """Объект — сам текущий пользователь."""

    message = "Доступно только самому пользователю."

    def has_object_permission(self, request, view, obj):
        return obj.pk == request.user.pk
