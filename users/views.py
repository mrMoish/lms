from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, viewsets
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.filters import PaymentFilter
from users.models import Payment, User
from users.permissions import IsSelf
from users.serializers import PaymentSerializer, UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    CRUD пользователей.
    POST без авторизации — регистрация.
    Список — только администраторам.
    Просмотр, изменение и удаление — самому пользователю или администратору.
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == "create":
            classes = [AllowAny]
        elif self.action == "list":
            classes = [IsAuthenticated, IsAdminUser]
        else:
            classes = [IsAuthenticated, IsSelf | IsAdminUser]
        return [permission() for permission in classes]


class CustomTokenObtainPairView(TokenObtainPairView):
    """Получение пары access/refresh токенов по email и паролю."""

    permission_classes = [AllowAny]


class CustomTokenRefreshView(TokenRefreshView):
    """Обновление access-токена по refresh-токену."""

    permission_classes = [AllowAny]


class PaymentListAPIView(generics.ListAPIView):
    """Список платежей с сортировкой по дате и фильтрами по курсу, уроку и способу оплаты."""

    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = PaymentFilter
    ordering_fields = ["payment_date"]
    ordering = ["-payment_date"]
