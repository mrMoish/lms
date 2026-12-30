from django.contrib.auth.password_validation import validate_password as django_validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import serializers

from users.models import Payment, User

EMAIL_TAKEN = "Пользователь с таким email уже зарегистрирован."


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ("id", "email", "password", "first_name", "last_name", "phone", "city", "avatar", "date_joined")
        read_only_fields = ("id", "date_joined")

    def validate_email(self, value):
        value = User.objects.normalize_email(value)
        qs = User.objects.filter(email__iexact=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(EMAIL_TAKEN)
        return value

    def validate_password(self, value):
        try:
            django_validate_password(value, user=self.instance)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages))
        return value

    def validate(self, attrs):
        # При регистрации пароль обязателен
        if self.instance is None and not attrs.get("password"):
            raise serializers.ValidationError({"password": "Укажите пароль."})
        return attrs

    def create(self, validated_data):
        try:
            return User.objects.create_user(**validated_data)
        except IntegrityError:
            # Гонка при одновременной регистрации одного email
            raise serializers.ValidationError({"email": EMAIL_TAKEN})

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        try:
            instance = super().update(instance, validated_data)
        except IntegrityError:
            raise serializers.ValidationError({"email": EMAIL_TAKEN})
        if password:
            instance.set_password(password)
            instance.save(update_fields=["password"])
        return instance


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = "__all__"
