# BookingDj

Учебный проект бронирования номеров отеля на Django + Django REST Framework + PostgreSQL.

## Стек

- Python 3.12, Django, Django REST Framework
- PostgreSQL 16
- uv (управление зависимостями)
- Docker / Docker Compose
- pytest + pytest-django (тесты)
- structlog (логирование)

## Быстрый запуск через Docker Compose

Это самый простой способ развернуть проект — не нужно ставить Python, PostgreSQL или что-либо ещё вручную, всё поднимается в контейнерах.

### 1. Склонировать репозиторий

```bash
git clone <ссылка-на-репозиторий>
cd Bookingdj
```

### 2. Создать файл окружения

```bash
cp .env.example .env
```

При желании отредактируйте `.env` (по умолчанию значения уже рабочие для локального запуска):

```
DB_NAME=bookingdb
DB_USER=postgres
DB_PASSWORD=change_me
DB_HOST=db
DB_PORT=5432
```

> `DB_HOST=db` — обязательное значение для запуска через Docker Compose (имя сервиса базы данных в `docker-compose.yml`). Менять его не нужно.

### 3. Собрать и запустить контейнеры

```bash
docker-compose up --build
```

При первом запуске автоматически:
- поднимется контейнер с PostgreSQL;
- применятся миграции Django;
- запустится сервер по адресу `http://localhost:8000`.

Дождитесь в логах строки:

```
Watching for file changes with StatReloader
```

Это означает, что сервер готов принимать запросы.

### 4. Остановка

```bash
docker-compose down
```

Чтобы удалить и данные базы (полный сброс окружения):

```bash
docker-compose down -v
```

## ⚠️ Важно: порядок заполнения данных перед началом работы

База данных после разворачивания пустая. Часть эндпоинтов (в первую очередь создание бронирований) **требует, чтобы в базе уже существовали пользователи, типы комнат и сами номера отеля** — они ссылаются друг на друга по ID. Перед тем как пробовать создавать бронирования или добавлять номера вручную, выполните автогенерацию тестовых данных строго в следующем порядке:

### Шаг 1. Сгенерировать пользователей

```
POST http://localhost:8000/api/users/generate/
Content-Type: application/json

{
    "count": 5
}
```

### Шаг 2. Сгенерировать типы комнат

```
POST http://localhost:8000/api/hotels/generate_room_types/
```

### Шаг 3. Сгенерировать номера отеля

Выполняется **после** шага 2 — каждому номеру нужен существующий тип комнаты (`room_type`).

```
POST http://localhost:8000/api/hotels/rooms_generate/
Content-Type: application/json

{
    "count": 10
}
```

### Только теперь можно:

- создавать бронирования (`POST /api/booking/booking/`) — им нужны существующие `user_id` и `room_ids`;
- добавлять отдельные номера вручную (`POST /api/hotels/rooms/create/`) — им нужен существующий `room_type`;
- смотреть списки, сортировать, удалять и т.д.

Если пропустить этот порядок, запросы будут возвращать `400 Bad Request` с сообщением о том, что переданный `user_id` / `room_type` / `room_ids` не существует в базе.

> Пути эндпоинтов приведены по неймингу, использовавшемуся при разработке. Если в `config/urls.py` префиксы отличаются — ориентируйтесь на реальные пути оттуда, порядок действий (пользователи → типы комнат → номера → брони) остаётся тем же.

## Основные эндпоинты

### Пользователи

| Метод | Путь | Описание |
|---|---|---|
| POST | `/api/users/generate/` | Сгенерировать N тестовых пользователей |

### Типы комнат

| Метод | Путь | Описание |
|---|---|---|
| GET | `/api/hotels/room_types/` | Список типов комнат |
| POST | `/api/hotels/generate_room_types/` | Сгенерировать типы комнат |

### Номера отеля

| Метод | Путь | Описание |
|---|---|---|
| GET | `/api/hotels/rooms/` | Список номеров (сортировка: `?ordering=cost_per_night` / `?ordering=-created_at` и т.п.) |
| POST | `/api/hotels/rooms/create/` | Добавить номер отеля |
| POST | `/api/hotels/rooms_generate/` | Сгенерировать номера отеля |
| DELETE | `/api/hotels/rooms/<uuid:pk>/` | Удалить номер отеля и все его брони |

### Бронирования

| Метод | Путь | Описание |
|---|---|---|
| POST | `/api/booking/booking/` | Создать бронь |
| GET | `/api/booking/booking/list/` | Список всех броней (сортировка по дате создания) |
| GET | `/api/booking/booking/room/<uuid:room_id>/` | Список броней конкретного номера, сортировка по дате заезда |
| DELETE | `/api/booking/booking/<uuid:pk>/` | Удалить бронь |

## Запуск тестов

Тесты можно прогнать прямо внутри контейнера, без локальной установки Python:

```bash
docker-compose run --rm web uv run pytest --cov=apps --cov-report=term-missing --cov-fail-under=80
```

## Локальный запуск без Docker (для разработки)

1. Установить [uv](https://docs.astral.sh/uv/)
2. Установить зависимости:
   ```bash
   uv sync
   ```
3. Поднять локальный PostgreSQL и создать базу/пользователя вручную
4. Настроить `.env` с `DB_HOST=localhost`
5. Применить миграции:
   ```bash
   uv run python src/manage.py migrate
   ```
6. Запустить сервер:
   ```bash
   uv run python src/manage.py runserver
   ```

## Логирование

Логи пишутся через `structlog`. Хранилище логов переключается переменной `LOG_STORAGE_HANDLER` в `.env`:

```
LOG_STORAGE_HANDLER=file      # запись в logs/app.log (по умолчанию)
LOG_STORAGE_HANDLER=database  # запись в таблицу LogEntry
```

