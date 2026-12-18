# Шпаргалка для запуску, перевірки та захисту проєкту (Windows PowerShell)

Цей файл зводить в одному місці команди для розгортання проєкту з нуля, прогону тестів та демонстрації всіх вимог курсової роботи на захисті.

## 1. Запуск середовища з нуля

```powershell
Set-Location d:\stuff\lr\db1\db-course-work
Copy-Item .env.example .env -ErrorAction SilentlyContinue
docker compose up -d --build
docker compose ps
```

Застосування міграцій Alembic і наповнення демо-даними:
```powershell
docker compose exec app alembic upgrade head
docker compose exec app alembic current
docker compose exec app python -m scripts.seed
```

Перевірка доступності API:
```powershell
Invoke-RestMethod http://localhost:8000/health
```

## 2. Точки входу для демонстрації

- Swagger UI: http://localhost:8000/docs
- pgAdmin 4: http://localhost:5050
  - Логін: `admin@movies.local`
  - Пароль: `admin_pass`
  - Пароль основної БД (`Movie Monitoring DB (Main)`): `movie_secret_pass`
  - Пароль тестової БД (`Movie Monitoring DB (Test)`): `movie_test_pass`

## 3. Прогін тестів і покриття

Усі тести (unit + integration + rollback + race condition + analytics):
```powershell
docker compose exec app pytest --cov=src --cov-report=term-missing
```

Окремі групи тестів:
```powershell
docker compose exec app pytest tests/unit/test_validators.py
docker compose exec app pytest tests/integration/test_movies_crud.py
docker compose exec app pytest tests/integration/test_users_and_statuses.py
docker compose exec app pytest tests/integration/test_ratings_concurrency.py
docker compose exec app pytest tests/integration/test_analytics.py
```

## 4. Сценарії для демонстрації на захисті

### А. Транзакційне створення фільму та ROLLBACK
- У Swagger UI викличте `POST /api/movies` із валідними `genre_ids: [1, 3]`, `director_ids: [1]`. Відповідь: `201 Created` із повним деревом зв'язків.
- Повторіть `POST /api/movies` з неіснуючим `genre_ids: [1, 999]`. Відповідь: `400 Bad Request`, у таблицях `movies` і `movie_genres` не створюється жодного рядка.

### Б. Optimistic locking та аудит у `rating_history`
- Викличте `PUT /api/ratings/2` із `expected_version: 1` і новим балом `score: 10`. Відповідь: `200 OK` з `version: 2`.
- Повторіть той самий запит із застарілим `expected_version: 1`. Відповідь: `409 Conflict`.
- Викличте `GET /api/ratings/2/history`, щоб побачити запис зі старим і новим балом.

### В. Pessimistic locking (`SELECT ... FOR UPDATE`)
- Викличте `PATCH /api/users/e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55/statuses/22222222-2222-4222-8222-222222222210` із тілом `{"status": "WATCHED", "score": 9}`. В одній транзакції оновлюється статус і створюється оцінка.

### Г. Soft delete та Hard delete (`CASCADE`)
- Soft delete: `DELETE /api/users/{user_id}` повертає `204`. Після цього `GET /api/users/{user_id}` повертає `404`, але оцінки користувача залишаються в `ratings` (перевіряється у pgAdmin 4).
- Hard delete: `DELETE /api/movies/{movie_id}` повертає `204` і каскадно видаляє зв'язані рядки з `movie_genres`, `movie_directors`, `movie_actors`, `ratings`, `rating_history`, `user_movie_statuses`.

### Ґ. Аналітичні запити
```powershell
Invoke-RestMethod "http://localhost:8000/api/analytics/top-movies-by-genre?min_votes=2&top_n=3" | Format-Table genre_name, genre_rank, title, avg_score, votes_count
Invoke-RestMethod "http://localhost:8000/api/analytics/user-activity-segments" | Format-Table username, activity_tier, ratings_count, avg_score, score_diff_from_platform
Invoke-RestMethod "http://localhost:8000/api/analytics/director-eras?min_ratings=2" | Format-Table release_decade, era_rank, director_name, movies_count, avg_score
```

## 5. Повне скидання БД до чистого демо-стану

Якщо під час демонстрації ви видаляли або змінювали дані і хочете повернути початковий стан:
```powershell
docker compose exec app alembic downgrade base
docker compose exec app alembic upgrade head
docker compose exec app python -m scripts.seed
```

Зупинити контейнери (зі збереженням даних у volume):
```powershell
docker compose down
```

Зупинити й очистити всі volumes:
```powershell
docker compose down -v
```
