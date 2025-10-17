## Проект: Aiohttp CRUD + PostgreSQL (async SQLAlchemy)

### Описание
Асинхронный HTTP‑сервер на `aiohttp` с CRUD для пользователей и объявлений. Данные хранятся в PostgreSQL, доступ через `SQLAlchemy 2` с драйвером `asyncpg`.

### Стек
- aiohttp
- SQLAlchemy 2 (async)
- asyncpg
- bcrypt (хеширование паролей)
- PostgreSQL (Docker)

### Требования
- Python 3.11+
- Docker + Docker Compose (для локальной БД)

### Установка
```bash
cd Aiohttp
pip install -r requirements.txt
```

### База данных
Запуск Postgres в Docker (порт на хосте 5431):
```bash
docker compose up -d
```

Переменные окружения (значения по умолчанию заданы в `models.py`):
- `POSTGRES_HOST=localhost`
- `POSTGRES_PORT=5431`
- `POSTGRES_USER=user`
- `POSTGRES_PASSWORD=12345678`
- `POSTGRES_DB=netology`

Подключение в DBeaver:
- Host: `localhost`
- Port: `5431`
- DB: `netology`
- User/Password: `user` / `12345678`
- JDBC‑URL: `jdbc:postgresql://localhost:5431/netology?user=user&password=12345678`

### Запуск сервера
```bash
python server.py
```
Сервер стартует на `http://0.0.0.0:8080`.

При старте выполняется автоматическое создание таблиц (см. `init_orm()`).

### Эндпоинты
Префикс отсутствует; все пути от корня.

- Пользователи
  - `POST /users` — создать пользователя
    - Тело: `{ "name": "Имя", "password": "Пароль" }`
    - Ответ: `{ "id": <int> }`
  - `GET /users/{user_id}` — получить пользователя
    - Ответ: `{ id, name, registration_time }`
  - `PATCH /users/{user_id}` — частичное обновление
    - Тело: `{ "name"?: str, "password"?: str }`
    - Ответ: `{ "id": <int> }`
  - `DELETE /users/{user_id}` — удалить пользователя
    - Ответ: `{ "status": "Пользователь удален" }`

- Объявления
  - `POST /ads` — создать объявление
    - Тело: `{ "title": str, "description": str, "owner_id": int }`
    - Ответ: `{ id, title, description, created_at, owner_id }`
  - `GET /ads/{ad_id}` — получить объявление
  - `PATCH /ads/{ad_id}` — обновить `title` и/или `description`
  - `DELETE /ads/{ad_id}` — удалить объявление

Примечание: trailing slash имеет значение. Используйте `/ads`, а не `/ads/`.

### Примеры cURL
```bash
# создать пользователя
curl -s -X POST http://localhost:8080/users \
  -H 'Content-Type: application/json' \
  -d '{"name":"alice","password":"secret"}'

# получить пользователя
curl -s http://localhost:8080/users/1

# создать объявление (предполагается, что пользователь с id=1 существует)
curl -s -X POST http://localhost:8080/ads \
  -H 'Content-Type: application/json' \
  -d '{"title":"Куплю ноутбук","description":"любой","owner_id":1}'

# обновить объявление
curl -s -X PATCH http://localhost:8080/ads/1 \
  -H 'Content-Type: application/json' \
  -d '{"title":"Продам ноутбук"}'

# удалить объявление
curl -s -X DELETE http://localhost:8080/ads/1
```
### Стиль кода
Код приведён к PEP 8, используются аннотации типов и явные ответы JSON.


