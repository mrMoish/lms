# LMS на Django REST Framework

Бэкенд платформы онлайн-обучения: курсы и уроки, ответы в JSON.

## Запуск

Нужен Python 3.10 или новее.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # спросит email и пароль
python manage.py runserver
```

По умолчанию используется SQLite. Для PostgreSQL создайте базу, скопируйте `.env.sample` в `.env`
и заполните `DB_NAME`, `DB_USER`, `DB_PASSWORD`.

## Эндпоинты

| Методы | URL | Что делает |
|---|---|---|
| GET, POST | `/api/courses/` | список курсов, создание |
| GET, PUT, PATCH, DELETE | `/api/courses/{id}/` | один курс |
| GET, POST | `/api/lessons/` | список уроков, создание |
| GET, PUT, PATCH, DELETE | `/api/lessons/{id}/` | один урок |

Слэш в конце URL обязателен. Админка: `/admin/`.

## Проверка в Postman

1. Запустите сервер.
2. Import → `postman_collection.json`.
3. Run collection: запросы идут по порядку и проверяют статусы. ID курса и урока подставляются сами.

Чтобы загрузить картинку: Body → form-data, поле `preview` с типом File, остальные поля текстом.

## Как устроено

- `users`: пользователь на `AbstractBaseUser` + `PermissionsMixin`, вход по email, поля `username` нет.
- `materials`: модели `Course` и `Lesson`. Один курс содержит много уроков (`ForeignKey` в `Lesson`).
  При удалении курса удаляются и его уроки.
- Курс сделан на `ModelViewSet`, урок на `ListCreateAPIView` и `RetrieveUpdateDestroyAPIView`.
- Доступ открыт всем (`AllowAny`): так требует задание на этом этапе.
