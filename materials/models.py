from django.conf import settings
from django.db import models


class Course(models.Model):
    title = models.CharField("название", max_length=200)
    preview = models.ImageField("превью", upload_to="materials/courses/", blank=True)
    description = models.TextField("описание", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="owned_courses",
        verbose_name="владелец",
    )

    class Meta:
        verbose_name = "курс"
        verbose_name_plural = "курсы"
        ordering = ["id"]

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="lessons",
        verbose_name="курс",
    )
    title = models.CharField("название", max_length=200)
    description = models.TextField("описание", blank=True)
    preview = models.ImageField("превью", upload_to="materials/lessons/", blank=True)
    video_url = models.URLField("ссылка на видео", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="owned_lessons",
        verbose_name="владелец",
    )

    class Meta:
        verbose_name = "урок"
        verbose_name_plural = "уроки"
        ordering = ["id"]

    def __str__(self):
        return self.title


class Subscription(models.Model):
    """Подписка пользователя на обновления курса."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subscriptions",
        verbose_name="пользователь",
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="subscriptions",
        verbose_name="курс",
    )
    created_at = models.DateTimeField("дата подписки", auto_now_add=True)

    class Meta:
        verbose_name = "подписка"
        verbose_name_plural = "подписки"
        constraints = [
            models.UniqueConstraint(fields=["user", "course"], name="unique_user_course_subscription"),
        ]

    def __str__(self):
        return f"{self.user} → {self.course}"
