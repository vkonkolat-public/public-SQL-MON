--Alkudroppailu jos tulee tarve alustaa tietokanta kokonaan uudestaan

DROP TABLE IF EXISTS fights;
DROP TABLE IF EXISTS past_combatants;
DROP TABLE IF EXISTS mon_state;
DROP TABLE IF EXISTS mon_comments;
DROP TABLE IF EXISTS mons;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS visit_counter;


--PRAGMA foreign_keys=ON; --enforce foreign key constraints tyyliset hommat hoituvat funktiokutsujen tasolla
-- NOT NULL seems like a good thing to put in at this level
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    wins INTEGER NOT NULL DEFAULT 0,
    draws INTEGER NOT NULL DEFAULT 0,
    losses INTEGER NOT NULL DEFAULT 0
);

--three stats for now. Vimma, sisu and kesto roughly translate to ATK, DEF and HP. Integers obviously nothing fancy.
--Battles between invidual monsters are roughly simple and deterministic for now TODO: look into rand with consistent seed values and seed value storage in fights table
--in equivalents terms these could be carpets a person is trying to sell online, stats are prices etc.
-- IMPORTANT: Expand to include "VISIBILITY STATUS" that can be set by others and fullfills that one requirement for assignment 2026-12-6 remanded "mon_state"
CREATE TABLE mons (
    id INTEGER PRIMARY KEY,
    mon_name TEXT NOT NULL,
    vimma INTEGER,
    sisu INTEGER,
    kesto INTEGER,
    user_id INTEGER REFERENCES users ON DELETE CASCADE
);

-- I think this is checked on three levels now. Gonna be pain in the ass to c hange it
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

--Tämä paha poika on testitriggeri. Kun mon luodaan sille ilmestyy toiseen tauluun rivi jolle on annettu default state
--Tämä uusi tech pitää tietyt operaatiot tietokantatasolla
CREATE TRIGGER set_initial_mon_state
AFTER INSERT ON mons
BEGIN
    INSERT INTO mon_state (mon_id) VALUES (NEW.id);
END;

--user_id references owners of the mons, not the mons themselves
--optimisation with persistent same combatants indexing?
--past combatants rows are created the moment a fight is executed in the code
--in real world terms, these roughly correspond to a log of a person's actions, or the bidding history in a auction app
CREATE TABLE past_combatants (
    id INTEGER PRIMARY KEY,
    past_mon_name TEXT NOT NULL,
    vimma INTEGER,  
    sisu INTEGER,
    kesto INTEGER,
    user_id INTEGER REFERENCES users ON DELETE CASCADE
);

--SQL-MONs in past might have different stats
--winner_id should be calculated out runtime, debug tracking
--Possible expansion of using fight_date as a seed value for number generation. Also shows the importance of database anti-tampering measures and integrity checks
--representation of a battle log, IRL equivalent would be something like chatting history 
--regarding a car on sale with or invidual messages on a message board, or a log of a person's actions in an auction app
CREATE TABLE fights (
    id INTEGER PRIMARY KEY,
    mon1_owner_id INTEGER REFERENCES users ON DELETE CASCADE,
    mon2_owner_id INTEGER REFERENCES users ON DELETE CASCADE,
    mon1_id INTEGER REFERENCES past_combatants ON DELETE CASCADE,
    mon2_id INTEGER REFERENCES past_combatants ON DELETE CASCADE,
    winner_id INTEGER REFERENCES past_combatants ON DELETE CASCADE,
    fight_date INTEGER DEFAULT CURRENT_TIMESTAMP
);


-- Visit counter fro course material because why not
CREATE TABLE visit_counter (
    id INTEGER PRIMARY KEY,
    visited_at INTEGER DEFAULT CURRENT_TIMESTAMP
);