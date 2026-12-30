from rest_framework.pagination import PageNumberPagination


class CoursesLessonsPagination(PageNumberPagination):
    """Пагинация списков курсов и уроков: по умолчанию 10, клиент может задать размер до 50."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50
