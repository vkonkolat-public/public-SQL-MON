# Sisäänrakennetut kirjastot
import sqlite3
from pathlib import Path

# Omat importit
import db

# TODO: These are subject to change, abstract them now before your drunk next version does something silly
USER_SQL_FIELDS = (
    "id",
    "username",
    "password_hash",
    "wins",
    "draws",
    "losses",
)
MON_SQL_FIELDS = ("id", "mon_name", "vimma", "sisu", "kesto", "user_id")
USER_STR = ", ".join(USER_SQL_FIELDS)
MON_STR = ", ".join(MON_SQL_FIELDS)

# This class exists solely to give a unique message in a specific case, it certainly goes around
class DuplicateUsernameError(Exception):
    pass


# Muistio aivoille: Arvot laitettiin kysymysmerkin kautta. Nyt ne parametrisoidaan pakollisesti 
# jottei joku "ilkeä hacker" korvaa hakuehtoa arvolla "whoCares OR 42==42 [kommentoi loput]"
# Jolloin saadaan tyhmistä kyselyistä ulos vaikka SELECT * FROM users WHERE 42==42 [aina totta];
class SQLCenter:
    def __init__(self):
        self.db = db

    # User data operations
    def get_user_data(self, user_id):
        return self.db.query(
            f"SELECT {USER_STR} FROM users WHERE id = ?",
            [user_id],
        )

    def get_user_statistics(self, user_id):
        rows = self.db.query(
            "SELECT users.username, COUNT(mons.id) AS mon_count, "
            "users.wins, users.losses, users.draws "
            "FROM users LEFT JOIN mons ON mons.user_id = users.id "
            "WHERE users.id = ? "
            "GROUP BY users.id",
            [user_id],
        )
        return rows[0] if rows else None

    def get_user_by_username(self, username):
        return self.db.query(
            "SELECT id, password_hash FROM users WHERE username = ?",
            [username],
        )

    def get_ready_mons_for_user(self, user_id):
        return self.db.query(
            "SELECT mons.id, mons.mon_name, mons.vimma, mons.sisu, mons.kesto, "
            "mons.user_id, users.username AS owner_username, mon_state.state "
            "FROM mons "
            "JOIN users ON users.id = mons.user_id "
            "JOIN mon_state ON mon_state.mon_id = mons.id "
            "WHERE mons.user_id = ? AND mon_state.state = 'Ready' "
            "ORDER BY mons.id",
            [user_id],
        )

    def get_mon_with_owner_and_state(self, mon_id):
        rows = self.db.query(
            "SELECT mons.id, mons.mon_name, mons.vimma, mons.sisu, mons.kesto, "
            "mons.user_id, users.username AS owner_username, mon_state.state "
            "FROM mons "
            "JOIN users ON users.id = mons.user_id "
            "JOIN mon_state ON mon_state.mon_id = mons.id "
            "WHERE mons.id = ?",
            [mon_id],
        )
        return rows[0] if rows else None

    def record_battle_result(self, mon1_owner_id, mon2_owner_id, winner_owner_id):
        con = self.db.get_connection()
        try:
            with con:
                if winner_owner_id == "draw":
                    con.execute(
                        "UPDATE users SET draws = draws + 1 WHERE id IN (?, ?)",
                        [mon1_owner_id, mon2_owner_id],
                    )
                else:
                    loser_owner_id = (
                        mon2_owner_id
                        if winner_owner_id == mon1_owner_id
                        else mon1_owner_id
                    )
                    con.execute(
                        "UPDATE users SET wins = wins + 1 WHERE id = ?",
                        [winner_owner_id],
                    )
                    con.execute(
                        "UPDATE users SET losses = losses + 1 WHERE id = ?",
                        [loser_owner_id],
                    )
        finally:
            con.close()

    def create_user(self, username, password_hash):
        try:
            self.db.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                [username, password_hash],
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateUsernameError from error

    # Record relic, definitely keeping on the front page.
    def record_visit(self):
        self.db.execute(
            "INSERT INTO visit_counter (visited_at) VALUES (datetime('now'))"
        )

    def get_visit_count(self):
        return self.db.query("SELECT COUNT(*) FROM visit_counter")

    # Mon data operations
    # Keep in mind these are services not data
    def get_mon_data(self, mon_id):
        return self.db.query(
            f"SELECT {MON_STR} FROM mons WHERE id = ?",
            [mon_id],
        )


    def get_all_mons_for_user(self, user_id):
        return self.db.query(
            "SELECT mons.*, mon_state.state "
            "FROM mons JOIN mon_state ON mon_state.mon_id = mons.id "
            "WHERE mons.user_id = ?",
            [user_id],
        )

    def search_all_mons(self, search_term=""):
        sql = (
            "SELECT mons.id, mons.mon_name, mons.vimma, mons.sisu, mons.kesto, "
            "mons.user_id, users.username AS owner_username, mon_state.state "
            "FROM mons JOIN users ON users.id = mons.user_id"
            " JOIN mon_state ON mon_state.mon_id = mons.id"
        )
        params = []
        if search_term:
            sql += " WHERE mons.mon_name LIKE ? OR users.username LIKE ?"
            search_pattern = f"%{search_term}%"
            params.extend((search_pattern, search_pattern))
        sql += " ORDER BY mons.id"
        return self.db.query(sql, params)

    def owns_mon(self, mon_id, user_id):
        result = self.db.query(
            "SELECT id FROM mons WHERE id = ? AND user_id = ?",
            [mon_id, user_id],
        )
        return bool(result)

    # This is currently increasing by one and exposes some vulnerabilities if the mon doesn't exist
    # Rework later for balnances and such
    # The logic itself should be moved to service: Get current integer, add one, set new value.
    def increase_mon_stat(self, mon_id, user_id, stat_column):
        self.db.execute(
            f"UPDATE mons SET {stat_column} = COALESCE({stat_column}, 0) + 1 "
            "WHERE id = ? AND user_id = ?",
            [mon_id, user_id],
        )

    # TODO: Double check the exists clause
    # Yeah it's on the higher servive layer too. remove before final frontier methinks
    def update_mon_state(self, mon_id, user_id, state):
        self.db.execute(
            "UPDATE mon_state SET state = ? "
            "WHERE mon_id = ? AND EXISTS ("
            "SELECT 1 FROM mons WHERE mons.id = mon_state.mon_id AND mons.user_id = ?"
            ")",
            [state, mon_id, user_id],
        )

    # TODO: Definitely abstract these default stats/fields somehwere
    def create_mon_for_user(self, user_id, mon_name, vimma, sisu, kesto):
        self.db.execute(
            "INSERT INTO mons (user_id, mon_name, vimma, sisu, kesto) "
            "VALUES (?, ?, ?, ?, ?)",
            [user_id, mon_name, vimma, sisu, kesto],
        )

    def get_comments_for_mon(self, mon_id):
        return self.db.query(
            "SELECT users.username, mon_comments.comment "
            "FROM mon_comments "
            "JOIN users ON users.id = mon_comments.user_id "
            "WHERE mon_comments.mon_id = ? "
            "ORDER BY mon_comments.id",
            [mon_id],
        )

    def add_comment(self, mon_id, user_id, comment):
        self.db.execute(
            "INSERT INTO mon_comments (mon_id, user_id, comment) "
            "VALUES (?, ?, ?)",
            [mon_id, user_id, comment],
        )

    # Be pretty fucking careful with this one, remember to make extra prompt page for any html page referring to his
    # Sensitive operation. Yeah. The user shouldn't be allowed to call this under any circumstances outside testing or debug mode. 
    # 2026-12-07 DEPR: But kept around in a blind pursuit of firepower
    def wipe_database(self):
        for sql in (
            "DELETE FROM fights",
            "DELETE FROM past_combatants",
            "DELETE FROM mons",
            "DELETE FROM users",
            "DELETE FROM visit_counter",
        ):
            self.db.vexecute(sql)

    def create_schema(self):
        con = self.db.get_connection()
        try:
            schema_path = Path(__file__).resolve().parent / "schema.sql"
            con.executescript(schema_path.read_text(encoding="utf-8"))
        finally:
            con.close()
