CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title, char(9, 10, 13, 32))) > 0),
    genre TEXT NOT NULL CHECK (length(trim(genre, char(9, 10, 13, 32))) > 0),
    duration_minutes INTEGER NOT NULL
        CHECK (typeof(duration_minutes) = 'integer' AND duration_minutes > 0),
    description TEXT NOT NULL CHECK (length(trim(description, char(9, 10, 13, 32))) > 0),
    release_year INTEGER NOT NULL
        CHECK (typeof(release_year) = 'integer' AND release_year BETWEEN 1888 AND 2100),
    UNIQUE (title, release_year)
);

CREATE TABLE IF NOT EXISTS halls (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (length(trim(name, char(9, 10, 13, 32))) > 0)
);

CREATE TABLE IF NOT EXISTS seats (
    id INTEGER PRIMARY KEY,
    hall_id INTEGER NOT NULL REFERENCES halls(id),
    row_label TEXT NOT NULL
        CHECK (length(trim(row_label, char(9, 10, 13, 32))) > 0),
    seat_number INTEGER NOT NULL
        CHECK (typeof(seat_number) = 'integer' AND seat_number > 0),
    UNIQUE (hall_id, row_label, seat_number),
    UNIQUE (id, hall_id)
);

CREATE TABLE IF NOT EXISTS screenings (
    id INTEGER PRIMARY KEY,
    movie_id INTEGER NOT NULL REFERENCES movies(id),
    hall_id INTEGER NOT NULL REFERENCES halls(id),
    starts_at TEXT NOT NULL CHECK (length(trim(starts_at, char(9, 10, 13, 32))) > 0),
    price_kurus INTEGER NOT NULL
        CHECK (typeof(price_kurus) = 'integer' AND price_kurus >= 0),
    UNIQUE (hall_id, starts_at),
    UNIQUE (id, hall_id)
);

CREATE INDEX IF NOT EXISTS screenings_by_movie_and_time
    ON screenings (movie_id, starts_at);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    screening_id INTEGER NOT NULL,
    seat_id INTEGER NOT NULL,
    hall_id INTEGER NOT NULL,
    confirmation_code TEXT NOT NULL UNIQUE
        CHECK (length(trim(confirmation_code, char(9, 10, 13, 32))) > 0),
    user_id INTEGER REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'cancelled')),
    cancelled_by INTEGER REFERENCES users(id),
    cancelled_at TEXT,
    cancellation_note TEXT,
    FOREIGN KEY (screening_id, hall_id) REFERENCES screenings (id, hall_id),
    FOREIGN KEY (seat_id, hall_id) REFERENCES seats (id, hall_id)
);

CREATE UNIQUE INDEX IF NOT EXISTS bookings_one_active_per_seat
    ON bookings (screening_id, seat_id) WHERE status = 'active';

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    username_key TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'viewer' CHECK (role IN ('viewer', 'admin'))
);
