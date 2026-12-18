# Документація складних аналітичних SQL-запитів

Усі аналітичні запити реалізовано у [src/repositories/analytics_repository.py](../src/repositories/analytics_repository.py) за допомогою параметризованого `sqlalchemy.text()`. Приклади виводу нижче отримано на демо-наборі з [scripts/seed.sql](../scripts/seed.sql) (48 оцінок, 14 фільмів, 8 користувачів, з яких 7 активні).

---

## Запит 1: Топ-3 фільми в кожному жанрі за середньою оцінкою

**API-ендпоїнт:** `GET /api/analytics/top-movies-by-genre?min_votes=2&top_n=3`

**Бізнес-питання:**  
Які фільми мають найвищі середні оцінки в кожному жанрі серед стрічок, що набрали статистично значущу кількість голосів (`min_votes`)?

### SQL-запит

```sql
WITH movie_genre_stats AS (
    SELECT
        g.name AS genre_name,
        m.movie_id,
        m.title,
        m.release_year,
        COUNT(r.rating_id) AS votes_count,
        ROUND(AVG(r.score)::numeric, 2) AS avg_score
    FROM movies m
    JOIN movie_genres mg ON m.movie_id = mg.movie_id
    JOIN genres g ON mg.genre_id = g.genre_id
    JOIN ratings r ON m.movie_id = r.movie_id
    GROUP BY g.genre_id, g.name, m.movie_id, m.title, m.release_year
    HAVING COUNT(r.rating_id) >= :min_votes
),
ranked_movies AS (
    SELECT
        genre_name,
        movie_id,
        title,
        release_year,
        votes_count,
        avg_score,
        DENSE_RANK() OVER (
            PARTITION BY genre_name
            ORDER BY avg_score DESC, votes_count DESC
        ) AS genre_rank
    FROM movie_genre_stats
)
SELECT
    genre_name,
    movie_id,
    title,
    release_year,
    votes_count,
    avg_score::float AS avg_score,
    genre_rank
FROM ranked_movies
WHERE genre_rank <= :top_n
ORDER BY genre_name ASC, genre_rank ASC, title ASC;
```

### Пояснення логіки

1. CTE `movie_genre_stats` об'єднує 4 таблиці (`movies`, `movie_genres`, `genres`, `ratings`) і рахує кількість голосів та середній бал для кожної пари `(жанр, фільм)`.
2. `HAVING COUNT(r.rating_id) >= :min_votes` відсіює фільми з одиничними випадковими оцінками.
3. CTE `ranked_movies` ранжує фільми всередині кожного жанру через `DENSE_RANK()`. При рівних `avg_score` і `votes_count` (наприклад, `Interstellar` і `Dune: Part Two` у `Sci-Fi`, де обидва мають `9.33` при 3 голосах) обидва фільми отримують ранг `1` без довільного відкидання одного з лідерів.
4. Зовнішній запит залишає позиції з `genre_rank <= :top_n`.

### Приклад виводу (фрагмент на демо-даних, `min_votes = 2`, `top_n = 3`)

| genre_name | title | release_year | votes_count | avg_score | genre_rank |
|------------|-------|--------------|-------------|-----------|------------|
| Action | Dune: Part Two | 2024 | 3 | 9.33 | 1 |
| Action | Inception | 2010 | 4 | 9.00 | 2 |
| Action | The Dark Knight | 2008 | 4 | 9.00 | 2 |
| Action | Dune | 2021 | 3 | 8.00 | 3 |
| Drama | Spirited Away | 2001 | 3 | 9.67 | 1 |
| Drama | The Shawshank Redemption | 1994 | 4 | 9.50 | 2 |
| Drama | Dune: Part Two | 2024 | 3 | 9.33 | 3 |
| Drama | Interstellar | 2014 | 3 | 9.33 | 3 |
| Sci-Fi | Dune: Part Two | 2024 | 3 | 9.33 | 1 |
| Sci-Fi | Interstellar | 2014 | 3 | 9.33 | 1 |
| Sci-Fi | Inception | 2010 | 4 | 9.00 | 2 |
| Sci-Fi | Arrival | 2016 | 3 | 9.00 | 3 |

---

## Запит 2: Сегментація та аналітика активності користувачів

**API-ендпоїнт:** `GET /api/analytics/user-activity-segments?min_ratings=1`

**Бізнес-питання:**  
Хто є найактивнішими користувачами системи, скільки фільмів вони мають у списках перегляду та наскільки суворо або лояльно вони оцінюють фільми відносно середнього по платформі?

### SQL-запит

```sql
WITH user_rating_stats AS (
    SELECT
        u.user_id,
        u.username,
        COUNT(r.rating_id) AS ratings_count,
        ROUND(AVG(r.score)::numeric, 2) AS avg_score,
        MIN(r.score) AS min_score,
        MAX(r.score) AS max_score
    FROM users u
    JOIN ratings r ON u.user_id = r.user_id
    WHERE u.deleted_at IS NULL
    GROUP BY u.user_id, u.username
    HAVING COUNT(r.rating_id) >= :min_ratings
),
user_status_stats AS (
    SELECT
        s.user_id,
        COUNT(*) FILTER (WHERE s.status = 'WATCHED') AS watched_count,
        COUNT(*) FILTER (WHERE s.status = 'WATCH_LATER') AS watch_later_count
    FROM user_movie_statuses s
    GROUP BY s.user_id
),
combined AS (
    SELECT
        urs.user_id,
        urs.username,
        urs.ratings_count,
        COALESCE(uss.watched_count, 0) AS watched_count,
        COALESCE(uss.watch_later_count, 0) AS watch_later_count,
        urs.avg_score,
        urs.min_score,
        urs.max_score,
        ROUND(AVG(urs.avg_score) OVER (), 2) AS platform_avg_score
    FROM user_rating_stats urs
    LEFT JOIN user_status_stats uss ON urs.user_id = uss.user_id
)
SELECT
    user_id,
    username,
    ratings_count,
    watched_count,
    watch_later_count,
    avg_score::float AS avg_score,
    min_score,
    max_score,
    platform_avg_score::float AS platform_avg_score,
    ROUND((avg_score - platform_avg_score)::numeric, 2)::float AS score_diff_from_platform,
    CASE
        WHEN ratings_count >= 10 THEN 'Cinephile'
        WHEN ratings_count >= 5 THEN 'Active'
        ELSE 'Casual'
    END AS activity_tier
FROM combined
ORDER BY ratings_count DESC, avg_score DESC, username ASC;
```

### Пояснення логіки

1. CTE `user_rating_stats` агрегує оцінки лише активних користувачів (`u.deleted_at IS NULL`), тому `archived_viewer` не потрапляє у звіт активності.
2. CTE `user_status_stats` окремо підраховує кількість записів `WATCHED` і `WATCH_LATER` за допомогою PostgreSQL-фільтра `COUNT(*) FILTER (WHERE ...)`. Окреме групування в двох CTE уникає декартового розмноження рядків при з'єднанні `ratings` та `user_movie_statuses`.
3. Віконна функція `AVG(urs.avg_score) OVER ()` обчислює середній бал по платформі без втрати рядків користувачів і дозволяє одразу порахувати відхилення `score_diff_from_platform`.
4. Конструкція `CASE` розподіляє користувачів на три сегменти: `Cinephile` (`>= 10` оцінок), `Active` (`5..9`) та `Casual` (`< 5`).

### Приклад виводу (демо-дані, `min_ratings = 1`)

| username | ratings_count | watched_count | watch_later_count | avg_score | min_score | max_score | platform_avg_score | score_diff_from_platform | activity_tier |
|----------|---------------|---------------|-------------------|-----------|-----------|-----------|--------------------|--------------------------|---------------|
| serhii_cinema | 12 | 12 | 2 | 9.25 | 8 | 10 | 8.72 | +0.53 | Cinephile |
| olena_film | 10 | 10 | 1 | 9.10 | 8 | 10 | 8.72 | +0.38 | Cinephile |
| dmytro_critic | 7 | 7 | 1 | 8.00 | 7 | 9 | 8.72 | -0.72 | Active |
| iryna_watch | 6 | 6 | 1 | 8.83 | 8 | 10 | 8.72 | +0.11 | Active |
| andrii_sci | 5 | 5 | 1 | 9.20 | 9 | 10 | 8.72 | +0.48 | Active |
| kateryna_art | 3 | 3 | 1 | 8.67 | 8 | 10 | 8.72 | -0.05 | Casual |
| maksym_pop | 2 | 2 | 1 | 8.00 | 7 | 9 | 8.72 | -0.72 | Casual |

---

## Запит 3: Рейтинг режисерів і динаміка оцінок за десятиліттями

**API-ендпоїнт:** `GET /api/analytics/director-eras?min_ratings=2`

**Бізнес-питання:**  
Які режисери отримують найвищі оцінки глядачів у межах кожного десятиліття випуску фільмів та як змінюються показники між епохами?

### SQL-запит

```sql
WITH director_decade_stats AS (
    SELECT
        p.person_id AS director_id,
        p.full_name AS director_name,
        (m.release_year / 10) * 10 AS release_decade,
        COUNT(DISTINCT m.movie_id) AS movies_count,
        COUNT(r.rating_id) AS total_ratings,
        ROUND(AVG(r.score)::numeric, 2) AS avg_score
    FROM persons p
    JOIN movie_directors md ON p.person_id = md.person_id
    JOIN movies m ON md.movie_id = m.movie_id
    JOIN ratings r ON m.movie_id = r.movie_id
    GROUP BY p.person_id, p.full_name, (m.release_year / 10) * 10
    HAVING COUNT(r.rating_id) >= :min_ratings
)
SELECT
    director_id,
    director_name,
    release_decade,
    movies_count,
    total_ratings,
    avg_score::float AS avg_score,
    RANK() OVER (
        PARTITION BY release_decade
        ORDER BY avg_score DESC, total_ratings DESC
    ) AS era_rank
FROM director_decade_stats
ORDER BY release_decade DESC, era_rank ASC, director_name ASC;
```

### Пояснення логіки

1. CTE `director_decade_stats` з'єднує 4 таблиці (`persons`, `movie_directors`, `movies`, `ratings`) та обчислює десятиліття цілочисельним діленням `(m.release_year / 10) * 10`.
2. `COUNT(DISTINCT m.movie_id)` рахує унікальну кількість фільмів режисера в межах десятиліття, а `COUNT(r.rating_id)` і `AVG(r.score)` — загальний обсяг і середній бал його оцінок.
3. Умова `HAVING COUNT(r.rating_id) >= :min_ratings` відфільтровує десятиліття з недостатньою кількістю голосів.
4. Віконна функція `RANK() OVER (PARTITION BY release_decade ORDER BY avg_score DESC, total_ratings DESC)` будує рейтинг режисерів окремо для кожної епохи.

### Приклад виводу (демо-дані, `min_ratings = 2`)

| release_decade | era_rank | director_name | movies_count | total_ratings | avg_score |
|----------------|----------|---------------|--------------|---------------|-----------|
| 2020 | 1 | Denis Villeneuve | 2 | 6 | 8.67 |
| 2020 | 2 | Christopher Nolan | 1 | 4 | 8.50 |
| 2010 | 1 | Bong Joon-ho | 1 | 4 | 9.25 |
| 2010 | 2 | Christopher Nolan | 2 | 7 | 9.14 |
| 2010 | 3 | Denis Villeneuve | 2 | 6 | 8.50 |
| 2010 | 4 | Martin Scorsese | 1 | 3 | 8.00 |
| 2000 | 1 | Hayao Miyazaki | 1 | 3 | 9.67 |
| 2000 | 2 | Christopher Nolan | 1 | 4 | 9.00 |
| 1990 | 1 | Frank Darabont | 1 | 4 | 9.50 |
| 1990 | 2 | Martin Scorsese | 1 | 3 | 8.67 |
| 1990 | 3 | Quentin Tarantino | 1 | 4 | 8.50 |
