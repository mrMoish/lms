from rest_framework import serializers

from materials.models import Course, Lesson, Subscription
from materials.validators import YouTubeLinksOnlyValidator, validate_youtube_url


class LessonSerializer(serializers.ModelSerializer):
    video_url = serializers.URLField(
        required=False,
        allow_blank=True,
        validators=[validate_youtube_url],
        label="ссылка на видео",
    )

    class Meta:
        model = Lesson
        fields = "__all__"
        read_only_fields = ("owner",)
        validators = [YouTubeLinksOnlyValidator(field="description")]


class CourseSerializer(serializers.ModelSerializer):
    lessons_count = serializers.SerializerMethodField()
    lessons = LessonSerializer(many=True, read_only=True)
    is_subscribed = serializers.SerializerMethodField()

    def get_lessons_count(self, obj):
        return obj.lessons.count()

    def get_is_subscribed(self, obj):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return False
        return Subscription.objects.filter(user=request.user, course=obj).exists()

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "preview",
            "description",
            "owner",
            "lessons_count",
            "lessons",
            "is_subscribed",
        )
        read_only_fields = ("owner",)
        validators = [YouTubeLinksOnlyValidator(field="description")]
