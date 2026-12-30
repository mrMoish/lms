from django.urls import path
from rest_framework.routers import SimpleRouter

from users.views import (CustomTokenObtainPairView, CustomTokenRefreshView,
                         PaymentListAPIView, UserViewSet)

app_name = "users"

router = SimpleRouter()
router.register("users", UserViewSet, basename="user")

urlpatterns = [
    path("token/", CustomTokenObtainPairView.as_view(), name="token-obtain"),
    path("token/refresh/", CustomTokenRefreshView.as_view(), name="token-refresh"),
    path("payments/", PaymentListAPIView.as_view(), name="payment-list"),
] + router.urls

