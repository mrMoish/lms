from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.test import APITestCase

from materials.models import Course, Lesson, Subscription
from materials.validators import (YouTubeLinksOnlyValidator, is_youtube_url,
                                  validate_youtube_url)

User = get_user_model()

YOUTUBE = "https://www.youtube.com/watch?v=abc123"
FOREIGN = "https://skillbox.ru/course/python"


class ValidatorUnitTests(TestCase):
    def test_youtube_hosts_allowed(self):
        self.assertTrue(is_youtube_url("https://youtube.com/watch?v=1"))
        self.assertTrue(is_youtube_url("https://www.youtube.com/watch?v=1"))
        self.assertTrue(is_youtube_url("https://m.youtube.com/watch?v=1"))

    def test_other_hosts_rejected(self):
        self.assertFalse(is_youtube_url("https://skillbox.ru/course"))
        self.assertFalse(is_youtube_url("https://youtu.be/abc"))
        self.assertFalse(is_youtube_url("https://youtube.com.evil.ru/watch"))
        self.assertFalse(is_youtube_url("https://notyoutube.com/watch"))

    def test_video_url_validator_message(self):
        with self.assertRaises(ValidationError) as ctx:
            validate_youtube_url("https://vimeo.com/1")
        self.assertIn("youtube.com", str(ctx.exception.detail[0]))

    def test_text_validator_allows_youtube_and_lists_forbidden_links(self):
        validator = YouTubeLinksOnlyValidator(field="description")
        validator({"description": f"Смотрите {YOUTUBE}"})  # не должно падать
        with self.assertRaises(ValidationError) as ctx:
            validator({"description": f"{YOUTUBE} и еще {FOREIGN}"})
        self.assertIn("description", ctx.exception.detail)
        self.assertIn(FOREIGN, str(ctx.exception.detail["description"]))

    def test_text_validator_ignores_missing_field(self):
        YouTubeLinksOnlyValidator(field="description")({})


class AccessTestsMixin:
    def setUp(self):
        self.owner = User.objects.create_user(email="owner@test.ru", password="x-pass-123")
        self.other = User.objects.create_user(email="other@test.ru", password="x-pass-123")
        self.moderator = User.objects.create_user(email="mod@test.ru", password="x-pass-123")
        self.moderator.groups.add(Group.objects.get_or_create(name="moderators")[0])

        self.course = Course.objects.create(title="Курс владельца", owner=self.owner)
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Урок владельца",
            description="Смотрите видео",
            video_url=YOUTUBE,
            owner=self.owner,
        )

    def as_user(self, user):
        self.client.force_authenticate(user=user)


class LessonCRUDTests(AccessTestsMixin, APITestCase):
    def setUp(self):
        super().setUp()
        self.list_url = reverse("materials:lesson-list")
        self.detail_url = reverse("materials:lesson-detail", args=[self.lesson.pk])

    def test_anonymous_cannot_access_lessons(self):
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(self.detail_url).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_owner_creates_lesson_and_owner_is_set_automatically(self):
        self.as_user(self.owner)
        response = self.client.post(
            self.list_url,
            {"course": self.course.pk, "title": "Новый урок", "video_url": YOUTUBE},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.get(pk=response.data["id"]).owner, self.owner)

    def test_create_lesson_with_foreign_link_in_description_is_rejected(self):
        self.as_user(self.owner)
        response = self.client.post(
            self.list_url,
            {"course": self.course.pk, "title": "Урок", "description": f"Читайте {FOREIGN}"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("description", response.data)
        self.assertIn("youtube.com", str(response.data["description"][0]))
        self.assertIn(FOREIGN, str(response.data["description"][0]))

    def test_create_lesson_with_non_youtube_video_url_is_rejected(self):
        self.as_user(self.owner)
        response = self.client.post(
            self.list_url,
            {"course": self.course.pk, "title": "Урок", "video_url": "https://vimeo.com/123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("video_url", response.data)
        self.assertIn("youtube.com", str(response.data["video_url"][0]))

    def test_create_lesson_without_required_title_returns_error(self):
        self.as_user(self.owner)
        response = self.client.post(self.list_url, {"course": self.course.pk}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)

    def test_owner_reads_updates_and_deletes_own_lesson(self):
        self.as_user(self.owner)
        self.assertEqual(self.client.get(self.detail_url).status_code, status.HTTP_200_OK)

        response = self.client.patch(self.detail_url, {"title": "Переименован"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.title, "Переименован")

        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Lesson.objects.filter(pk=self.lesson.pk).exists())

    def test_update_with_foreign_video_url_is_rejected(self):
        self.as_user(self.owner)
        response = self.client.patch(self.detail_url, {"video_url": "https://rutube.ru/video/1"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.video_url, YOUTUBE)

    def test_other_user_cannot_see_update_or_delete_foreign_lesson(self):
        self.as_user(self.other)
        self.assertEqual(self.client.get(self.detail_url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.patch(self.detail_url, {"title": "взлом"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_404_NOT_FOUND)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.title, "Урок владельца")

    def test_other_user_list_does_not_contain_foreign_lessons(self):
        self.as_user(self.other)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

    def test_moderator_reads_and_updates_any_lesson(self):
        self.as_user(self.moderator)
        self.assertEqual(self.client.get(self.detail_url).status_code, status.HTTP_200_OK)
        response = self.client.patch(self.detail_url, {"title": "Правка модератора"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_moderator_cannot_create_or_delete_lesson(self):
        self.as_user(self.moderator)
        response = self.client.post(
            self.list_url, {"course": self.course.pk, "title": "Урок модератора"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Lesson.objects.filter(pk=self.lesson.pk).exists())


class CoursePermissionTests(AccessTestsMixin, APITestCase):
    def setUp(self):
        super().setUp()
        self.list_url = reverse("materials:course-list")
        self.detail_url = reverse("materials:course-detail", args=[self.course.pk])

    def test_course_contains_lessons_count_and_nested_lessons(self):
        self.as_user(self.owner)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.data["lessons_count"], 1)
        self.assertEqual(response.data["lessons"][0]["title"], "Урок владельца")

    def test_course_create_sets_owner_and_rejects_foreign_links(self):
        self.as_user(self.owner)
        ok = self.client.post(self.list_url, {"title": "Новый курс"}, format="json")
        self.assertEqual(ok.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Course.objects.get(pk=ok.data["id"]).owner, self.owner)

        bad = self.client.post(
            self.list_url, {"title": "Курс", "description": f"Учитесь тут: {FOREIGN}"}, format="json"
        )
        self.assertEqual(bad.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("description", bad.data)

    def test_moderator_cannot_create_or_delete_course(self):
        self.as_user(self.moderator)
        self.assertEqual(
            self.client.post(self.list_url, {"title": "x"}, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_403_FORBIDDEN)

    def test_moderator_updates_any_course(self):
        self.as_user(self.moderator)
        response = self.client.patch(self.detail_url, {"title": "Модератор"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_other_user_cannot_update_or_delete_foreign_course(self):
        self.as_user(self.other)
        self.assertEqual(
            self.client.patch(self.detail_url, {"title": "x"}, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_404_NOT_FOUND)

    def test_anonymous_cannot_list_courses(self):
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED)


class SubscriptionTests(AccessTestsMixin, APITestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse("materials:course-subscription")

    def test_anonymous_cannot_subscribe(self):
        response = self.client.post(self.url, {"course_id": self.course.pk}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_subscribe_creates_subscription_when_absent(self):
        self.as_user(self.other)
        response = self.client.post(self.url, {"course_id": self.course.pk}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"message": "подписка добавлена"})
        self.assertTrue(Subscription.objects.filter(user=self.other, course=self.course).exists())

    def test_subscribe_again_deletes_subscription(self):
        Subscription.objects.create(user=self.other, course=self.course)
        self.as_user(self.other)
        response = self.client.post(self.url, {"course_id": self.course.pk}, format="json")
        self.assertEqual(response.data, {"message": "подписка удалена"})
        self.assertFalse(Subscription.objects.filter(user=self.other, course=self.course).exists())

    def test_subscription_is_per_user(self):
        Subscription.objects.create(user=self.other, course=self.course)
        self.as_user(self.moderator)
        response = self.client.post(self.url, {"course_id": self.course.pk}, format="json")
        self.assertEqual(response.data, {"message": "подписка добавлена"})
        self.assertEqual(Subscription.objects.filter(course=self.course).count(), 2)

    def test_missing_course_id_returns_400(self):
        self.as_user(self.other)
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    def test_invalid_course_id_returns_400(self):
        self.as_user(self.other)
        response = self.client.post(self.url, {"course_id": "abc"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unknown_course_returns_404(self):
        self.as_user(self.other)
        response = self.client.post(self.url, {"course_id": 999999}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_database_forbids_duplicate_subscription(self):
        Subscription.objects.create(user=self.other, course=self.course)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Subscription.objects.create(user=self.other, course=self.course)

    def test_course_detail_shows_subscription_flag(self):
        detail_url = reverse("materials:course-detail", args=[self.course.pk])
        self.as_user(self.owner)
        self.assertFalse(self.client.get(detail_url).data["is_subscribed"])
        Subscription.objects.create(user=self.owner, course=self.course)
        self.assertTrue(self.client.get(detail_url).data["is_subscribed"])


class PaginationTests(AccessTestsMixin, APITestCase):
    def setUp(self):
        super().setUp()
        Lesson.objects.bulk_create(
            [Lesson(course=self.course, title=f"Урок {i}", owner=self.owner) for i in range(59)]
        )
        self.list_url = reverse("materials:lesson-list")

    def test_default_page_size_and_response_shape(self):
        self.as_user(self.owner)
        response = self.client.get(self.list_url)
        self.assertEqual(response.data["count"], 60)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])
        self.assertIn("previous", response.data)

    def test_page_size_query_param(self):
        self.as_user(self.owner)
        response = self.client.get(self.list_url, {"page_size": 5, "page": 2})
        self.assertEqual(len(response.data["results"]), 5)

    def test_max_page_size_is_enforced(self):
        self.as_user(self.owner)
        response = self.client.get(self.list_url, {"page_size": 1000})
        self.assertEqual(len(response.data["results"]), 50)

    def test_course_list_is_paginated(self):
        self.as_user(self.owner)
        response = self.client.get(reverse("materials:course-list"), {"page_size": 1})
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)
