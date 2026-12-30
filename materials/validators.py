import re
from urllib.parse import urlparse

from rest_framework.exceptions import ValidationError

ALLOWED_HOST = "youtube.com"

# Ищем в тексте ссылки с протоколом или начинающиеся с www.
LINK_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)


def is_youtube_url(url):
    """Ссылка ведет на youtube.com (или на его поддомен, например www.youtube.com)."""
    if "://" not in url:
        url = "https://" + url
    host = (urlparse(url).hostname or "").lower()
    return host == ALLOWED_HOST or host.endswith("." + ALLOWED_HOST)


def find_links(text):
    return LINK_RE.findall(text or "")


def validate_youtube_url(value):
    """Валидатор поля со ссылкой на видео: допускается только youtube.com."""
    if value and not is_youtube_url(value):
        raise ValidationError("Ссылка на видео должна вести на youtube.com.")
    return value


class YouTubeLinksOnlyValidator:
    """
    Валидатор текстового поля: в тексте можно ссылаться только на youtube.com.
    Использование в Meta сериализатора: validators = [YouTubeLinksOnlyValidator(field="description")]
    """

    def __init__(self, field):
        self.field = field

    def __call__(self, attrs):
        text = attrs.get(self.field) or ""
        forbidden = [link for link in find_links(text) if not is_youtube_url(link)]
        if forbidden:
            raise ValidationError(
                {
                    self.field: (
                        "Ссылки на сторонние ресурсы запрещены, разрешены только ссылки на youtube.com. "
                        "Уберите: " + ", ".join(forbidden)
                    )
                }
            )
