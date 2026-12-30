from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()
PASSWORD = "Str0ng-pass!23"


class UserAPITests(APITestCase):
    def setUp(self):
        self.users_url = reverse("users:user-list")
        self.admin = User.objects.create_superuser(email="admin@test.ru", password=PASSWORD)
        self.user = User.objects.create_user(email="user@test.ru", password=PASSWORD)
        self.other = User.objects.create_user(email="other@test.ru", password=PASSWORD)

    def test_registration_creates_user_with_hashed_password(self):
        response = self.client.post(
            self.users_url, {"email": "new@test.ru", "password": PASSWORD}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        created = User.objects.get(email="new@test.ru")
        self.assertTrue(created.check_password(PASSWORD))

    def test_registration_rejects_duplicate_email_case_insensitive(self):
        response = self.client.post(
            self.users_url, {"email": "USER@test.ru", "password": PASSWORD}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_registration_rejects_weak_password_with_readable_message(self):
        response = self.client.post(self.users_url, {"email": "w@test.ru", "password": "123"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)
        self.assertTrue(response.data["password"][0])

    def test_registration_requires_password(self):
        response = self.client.post(self.users_url, {"email": "np@test.ru"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_token_obtain_and_refresh(self):
        response = self.client.post(
            reverse("users:token-obtain"), {"email": "user@test.ru", "password": PASSWORD}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        refresh = self.client.post(
            reverse("users:token-refresh"), {"refresh": response.data["refresh"]}, format="json"
        )
        self.assertEqual(refresh.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh.data)

    def test_token_rejects_wrong_password(self):
        response = self.client.post(
            reverse("users:token-obtain"), {"email": "user@test.ru", "password": "bad"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_reads_and_updates_self(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.user.pk])
        self.assertEqual(self.client.get(detail).status_code, status.HTTP_200_OK)
        response = self.client.patch(detail, {"first_name": "Иван"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Иван")

    def test_user_can_change_password(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.user.pk])
        response = self.client.patch(detail, {"password": "An0ther-pass!99"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("An0ther-pass!99"))

    def test_user_cannot_change_email_to_taken_one(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.user.pk])
        response = self.client.patch(detail, {"email": "other@test.ru"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_cannot_read_update_or_delete_others(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.other.pk])
        self.assertEqual(self.client.get(detail).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch(detail, {"first_name": "x"}, format="json").status_code, 403)
        self.assertEqual(self.client.delete(detail).status_code, status.HTTP_403_FORBIDDEN)

    def test_user_list_only_for_admin(self):
        self.client.force_authenticate(user=self.user)
        self.assertEqual(self.client.get(self.users_url).status_code, status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.get(self.users_url).status_code, status.HTTP_200_OK)

    def test_admin_can_delete_user(self):
        self.client.force_authenticate(user=self.admin)
        detail = reverse("users:user-detail", args=[self.other.pk])
        self.assertEqual(self.client.delete(detail).status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=self.other.pk).exists())

    def test_anonymous_cannot_list_or_read_users(self):
        self.assertEqual(self.client.get(self.users_url).status_code, status.HTTP_401_UNAUTHORIZED)
        detail = reverse("users:user-detail", args=[self.user.pk])
        self.assertEqual(self.client.get(detail).status_code, status.HTTP_401_UNAUTHORIZED)
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()
PASSWORD = "Str0ng-pass!23"


class UserAPITests(APITestCase):
    def setUp(self):
        self.users_url = reverse("users:user-list")
        self.admin = User.objects.create_superuser(email="admin@test.ru", password=PASSWORD)
        self.user = User.objects.create_user(email="user@test.ru", password=PASSWORD)
        self.other = User.objects.create_user(email="other@test.ru", password=PASSWORD)

    def test_registration_creates_user_with_hashed_password(self):
        response = self.client.post(
            self.users_url, {"email": "new@test.ru", "password": PASSWORD}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        created = User.objects.get(email="new@test.ru")
        self.assertTrue(created.check_password(PASSWORD))

    def test_registration_rejects_duplicate_email_case_insensitive(self):
        response = self.client.post(
            self.users_url, {"email": "USER@test.ru", "password": PASSWORD}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_registration_rejects_weak_password_with_readable_message(self):
        response = self.client.post(self.users_url, {"email": "w@test.ru", "password": "123"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)
        self.assertTrue(response.data["password"][0])

    def test_registration_requires_password(self):
        response = self.client.post(self.users_url, {"email": "np@test.ru"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_token_obtain_and_refresh(self):
        response = self.client.post(
            reverse("users:token-obtain"), {"email": "user@test.ru", "password": PASSWORD}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        refresh = self.client.post(
            reverse("users:token-refresh"), {"refresh": response.data["refresh"]}, format="json"
        )
        self.assertEqual(refresh.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh.data)

    def test_token_rejects_wrong_password(self):
        response = self.client.post(
            reverse("users:token-obtain"), {"email": "user@test.ru", "password": "bad"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_reads_and_updates_self(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.user.pk])
        self.assertEqual(self.client.get(detail).status_code, status.HTTP_200_OK)
        response = self.client.patch(detail, {"first_name": "Иван"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Иван")

    def test_user_can_change_password(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.user.pk])
        response = self.client.patch(detail, {"password": "An0ther-pass!99"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("An0ther-pass!99"))

    def test_user_cannot_change_email_to_taken_one(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.user.pk])
        response = self.client.patch(detail, {"email": "other@test.ru"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_cannot_read_update_or_delete_others(self):
        self.client.force_authenticate(user=self.user)
        detail = reverse("users:user-detail", args=[self.other.pk])
        self.assertEqual(self.client.get(detail).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch(detail, {"first_name": "x"}, format="json").status_code, 403)
        self.assertEqual(self.client.delete(detail).status_code, status.HTTP_403_FORBIDDEN)

    def test_user_list_only_for_admin(self):
        self.client.force_authenticate(user=self.user)
        self.assertEqual(self.client.get(self.users_url).status_code, status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.get(self.users_url).status_code, status.HTTP_200_OK)

    def test_admin_can_delete_user(self):
        self.client.force_authenticate(user=self.admin)
        detail = reverse("users:user-detail", args=[self.other.pk])
        self.assertEqual(self.client.delete(detail).status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=self.other.pk).exists())

    def test_anonymous_cannot_list_or_read_users(self):
        self.assertEqual(self.client.get(self.users_url).status_code, status.HTTP_401_UNAUTHORIZED)
        detail = reverse("users:user-detail", args=[self.user.pk])
        self.assertEqual(self.client.get(detail).status_code, status.HTTP_401_UNAUTHORIZED)
