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

| Методы | URL | Доступ | Что делает |
|---|---|---|---|
| POST | `/api/users/` | все | регистрация пользователя |
| GET | `/api/users/` | администратор | список пользователей |
| GET, PUT, PATCH, DELETE | `/api/users/{id}/` | сам пользователь или администратор | один пользователь |
| POST | `/api/token/` | все | получение пары `access` и `refresh` по email и паролю |
| POST | `/api/token/refresh/` | все | обновление `access` по `refresh` |
| GET | `/api/courses/` | авторизованные | курсы (обычный пользователь видит только свои, модератор — все) |
| POST | `/api/courses/` | авторизованные, кроме модераторов | создание курса, владелец проставляется автоматически |
| GET, PUT, PATCH | `/api/courses/{id}/` | модератор или владелец | просмотр и редактирование |
| DELETE | `/api/courses/{id}/` | владелец, кроме модераторов | удаление |
| GET | `/api/lessons/` | авторизованные | уроки (с той же видимостью, что у курсов) |
| POST | `/api/lessons/` | авторизованные, кроме модераторов | создание урока |
| GET, PUT, PATCH | `/api/lessons/{id}/` | модератор или владелец | просмотр и редактирование |
| DELETE | `/api/lessons/{id}/` | владелец, кроме модераторов | удаление |
| GET | `/api/payments/` | авторизованные | список платежей, сортировка и фильтры |

Слэш в конце URL обязателен. Админка: `/admin/`.

Курс в ответе содержит `lessons_count` (количество уроков) и `lessons` (уроки курса).

### Авторизация

Все эндпоинты закрыты по умолчанию (`IsAuthenticated`), кроме регистрации и получения токенов.
Заголовок запроса: `Authorization: Bearer <access>`. Access-токен живёт 60 минут, refresh — 7 дней.

```bash
curl -X POST http://localhost:8000/api/token/ -H "Content-Type: application/json" \
     -d '{"email": "anna@test.ru", "password": "Str0ng-pass!23"}'
```

### Модераторы

Модераторы — пользователи из группы `moderators`. Группа создаётся фикстурой:

```bash
python manage.py loaddata groups
```

Назначить модератора можно в админке (`/admin/`, пользователь → группы → `moderators`).
Модератор видит и редактирует любые курсы и уроки, но не может создавать и удалять их.

### Фильтры платежей: `/api/payments/`

- `?ordering=payment_date` — по возрастанию даты, `?ordering=-payment_date` — по убыванию (по умолчанию от новых к старым).
- `?paid_course=<id>` — фильтр по курсу.
- `?paid_lesson=<id>` — фильтр по уроку.
- `?payment_method=cash` или `transfer` — фильтр по способу оплаты.
- Фильтры можно комбинировать: `?paid_course=1&payment_method=transfer&ordering=-payment_date`.

### Тестовые данные

```bash
python manage.py loaddata groups payments
```

Фикстура `payments` содержит пользователей, курсы, уроки и платежи. Пользователи из неё без пароля,
чтобы войти, зарегистрируйте нового пользователя через `POST /api/users/`.

## Проверка в Postman

1. Запустите сервер.
2. Import → `postman_collection.json`.
3. Run collection: запросы идут по порядку и проверяют статусы. ID курса и урока подставляются сами.

Чтобы загрузить картинку: Body → form-data, поле `preview` с типом File, остальные поля текстом.

## Как устроено

- `users`: пользователь на `AbstractBaseUser` + `PermissionsMixin`, вход по email, поля `username` нет.
  Модель `Payment`: пользователь, дата оплаты, оплаченный курс или урок (ссылки на `materials`), сумма и способ оплаты.
- `materials`: модели `Course` и `Lesson`. Один курс содержит много уроков (`ForeignKey` в `Lesson`).
  При удалении курса удаляются и его уроки.
- Курс сделан на `ModelViewSet`, урок на `ListCreateAPIView` и `RetrieveUpdateDestroyAPIView`.
- Права: `users/permissions.py` — `IsModer`, `IsOwner`, `IsSelf`. Для ViewSet права задаются по action,
  для Generic-представлений — по методу запроса (лямбда-проверки `~IsModer`, `IsModer | IsOwner`).
