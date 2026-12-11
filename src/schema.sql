
DROP TABLE IF EXISTS fights;
DROP TABLE IF EXISTS past_combatants;
DROP TABLE IF EXISTS mon_state;
DROP TABLE IF EXISTS mon_comments;
DROP TABLE IF EXISTS mons;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS visit_counter;


CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    wins INTEGER NOT NULL DEFAULT 0,
    draws INTEGER NOT NULL DEFAULT 0,
    losses INTEGER NOT NULL DEFAULT 0
);

--in equivalent terms these could be carpets a person is trying to sell online, stats are prices etc.
--Stat names are standins for ATK, DEF and HP.
CREATE TABLE mons (
    id INTEGER PRIMARY KEY,
    mon_name TEXT NOT NULL,
    vimma INTEGER,
    sisu INTEGER,
    kesto INTEGER,
    user_id INTEGER REFERENCES users ON DELETE CASCADE
);

CREATE TABLE mon_comments (
    id INTEGER PRIMARY KEY,
    mon_id INTEGER NOT NULL REFERENCES mons ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users ON DELETE CASCADE,
    comment TEXT NOT NULL CHECK (length(trim(comment)) BETWEEN 1 AND 500)
);

CREATE TABLE mon_state (
    id INTEGER PRIMARY KEY,
    mon_id INTEGER NOT NULL UNIQUE REFERENCES mons ON DELETE CASCADE,
    state TEXT NOT NULL DEFAULT 'Resting'
        CHECK (state IN ('Ready', 'Training', 'Resting')),
    title TEXT,
    content TEXT
);

--This bad boy is an automated trigger
--Included for learning purpoes
CREATE TRIGGER set_initial_mon_state
AFTER INSERT ON mons
BEGIN
    INSERT INTO mon_state (mon_id) VALUES (NEW.id);
END;

-- Visit counter fro course material because why not
CREATE TABLE visit_counter (
    id INTEGER PRIMARY KEY,
    visited_at INTEGER DEFAULT CURRENT_TIMESTAMP
);