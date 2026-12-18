# Інформаційна система моніторингу користувацьких оцінок фільмів

Індивідуальна курсова робота з дисципліни «Бази даних».  
Автор: Зазуля В. І., група ІМ-55 ([Ghostt-2d6](https://github.com/Ghostt-2d6)).

## Предметна область

Бекенд-додаток керує каталогом фільмів, жанрів, режисерів, акторів, користувацьких оцінок та списків перегляду (`WATCH_LATER` і `WATCHED`). Схема бази даних продовжує модель із лабораторних робіт №1–3: таблиці переведено в 3НФ, додано аудит змін оцінок (`rating_history`), м'яке видалення користувачів (`deleted_at`) і контроль конкурентного оновлення через оптимістичне (`version`) та песимістичне (`SELECT ... FOR UPDATE`) блокування.

## Технологічний стек

- Мова: Python 3.12
- Вебфреймворк: FastAPI, Uvicorn, Pydantic v2 (`pydantic-settings`)
- База даних: PostgreSQL 17 (`postgres:17-alpine`)
- ORM та міграції: SQLAlchemy 2.0, psycopg2, Alembic
- Безпека паролів: bcrypt
- Тестування: pytest, pytest-cov, httpx (`TestClient`)
- Інфраструктура: Docker Compose, pgAdmin 4

## Структура проєкту

```text
db-course-work/
├── docker-compose.yml          # PostgreSQL (main + test), pgAdmin 4, FastAPI app
├── Dockerfile                  # Образ Python 3.12 для додатку
├── alembic.ini                 # Конфігурація Alembic
├── pyproject.toml              # Налаштування pytest і coverage
├── requirements.txt            # Залежності Python
├── .env.example                # Шаблон змінних середовища
├── README.md                   # Основна документація
├── EXECUTION_GUIDE.md          # Шпаргалка для запуску та захисту
├── docs/
│   ├── schema.md               # ER-діаграма (Mermaid) і опис схеми БД
│   └── queries.md              # Складні аналітичні SQL-запити з прикладами виводу
├── migrations/
│   ├── env.py
│   └── versions/
│       ├── 001_initial_schema.py
│       └── 002_add_indexes.py
├── pgadmin/
│   └── servers.json            # Попередньо налаштовані підключення до БД
├── scripts/
│   ├── seed.sql                # Ідемпотентні демо-дані (SQL)
│   └── seed.py                 # Обгортка для запуску seed.sql через SQLAlchemy
├── src/
│   ├── main.py                 # Точка входу FastAPI та /health
│   ├── core/                   # Конфігурація, винятки, bcrypt, валідатори
│   ├── db/                     # DeclarativeBase, engine, SessionLocal, get_db
│   ├── models/                 # ORM-моделі SQLAlchemy 2.0
│   ├── schemas/                # Pydantic-схеми запитів і відповідей
│   ├── repositories/           # Шар доступу до даних і аналітичний SQL
│   ├── services/               # Бізнес-логіка та керування транзакціями
│   └── api/                    # REST-роутери та глобальні обробники помилок
└── tests/
    ├── conftest.py             # Ізольована тестова БД і TRUNCATE між тестами
    ├── unit/                   # Модульні тести валідаторів та безпеки
    └── integration/            # Інтеграційні тести CRUD, rollback, race condition, аналітики
```

## Швидкий запуск (Windows PowerShell + Docker)

1. Клонуйте репозиторій і створіть `.env`:
```powershell
git clone https://github.com/Ghostt-2d6/db-course-work.git
Set-Location db-course-work
Copy-Item .env.example .env
```

2. Підніміть контейнери (`postgres`, `postgres_test`, `pgadmin`, `app`):
```powershell
docker compose up -d --build
```

3. Застосуйте міграції Alembic та завантажте демо-дані:
```powershell
docker compose exec app alembic upgrade head
docker compose exec app python -m scripts.seed
```

4. Перевірте стан сервісів:
- Swagger UI: http://localhost:8000/docs
- Healthcheck: http://localhost:8000/health
- pgAdmin 4: http://localhost:5050 (`admin@movies.local` / `admin_pass`)

### Локальний запуск без контейнера `app` (опціонально)

Якщо потрібно запускати міграції або тести через локальний Python 3.12+:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATABASE_URL = "postgresql+psycopg2://movie_admin:movie_secret_pass@localhost:5432/movie_monitoring"
$env:TEST_DATABASE_URL = "postgresql+psycopg2://movie_test_admin:movie_test_pass@localhost:5433/movie_monitoring_test"
alembic upgrade head
python -m scripts.seed
uvicorn src.main:app --reload
```

## Запуск тестів

Тести використовують окремий контейнер `postgres_test` (`TEST_DATABASE_URL`) і не змінюють дані в основній БД `movie_monitoring`.

Запустити всі тести з підрахунком покриття (фактичне покриття `src`: 94%):
```powershell
docker compose exec app pytest --cov=src --cov-report=term-missing
```

Запустити окремий тестовий файл:
```powershell
docker compose exec app pytest tests/integration/test_ratings_concurrency.py
docker compose exec app pytest tests/integration/test_analytics.py
docker compose exec app pytest tests/unit/test_validators.py
```

## Приклади API-запитів

### 1. Створення фільму з жанрами, режисерами та акторами (транзакційно)
```powershell
$body = @{
    title = "Tenet"
    release_year = 2020
    duration_minutes = 150
    synopsis = "Time inversion espionage thriller."
    genre_ids = @(1, 2, 4)
    director_ids = @(1)
    actors = @(@{ person_id = 9; role_name = "Guest" })
} | ConvertTo-Json -Depth 4

Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/movies" -ContentType "application/json" -Body $body
```

### 2. Фільтрація, пошук і вибірка за режисером
```powershell
Invoke-RestMethod "http://localhost:8000/api/movies?genre_name=Sci-Fi&year_from=2015&sort_by=release_year&sort_order=desc&limit=5&offset=0"
Invoke-RestMethod "http://localhost:8000/api/movies/search?q=wormhole"
Invoke-RestMethod "http://localhost:8000/api/movies/by-person?person_name=Christopher%20Nolan&role_type=director"
```

### 3. Оновлення оцінки з optimistic locking та перегляд історії змін
```powershell
$updateBody = @{
    score = 9
    review_text = "Rewatched in IMAX."
    expected_version = 1
} | ConvertTo-Json

Invoke-RestMethod -Method Put -Uri "http://localhost:8000/api/ratings/2" -ContentType "application/json" -Body $updateBody
Invoke-RestMethod "http://localhost:8000/api/ratings/2/history"
```

### 4. Аналітичні запити
```powershell
Invoke-RestMethod "http://localhost:8000/api/analytics/top-movies-by-genre?min_votes=2&top_n=3"
Invoke-RestMethod "http://localhost:8000/api/analytics/user-activity-segments"
Invoke-RestMethod "http://localhost:8000/api/analytics/director-eras?min_ratings=2"
```

## Додаткова документація

- [docs/schema.md](docs/schema.md) — ER-діаграма, структура всіх 10 таблиць, обмеження, індекси та обґрунтування проєктних рішень.
- [docs/queries.md](docs/queries.md) — бізнес-питання, повний SQL, розбір логіки та фактичні результати 3 аналітичних запитів.
- [EXECUTION_GUIDE.md](EXECUTION_GUIDE.md) — покроковий сценарій перевірки та захисту роботи.
