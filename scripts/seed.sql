-- Demo seed data for Movie Rating & Watchlist Monitoring System
-- Preserves continuity with Lab 2 & Lab 3 (serhii_cinema, Oppenheimer, Christopher Nolan, Drama)
-- Idempotent: safe to run multiple times without creating duplicates.

BEGIN;

-- 1. Genres
INSERT INTO genres (genre_id, name) VALUES
    (1, 'Sci-Fi'),
    (2, 'Action'),
    (3, 'Drama'),
    (4, 'Thriller'),
    (5, 'Crime'),
    (6, 'Comedy'),
    (7, 'Animation'),
    (8, 'Biography')
ON CONFLICT (genre_id) DO NOTHING;

-- 2. Persons (Directors & Actors)
INSERT INTO persons (person_id, full_name, birth_date) VALUES
    (1,  'Christopher Nolan',   '1970-07-30'),
    (2,  'Denis Villeneuve',    '1967-10-03'),
    (3,  'Quentin Tarantino',   '1963-03-27'),
    (4,  'Martin Scorsese',     '1942-11-17'),
    (5,  'Hayao Miyazaki',      '1941-01-05'),
    (6,  'Bong Joon-ho',        '1969-09-14'),
    (7,  'Frank Darabont',      '1959-01-28'),
    (8,  'Damien Chazelle',     '1985-01-19'),
    (9,  'Cillian Murphy',      '1976-05-25'),
    (10, 'Leonardo DiCaprio',   '1974-11-11'),
    (11, 'Matthew McConaughey', '1969-11-04'),
    (12, 'Christian Bale',      '1974-01-30'),
    (13, 'Timothee Chalamet',   '1995-12-27'),
    (14, 'Ryan Gosling',        '1980-11-12'),
    (15, 'Amy Adams',           '1974-08-20'),
    (16, 'Song Kang-ho',        '1967-01-17'),
    (17, 'Morgan Freeman',      '1937-06-01'),
    (18, 'Robert De Niro',      '1943-08-17')
ON CONFLICT (person_id) DO NOTHING;

-- 3. Users (7 active users + 1 soft-deleted user for historical analytics)
INSERT INTO users (user_id, username, email, password_hash, created_at, deleted_at) VALUES
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', 'serhii_cinema',   'serhii@example.com',   '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '120 days', NULL),
    ('11111111-1111-4111-8111-111111111101', 'olena_film',      'olena@example.com',    '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '110 days', NULL),
    ('11111111-1111-4111-8111-111111111102', 'dmytro_critic',   'dmytro@example.com',   '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '95 days',  NULL),
    ('11111111-1111-4111-8111-111111111103', 'iryna_watch',     'iryna@example.com',    '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '80 days',  NULL),
    ('11111111-1111-4111-8111-111111111104', 'andrii_sci',      'andrii@example.com',   '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '65 days',  NULL),
    ('11111111-1111-4111-8111-111111111105', 'kateryna_art',    'kateryna@example.com', '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '45 days',  NULL),
    ('11111111-1111-4111-8111-111111111106', 'maksym_pop',      'maksym@example.com',   '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '30 days',  NULL),
    ('11111111-1111-4111-8111-111111111107', 'archived_viewer', 'archived@example.com', '$2b$12$LJ3m4ys3Lk0TSwHfY9v7Oe6xQ5k2s7x2R4p9k1m3n5q7r9t1v3x5y', NOW() - INTERVAL '150 days', NOW() - INTERVAL '15 days')
ON CONFLICT (user_id) DO NOTHING;

-- 4. Movies (14 titles across 1990s, 2000s, 2010s, 2020s)
INSERT INTO movies (movie_id, title, release_year, duration_minutes, synopsis, poster_url, version) VALUES
    ('b56fc10b-58cc-4372-a567-0e02b2c3d483', 'Oppenheimer',              2023, 180, 'The story of American scientist J. Robert Oppenheimer and his role in the Manhattan Project.', 'https://example.com/oppenheimer.jpg', 1),
    ('22222222-2222-4222-8222-222222222201', 'Inception',                2010, 148, 'A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea.', 'https://example.com/inception.jpg', 1),
    ('22222222-2222-4222-8222-222222222202', 'Interstellar',             2014, 169, 'A team of explorers travels through a wormhole in space in an attempt to ensure humanity''s survival.', 'https://example.com/interstellar.jpg', 1),
    ('22222222-2222-4222-8222-222222222203', 'The Dark Knight',          2008, 152, 'Batman faces the Joker, a criminal mastermind who plunges Gotham City into anarchy.', 'https://example.com/dark_knight.jpg', 1),
    ('22222222-2222-4222-8222-222222222204', 'Dune',                     2021, 155, 'Paul Atreides travels to the dangerous desert planet Arrakis to secure the future of his family and people.', 'https://example.com/dune.jpg', 1),
    ('22222222-2222-4222-8222-222222222205', 'Dune: Part Two',           2024, 166, 'Paul Atreides unites with the Fremen while on a warpath of revenge against the conspirators who destroyed his family.', 'https://example.com/dune2.jpg', 1),
    ('22222222-2222-4222-8222-222222222206', 'Arrival',                  2016, 116, 'A linguist works with the military to communicate with alien lifeforms after twelve mysterious spacecraft appear.', 'https://example.com/arrival.jpg', 1),
    ('22222222-2222-4222-8222-222222222207', 'Blade Runner 2049',        2017, 164, 'A young blade runner''s discovery of a long-buried secret leads him to track down former blade runner Rick Deckard.', 'https://example.com/br2049.jpg', 1),
    ('22222222-2222-4222-8222-222222222208', 'Pulp Fiction',             1994, 154, 'The lives of two mob hitmen, a boxer, a gangster and his wife intertwine in four tales of violence and redemption.', 'https://example.com/pulp_fiction.jpg', 1),
    ('22222222-2222-4222-8222-222222222209', 'Goodfellas',               1990, 146, 'The story of Henry Hill and his life in the mafia, covering his relationship with his wife and mob partners.', 'https://example.com/goodfellas.jpg', 1),
    ('22222222-2222-4222-8222-222222222210', 'The Wolf of Wall Street',  2013, 180, 'Based on the true story of Jordan Belfort, from his rise to a wealthy stockbroker to his fall involving crime and corruption.', 'https://example.com/wolf_wall_street.jpg', 1),
    ('22222222-2222-4222-8222-222222222211', 'Spirited Away',            2001, 125, 'During her family''s move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by spirits and witches.', 'https://example.com/spirited_away.jpg', 1),
    ('22222222-2222-4222-8222-222222222212', 'Parasite',                 2019, 132, 'Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.', 'https://example.com/parasite.jpg', 1),
    ('22222222-2222-4222-8222-222222222213', 'The Shawshank Redemption', 1994, 142, 'Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.', 'https://example.com/shawshank.jpg', 1)
ON CONFLICT (movie_id) DO NOTHING;

-- 5. Movie-Genre Associations
INSERT INTO movie_genres (movie_id, genre_id) VALUES
    ('b56fc10b-58cc-4372-a567-0e02b2c3d483', 3), -- Oppenheimer: Drama
    ('b56fc10b-58cc-4372-a567-0e02b2c3d483', 8), -- Oppenheimer: Biography
    ('22222222-2222-4222-8222-222222222201', 1), -- Inception: Sci-Fi
    ('22222222-2222-4222-8222-222222222201', 2), -- Inception: Action
    ('22222222-2222-4222-8222-222222222201', 4), -- Inception: Thriller
    ('22222222-2222-4222-8222-222222222202', 1), -- Interstellar: Sci-Fi
    ('22222222-2222-4222-8222-222222222202', 3), -- Interstellar: Drama
    ('22222222-2222-4222-8222-222222222203', 2), -- The Dark Knight: Action
    ('22222222-2222-4222-8222-222222222203', 4), -- The Dark Knight: Thriller
    ('22222222-2222-4222-8222-222222222203', 5), -- The Dark Knight: Crime
    ('22222222-2222-4222-8222-222222222204', 1), -- Dune: Sci-Fi
    ('22222222-2222-4222-8222-222222222204', 2), -- Dune: Action
    ('22222222-2222-4222-8222-222222222204', 3), -- Dune: Drama
    ('22222222-2222-4222-8222-222222222205', 1), -- Dune: Part Two: Sci-Fi
    ('22222222-2222-4222-8222-222222222205', 2), -- Dune: Part Two: Action
    ('22222222-2222-4222-8222-222222222205', 3), -- Dune: Part Two: Drama
    ('22222222-2222-4222-8222-222222222206', 1), -- Arrival: Sci-Fi
    ('22222222-2222-4222-8222-222222222206', 3), -- Arrival: Drama
    ('22222222-2222-4222-8222-222222222207', 1), -- Blade Runner 2049: Sci-Fi
    ('22222222-2222-4222-8222-222222222207', 4), -- Blade Runner 2049: Thriller
    ('22222222-2222-4222-8222-222222222208', 3), -- Pulp Fiction: Drama
    ('22222222-2222-4222-8222-222222222208', 5), -- Pulp Fiction: Crime
    ('22222222-2222-4222-8222-222222222209', 3), -- Goodfellas: Drama
    ('22222222-2222-4222-8222-222222222209', 5), -- Goodfellas: Crime
    ('22222222-2222-4222-8222-222222222209', 8), -- Goodfellas: Biography
    ('22222222-2222-4222-8222-222222222210', 5), -- The Wolf of Wall Street: Crime
    ('22222222-2222-4222-8222-222222222210', 6), -- The Wolf of Wall Street: Comedy
    ('22222222-2222-4222-8222-222222222210', 8), -- The Wolf of Wall Street: Biography
    ('22222222-2222-4222-8222-222222222211', 7), -- Spirited Away: Animation
    ('22222222-2222-4222-8222-222222222211', 3), -- Spirited Away: Drama
    ('22222222-2222-4222-8222-222222222212', 3), -- Parasite: Drama
    ('22222222-2222-4222-8222-222222222212', 4), -- Parasite: Thriller
    ('22222222-2222-4222-8222-222222222212', 6), -- Parasite: Comedy
    ('22222222-2222-4222-8222-222222222213', 3)  -- The Shawshank Redemption: Drama
ON CONFLICT (movie_id, genre_id) DO NOTHING;

-- 6. Movie-Director Associations
INSERT INTO movie_directors (movie_id, person_id) VALUES
    ('b56fc10b-58cc-4372-a567-0e02b2c3d483', 1), -- Oppenheimer -> Christopher Nolan
    ('22222222-2222-4222-8222-222222222201', 1), -- Inception -> Christopher Nolan
    ('22222222-2222-4222-8222-222222222202', 1), -- Interstellar -> Christopher Nolan
    ('22222222-2222-4222-8222-222222222203', 1), -- The Dark Knight -> Christopher Nolan
    ('22222222-2222-4222-8222-222222222204', 2), -- Dune -> Denis Villeneuve
    ('22222222-2222-4222-8222-222222222205', 2), -- Dune: Part Two -> Denis Villeneuve
    ('22222222-2222-4222-8222-222222222206', 2), -- Arrival -> Denis Villeneuve
    ('22222222-2222-4222-8222-222222222207', 2), -- Blade Runner 2049 -> Denis Villeneuve
    ('22222222-2222-4222-8222-222222222208', 3), -- Pulp Fiction -> Quentin Tarantino
    ('22222222-2222-4222-8222-222222222209', 4), -- Goodfellas -> Martin Scorsese
    ('22222222-2222-4222-8222-222222222210', 4), -- The Wolf of Wall Street -> Martin Scorsese
    ('22222222-2222-4222-8222-222222222211', 5), -- Spirited Away -> Hayao Miyazaki
    ('22222222-2222-4222-8222-222222222212', 6), -- Parasite -> Bong Joon-ho
    ('22222222-2222-4222-8222-222222222213', 7)  -- The Shawshank Redemption -> Frank Darabont
ON CONFLICT (movie_id, person_id) DO NOTHING;

-- 7. Movie-Actor Associations
INSERT INTO movie_actors (movie_id, person_id, role_name) VALUES
    ('b56fc10b-58cc-4372-a567-0e02b2c3d483', 9,  'J. Robert Oppenheimer'),
    ('22222222-2222-4222-8222-222222222201', 10, 'Dom Cobb'),
    ('22222222-2222-4222-8222-222222222201', 9,  'Robert Fischer'),
    ('22222222-2222-4222-8222-222222222202', 11, 'Joseph Cooper'),
    ('22222222-2222-4222-8222-222222222203', 12, 'Bruce Wayne / Batman'),
    ('22222222-2222-4222-8222-222222222203', 9,  'Dr. Jonathan Crane'),
    ('22222222-2222-4222-8222-222222222204', 13, 'Paul Atreides'),
    ('22222222-2222-4222-8222-222222222205', 13, 'Paul Atreides'),
    ('22222222-2222-4222-8222-222222222206', 15, 'Louise Banks'),
    ('22222222-2222-4222-8222-222222222207', 14, 'Officer K'),
    ('22222222-2222-4222-8222-222222222209', 18, 'James Conway'),
    ('22222222-2222-4222-8222-222222222210', 10, 'Jordan Belfort'),
    ('22222222-2222-4222-8222-222222222212', 16, 'Kim Ki-taek'),
    ('22222222-2222-4222-8222-222222222213', 17, 'Ellis Boyd Redding')
ON CONFLICT (movie_id, person_id) DO NOTHING;

-- 8. Ratings (48 ratings across users and decades for meaningful analytical queries)
INSERT INTO ratings (user_id, movie_id, score, review_text, version, rated_at) VALUES
    -- serhii_cinema (12 ratings -> Cinephile)
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', 'b56fc10b-58cc-4372-a567-0e02b2c3d483', 10, 'Monumental historical drama with unforgettable sound design.', 2, NOW() - INTERVAL '25 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222201', 9,  'Clever layered storytelling and crisp pacing.', 1, NOW() - INTERVAL '90 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222202', 10, 'Emotional sci-fi masterpiece.', 2, NOW() - INTERVAL '85 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222203', 10, 'Gold standard for superhero thrillers.', 1, NOW() - INTERVAL '80 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222204', 8,  'Breathtaking world-building, ends mid-arc.', 1, NOW() - INTERVAL '70 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222205', 9,  'Grand payoff to the first chapter.', 1, NOW() - INTERVAL '20 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222206', 9,  'Smart, restrained first-contact drama.', 1, NOW() - INTERVAL '60 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222207', 8,  'Gorgeous cinematography and atmosphere.', 1, NOW() - INTERVAL '55 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222208', 9,  'Iconic dialogue and structure.', 1, NOW() - INTERVAL '50 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222209', 9,  'Relentless mob classic.', 1, NOW() - INTERVAL '45 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222212', 10, 'Sharp social satire with flawless tension.', 1, NOW() - INTERVAL '30 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222213', 10, 'Timeless story of hope.', 1, NOW() - INTERVAL '15 days'),

    -- olena_film (10 ratings -> Cinephile)
    ('11111111-1111-4111-8111-111111111101', 'b56fc10b-58cc-4372-a567-0e02b2c3d483', 9,  'Intense biographical portrait.', 1, NOW() - INTERVAL '22 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222201', 9,  'Still holds up on every rewatch.', 1, NOW() - INTERVAL '88 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222202', 9,  'Hans Zimmer score elevates every scene.', 1, NOW() - INTERVAL '82 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222205', 10, 'Best theater experience in years.', 1, NOW() - INTERVAL '18 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222206', 10, 'Deeply moving exploration of language and time.', 2, NOW() - INTERVAL '58 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222208', 8,  'Stylish and unpredictable.', 1, NOW() - INTERVAL '48 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222210', 8,  'Wild dark comedy, slightly long.', 1, NOW() - INTERVAL '40 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222211', 10, 'Pure animation magic.', 1, NOW() - INTERVAL '35 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222212', 9,  'Brilliant tonal shifts.', 1, NOW() - INTERVAL '28 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222213', 9,  'Classic drama.', 1, NOW() - INTERVAL '14 days'),

    -- dmytro_critic (7 ratings -> Active, stricter rater)
    ('11111111-1111-4111-8111-111111111102', 'b56fc10b-58cc-4372-a567-0e02b2c3d483', 8,  'Great craft, dense third act.', 2, NOW() - INTERVAL '21 days'),
    ('11111111-1111-4111-8111-111111111102', '22222222-2222-4222-8222-222222222203', 9,  'Tightly constructed crime thriller.', 1, NOW() - INTERVAL '75 days'),
    ('11111111-1111-4111-8111-111111111102', '22222222-2222-4222-8222-222222222204', 7,  'Visually grand, emotionally distant.', 1, NOW() - INTERVAL '65 days'),
    ('11111111-1111-4111-8111-111111111102', '22222222-2222-4222-8222-222222222207', 7,  'Slow burn, stunning frames.', 1, NOW() - INTERVAL '52 days'),
    ('11111111-1111-4111-8111-111111111102', '22222222-2222-4222-8222-222222222209', 9,  'Masterclass in editing.', 1, NOW() - INTERVAL '42 days'),
    ('11111111-1111-4111-8111-111111111102', '22222222-2222-4222-8222-222222222210', 7,  'Energetic but repetitive.', 1, NOW() - INTERVAL '33 days'),
    ('11111111-1111-4111-8111-111111111102', '22222222-2222-4222-8222-222222222212', 9,  'Deserved every award.', 1, NOW() - INTERVAL '19 days'),

    -- iryna_watch (6 ratings -> Active)
    ('11111111-1111-4111-8111-111111111103', '22222222-2222-4222-8222-222222222201', 8,  'Fun puzzle movie.', 1, NOW() - INTERVAL '68 days'),
    ('11111111-1111-4111-8111-111111111103', '22222222-2222-4222-8222-222222222202', 9,  'Cried at the ending.', 1, NOW() - INTERVAL '62 days'),
    ('11111111-1111-4111-8111-111111111103', '22222222-2222-4222-8222-222222222206', 8,  'Thoughtful sci-fi.', 1, NOW() - INTERVAL '44 days'),
    ('11111111-1111-4111-8111-111111111103', '22222222-2222-4222-8222-222222222211', 9,  'Imaginative and heartwarming.', 1, NOW() - INTERVAL '31 days'),
    ('11111111-1111-4111-8111-111111111103', '22222222-2222-4222-8222-222222222212', 9,  'Unforgettable twists.', 1, NOW() - INTERVAL '20 days'),
    ('11111111-1111-4111-8111-111111111103', '22222222-2222-4222-8222-222222222213', 10, 'My all-time favorite drama.', 1, NOW() - INTERVAL '10 days'),

    -- andrii_sci (5 ratings -> Active)
    ('11111111-1111-4111-8111-111111111104', '22222222-2222-4222-8222-222222222201', 10, 'Mind-bending concept.', 1, NOW() - INTERVAL '59 days'),
    ('11111111-1111-4111-8111-111111111104', '22222222-2222-4222-8222-222222222204', 9,  'Epic scale.', 1, NOW() - INTERVAL '50 days'),
    ('11111111-1111-4111-8111-111111111104', '22222222-2222-4222-8222-222222222205', 9,  'Incredible sandworm sequence.', 1, NOW() - INTERVAL '16 days'),
    ('11111111-1111-4111-8111-111111111104', '22222222-2222-4222-8222-222222222207', 9,  'Peak cyberpunk aesthetics.', 2, NOW() - INTERVAL '38 days'),
    ('11111111-1111-4111-8111-111111111104', '22222222-2222-4222-8222-222222222203', 9,  'Heath Ledger steals the show.', 1, NOW() - INTERVAL '27 days'),

    -- kateryna_art (3 ratings -> Casual)
    ('11111111-1111-4111-8111-111111111105', '22222222-2222-4222-8222-222222222211', 10, 'Hand-drawn perfection.', 1, NOW() - INTERVAL '34 days'),
    ('11111111-1111-4111-8111-111111111105', '22222222-2222-4222-8222-222222222208', 8,  'Sharp soundtrack and humor.', 1, NOW() - INTERVAL '24 days'),
    ('11111111-1111-4111-8111-111111111105', '22222222-2222-4222-8222-222222222209', 8,  'Gripping narration.', 1, NOW() - INTERVAL '12 days'),

    -- maksym_pop (2 ratings -> Casual)
    ('11111111-1111-4111-8111-111111111106', '22222222-2222-4222-8222-222222222210', 9,  'Hilarious and chaotic.', 1, NOW() - INTERVAL '17 days'),
    ('11111111-1111-4111-8111-111111111106', 'b56fc10b-58cc-4372-a567-0e02b2c3d483', 7,  'Very dialogue-heavy, strong acting.', 1, NOW() - INTERVAL '8 days'),

    -- archived_viewer (3 historical ratings kept after soft delete)
    ('11111111-1111-4111-8111-111111111107', '22222222-2222-4222-8222-222222222208', 9,  'A 90s milestone.', 1, NOW() - INTERVAL '130 days'),
    ('11111111-1111-4111-8111-111111111107', '22222222-2222-4222-8222-222222222213', 9,  'Superb ending.', 1, NOW() - INTERVAL '125 days'),
    ('11111111-1111-4111-8111-111111111107', '22222222-2222-4222-8222-222222222203', 8,  'Great action set pieces.', 1, NOW() - INTERVAL '115 days')
ON CONFLICT (user_id, movie_id) DO NOTHING;

-- 9. Rating History (audit log for ratings that were revised to version = 2)
INSERT INTO rating_history (rating_id, user_id, movie_id, old_score, new_score, changed_at)
SELECT r.rating_id, r.user_id, r.movie_id, v.old_score, r.score, r.rated_at
FROM (
    VALUES
        ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55'::uuid, 'b56fc10b-58cc-4372-a567-0e02b2c3d483'::uuid, 9::smallint),
        ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55'::uuid, '22222222-2222-4222-8222-222222222202'::uuid, 9::smallint),
        ('11111111-1111-4111-8111-111111111101'::uuid, '22222222-2222-4222-8222-222222222206'::uuid, 9::smallint),
        ('11111111-1111-4111-8111-111111111102'::uuid, 'b56fc10b-58cc-4372-a567-0e02b2c3d483'::uuid, 7::smallint),
        ('11111111-1111-4111-8111-111111111104'::uuid, '22222222-2222-4222-8222-222222222207'::uuid, 8::smallint)
) AS v(user_id, movie_id, old_score)
JOIN ratings r
  ON r.user_id = v.user_id AND r.movie_id = v.movie_id
WHERE NOT EXISTS (
    SELECT 1
    FROM rating_history rh
    WHERE rh.rating_id = r.rating_id
      AND rh.old_score = v.old_score
      AND rh.new_score = r.score
);

-- 10. User Movie Statuses (WATCHED for rated titles + WATCH_LATER queue)
INSERT INTO user_movie_statuses (user_id, movie_id, status, updated_at)
SELECT user_id, movie_id, 'WATCHED', rated_at
FROM ratings
ON CONFLICT (user_id, movie_id) DO NOTHING;

INSERT INTO user_movie_statuses (user_id, movie_id, status, updated_at) VALUES
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222210', 'WATCH_LATER', NOW() - INTERVAL '5 days'),
    ('e45ebc99-9c0b-4ef8-bb6d-6bb9bd380a55', '22222222-2222-4222-8222-222222222211', 'WATCH_LATER', NOW() - INTERVAL '3 days'),
    ('11111111-1111-4111-8111-111111111101', '22222222-2222-4222-8222-222222222207', 'WATCH_LATER', NOW() - INTERVAL '6 days'),
    ('11111111-1111-4111-8111-111111111102', '22222222-2222-4222-8222-222222222205', 'WATCH_LATER', NOW() - INTERVAL '4 days'),
    ('11111111-1111-4111-8111-111111111103', 'b56fc10b-58cc-4372-a567-0e02b2c3d483', 'WATCH_LATER', NOW() - INTERVAL '2 days'),
    ('11111111-1111-4111-8111-111111111104', '22222222-2222-4222-8222-222222222206', 'WATCH_LATER', NOW() - INTERVAL '7 days'),
    ('11111111-1111-4111-8111-111111111105', '22222222-2222-4222-8222-222222222212', 'WATCH_LATER', NOW() - INTERVAL '1 day'),
    ('11111111-1111-4111-8111-111111111106', '22222222-2222-4222-8222-222222222201', 'WATCH_LATER', NOW() - INTERVAL '2 days')
ON CONFLICT (user_id, movie_id) DO NOTHING;

-- 11. Synchronize identity sequences after explicit IDs
SELECT setval(pg_get_serial_sequence('genres', 'genre_id'), COALESCE((SELECT MAX(genre_id) FROM genres), 1), true);
SELECT setval(pg_get_serial_sequence('persons', 'person_id'), COALESCE((SELECT MAX(person_id) FROM persons), 1), true);
SELECT setval(pg_get_serial_sequence('ratings', 'rating_id'), COALESCE((SELECT MAX(rating_id) FROM ratings), 1), true);
SELECT setval(pg_get_serial_sequence('rating_history', 'history_id'), COALESCE((SELECT MAX(history_id) FROM rating_history), 1), true);
SELECT setval(pg_get_serial_sequence('user_movie_statuses', 'status_id'), COALESCE((SELECT MAX(status_id) FROM user_movie_statuses), 1), true);

COMMIT;
