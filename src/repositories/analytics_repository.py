from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session


class AnalyticsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_top_movies_by_genre(
        self,
        min_votes: int = 2,
        top_n: int = 3,
    ) -> list[dict]:
        """Query 1: Top-N movies per genre by average rating using CTE, HAVING, and DENSE_RANK."""
        sql = text(
            """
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
            """
        )
        rows = self.db.execute(
            sql,
            {"min_votes": min_votes, "top_n": top_n},
        ).mappings().all()
        return [dict(row) for row in rows]

    def get_user_activity_segments(self, min_ratings: int = 1) -> list[dict]:
        """Query 2: User activity segmentation with platform-wide average window function."""
        sql = text(
            """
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
            """
        )
        rows = self.db.execute(sql, {"min_ratings": min_ratings}).mappings().all()
        return [dict(row) for row in rows]

    def get_director_era_stats(self, min_ratings: int = 2) -> list[dict]:
        """Query 3: Director rankings and rating dynamics grouped by release decade."""
        sql = text(
            """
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
            """
        )
        rows = self.db.execute(sql, {"min_ratings": min_ratings}).mappings().all()
        return [dict(row) for row in rows]
