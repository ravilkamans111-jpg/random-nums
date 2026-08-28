# Random nums generator

Небольшой сервис генерации случайных чисел: **FastAPI** backend + **React (Vite)** frontend,
готовый к запуску через Docker Compose.

## Структура

```
.
├── src/                    # FastAPI-приложение
│   ├── main.py             # сборка app, CORS, обработчики ошибок
│   ├── core/
│   │   ├── config.py       # настройки (env APP_*)
│   │   ├── exceptions.py   # доменные ошибки (AppError и наследники)
│   │   └── handlers.py     # единый JSON-формат ошибок
│   ├── schemas/            # pydantic-модели запросов/ответов/ошибок
│   ├── services/           # генерация чисел + история (in-memory)
│   └── api/                # роутеры: /api/health, /api/v1/*
├── tests/                  # pytest
├── frontend/               # React + Vite SPA, nginx для продакшена
├── Dockerfile              # образ backend (multi-stage, uv, non-root)
├── docker-compose.yml      # api + web (nginx проксирует /api → api:8000)
└── .env.example
```

## Запуск через Docker

```bash
docker compose up --build
```

- Frontend: http://localhost:8080
- API-документация: http://localhost:8080/api/docs
- Health-check: http://localhost:8080/api/health

## Локальная разработка

Backend:

```bash
uv sync --all-groups
uv run uvicorn src.main:app --reload
```

Frontend (проксирует `/api` на `localhost:8000`):

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

Тесты:

```bash
uv run pytest
```

## API

| Метод  | Путь                       | Описание                                  |
|--------|----------------------------|-------------------------------------------|
| `GET`  | `/api/health`              | Статус сервиса                             |
| `POST` | `/api/v1/generate`         | Сгенерировать `count` чисел в `[from, to]` |
| `GET`  | `/api/v1/history`          | Последние генерации (in-memory)            |
| `GET`  | `/api/v1/history/latest`   | Последняя генерация (404, если пусто)      |
| `DELETE` | `/api/v1/history`        | Очистить историю                          |

### Пример

```bash
curl -X POST localhost:8080/api/v1/generate \
  -H 'Content-Type: application/json' \
  -d '{"num_from": 1, "num_to": 100, "count": 5}'
```

### Формат ошибок

Любая ошибка возвращается в едином виде:

```json
{ "error": { "code": "invalid_range", "message": "…", "detail": { } } }
```

| code                  | HTTP | Когда                                             |
|-----------------------|------|--------------------------------------------------|
| `validation_error`    | 422  | Тело запроса не проходит pydantic-валидацию       |
| `invalid_range`       | 422  | `num_to <= num_from`                              |
| `invalid_count`       | 422  | `count` вне диапазона `1..APP_MAX_COUNT`          |
| `bound_out_of_limits` | 422  | Границы вне `APP_MIN_BOUND..APP_MAX_BOUND`        |
| `history_empty`       | 404  | Запрошена последняя генерация, но история пуста   |
| `rate_limited`        | 429  | Превышен лимит запросов с одного IP               |
| `http_error`          | 4xx  | Прочие HTTP-ошибки (напр. 404 маршрута)           |
| `internal_error`      | 500  | Непойманное исключение (логируется на сервере)    |

## Конфигурация (env `APP_*`)

| Переменная            | По умолчанию | Назначение                          |
|-----------------------|--------------|-------------------------------------|
| `APP_DEBUG`           | `false`      | Уровень логов / debug FastAPI       |
| `APP_CORS_ORIGINS`    | `["http://localhost:5173", "http://localhost:8080"]` | JSON-массив разрешённых origin |
| `APP_MAX_COUNT`       | `1000`       | Максимум чисел за один запрос        |
| `APP_MIN_BOUND`       | `-1000000000`| Нижний предел значения               |
| `APP_MAX_BOUND`       | `1000000000` | Верхний предел значения              |
| `APP_HISTORY_SIZE`    | `50`         | Размер кольцевого буфера истории     |
| `APP_RATE_LIMIT_ENABLED` | `true`    | Включить per-IP лимит запросов       |
| `APP_RATE_LIMIT_PER_MINUTE` | `60`   | Запросов с одного IP в минуту        |
