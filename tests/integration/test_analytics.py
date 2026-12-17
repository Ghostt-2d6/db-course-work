def test_analytics_top_movies_by_genre(seeded_client):
    resp = seeded_client.get(
        "/api/analytics/top-movies-by-genre",
        params={"min_votes": 2, "top_n": 3},
    )
    assert resp.status_code == 200
    rows = resp.json()
    assert len(rows) > 0
    assert all(row["votes_count"] >= 2 for row in rows)
    assert all(1 <= row["genre_rank"] <= 3 for row in rows)

    sci_fi_rows = [row for row in rows if row["genre_name"] == "Sci-Fi"]
    assert {row["genre_rank"] for row in sci_fi_rows} == {1, 2, 3}
    rank_1_titles = {row["title"] for row in sci_fi_rows if row["genre_rank"] == 1}
    assert {"Interstellar", "Dune: Part Two"}.issubset(rank_1_titles)


def test_analytics_user_activity_segments(seeded_client):
    resp = seeded_client.get(
        "/api/analytics/user-activity-segments",
        params={"min_ratings": 1},
    )
    assert resp.status_code == 200
    rows = resp.json()
    assert len(rows) == 7

    usernames = {row["username"] for row in rows}
    assert "archived_viewer" not in usernames  # soft-deleted user excluded

    tiers_by_user = {row["username"]: row["activity_tier"] for row in rows}
    assert tiers_by_user["serhii_cinema"] == "Cinephile"
    assert tiers_by_user["olena_film"] == "Cinephile"
    assert tiers_by_user["dmytro_critic"] == "Active"
    assert tiers_by_user["maksym_pop"] == "Casual"

    for row in rows:
        expected_diff = round(row["avg_score"] - row["platform_avg_score"], 2)
        assert abs(row["score_diff_from_platform"] - expected_diff) <= 0.01


def test_analytics_director_eras(seeded_client):
    resp = seeded_client.get(
        "/api/analytics/director-eras",
        params={"min_ratings": 2},
    )
    assert resp.status_code == 200
    rows = resp.json()
    assert len(rows) > 0

    nolan_rows = [row for row in rows if row["director_name"] == "Christopher Nolan"]
    nolan_decades = {row["release_decade"] for row in nolan_rows}
    assert {2000, 2010, 2020}.issubset(nolan_decades)
    assert all(row["era_rank"] >= 1 for row in nolan_rows)
