# BookingDj

Проект бронирования номеров отеля на Django + Django REST Framework + PostgreSQL.

## Стек

- Python 3.12, Django, Django REST Framework
- PostgreSQL 16
- uv manager
- Docker / Docker Compose
- pytest + pytest-django 
- structlog 

## Запуск через Docker Compose
### 1. Склонировать репозиторий

```bash
git clone https://github.com/Romchekkai/Bookingdj.git
cd Bookingdj
```

### 2. Создать файл окружения

```bash
cp .env.example .env
```

Готовый `.env`:

```
DB_NAME=bookingdb
DB_USER=postgres
DB_PASSWORD=change_me
DB_HOST=db # связь с docker-compose.yml
DB_PORT=5432
```

### 3. Собрать и запустить контейнеры

```bash
docker-compose up --build
```

При первом запуске автоматически:
- поднимется контейнер с PostgreSQL;
- применятся миграции Django;
- запустится сервер по адресу `http://localhost:8000`.

Лог:

```
Watching for file changes with StatReloader
```

-> Cервер готов принимать запросы.

### 4. Остановка

```bash
docker-compose down
```

Чтобы удалить и данные базы (полный сброс окружения):

```bash
docker-compose down -v
```

## ⚠️ Порядок заполнения данных перед началом работы

База данных после разворачивания пустая. Часть эндпоинтов (в первую очередь создание бронирований) **требует, чтобы в базе уже существовали пользователи, типы комнат и сами номера отеля** — они ссылаются друг на друга по ID. Перед тем как пробовать создавать бронирования или добавлять номера вручную, выполните автогенерацию тестовых данных строго в следующем порядке:

### Шаг 1. Сгенерировать пользователей Count - Число генерируемых пользователей

```
POST http://localhost:8000/users/generate_users/
Content-Type: application/json

{
    "count": 5
}

curl -X POST -H "Content-Type: application/json" -d '{"count": 5}' http://localhost:8000/users/generate_users/
```

### Шаг 2. Сгенерировать типы комнат

```
POST http://localhost:8000/hotels/generate_room_types/

curl -X POST http://localhost:8000/hotels/generate_room_types/
```

### Шаг 3. Сгенерировать номера отеля "count": n - число генерируемых строк

```
POST http://localhost:8000/hotels/rooms/generate/
Content-Type: application/json

{
    "count": 10
}

curl -X POST -H "Content-Type: application/json" -d '{"count": 10}' http://localhost:8000/hotels/rooms/generate/
```
После Шаг 2. Можно добавлять номера отелей в ручную: (room_type может быть 1, 2 или 3)

```
POST http://localhost:8000/hotels/rooms/create/
Content-Type: application/json

{
    "number": 10,
    "room_type": 1,
    "cost_per_night": 1000
}

curl -X POST -H "Content-Type: application/json" -d '{
    "number": 10,
    "room_type": 1,
    "cost_per_night": 1000
}' http://localhost:8000/hotels/rooms/create/
```

### Только теперь можно:

- создавать бронирования (`POST /booking/booking/`) — 'uuid-пользователя можно взять в ответе сервера с Шаг 1.'
```
curl -X POST -H "Content-Type: application/json" -d '{
    "user_id": "<uuid-пользователя>",
    "date_in": "2026-09-10",
    "date_out": "2026-09-15",
    "room_numbers": [10]
}' http://localhost:8000/booking/booking/
```
- смотреть списки и сортировать
```
curl http://localhost:8000/booking/booking/list/

curl http://localhost:8000/booking/booking/room/10/

curl "http://localhost:8000/hotels/rooms/?ordering=cost_per_night"
curl "http://localhost:8000/hotels/rooms/?ordering=-created_at"
```

- удалять 
```
curl -X DELETE http://localhost:8000/hotels/rooms/<uuid-номера отеля>/
```

Если пропустить этот порядок, запросы будут возвращать `400 Bad Request` с сообщением о том, что переданный `user_id` / `room_type` / `room_ids` не существует в базе.

> Пути эндпоинтов приведены по неймингу, использовавшемуся при разработке. Если в `config/urls.py` префиксы отличаются — ориентируйтесь на реальные пути оттуда, порядок действий (пользователи → типы комнат → номера → брони) остаётся тем же.

## Основные эндпоинты

### Пользователи

| Метод | Путь | Описание |
|---|---|---|
| POST | `/users/generate_users/` | Сгенерировать N тестовых пользователей (в ответе — их `id`, нужен для создания брони) |

### Типы комнат

| Метод | Путь | Описание |
|---|---|---|
| GET | `/hotels/room_types/` | Список типов комнат (в ответе — их `type_id`, нужен для создания номера) |
| POST | `/hotels/generate_room_types/` | Сгенерировать типы комнат |

### Номера отеля

| Метод | Путь | Описание |
|---|---|---|
| GET | `/hotels/rooms/` | Список номеров отеля (сортировка: `?ordering=cost_per_night` / `?ordering=-created_at`, по возрастанию и убыванию) |
| POST | `/hotels/rooms/create/` | Добавить номер отеля. Тело: `number`, `room_type` (значение `type_id`, не UUID), `cost_per_night`, `is_available`, `photo` |
| POST | `/hotels/rooms/generate/` | Сгенерировать номера отеля (типы комнат должны быть созданы заранее) |
| DELETE | `/hotels/rooms/<uuid:pk>/` | Удалить номер отеля и все его брони |

### Бронирования

| Метод | Путь | Описание |
|---|---|---|
| POST | `/booking/booking/` | Создать бронь. Тело: `user_id`, `date_in`, `date_out`, `room_numbers` (список **номеров** комнат, не UUID) |
| GET | `/booking/booking/list/` | Список всех броней (сортировка по дате создания) |
| GET | `/booking/booking/room/<int:room_number>/` | Список броней конкретного номера **по его number**, отсортированы по дате заезда |
| DELETE | `/booking/booking/<uuid:pk>/` | Удалить бронь |

## Запуск тестов

Тесты внутри контейнера:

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

