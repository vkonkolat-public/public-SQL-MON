from werkzeug.security import check_password_hash, generate_password_hash

from sqlcenter import DuplicateUsernameError
from config import MAXIMUM_USERNAME_LENGTH, MAXIMUM_MONNAME_LENGTH, MAXIMUM_COMMENT_LENGTH, MINIMUM_PASSWORD_LENGTH, ALLOWED_STATS

class DuplicateUserError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class UnknownUserError(InvalidCredentialsError):
    pass


class InvalidPasswordError(InvalidCredentialsError):
    pass


class InvalidMonError(Exception):
    pass

class InvalidMonNameError(Exception):
    pass

class InvalidCommentError(Exception):
    pass

# Offers a service to validate strings.
class ValidationService:
    def __init__(self, sqlcenter):
        self.sqlcenter = sqlcenter

    def validate_username(self, username):
        if not username or len(username) > MAXIMUM_USERNAME_LENGTH:
            raise InvalidCredentialsError
        if not username.isalnum():
            raise InvalidCredentialsError

    def validate_password(self, password):
        # if not password or len(password) < MINIMUM_PASSWORD_LENGTH:
        #     raise InvalidCredentialsError
        if " " in password:
            raise InvalidCredentialsError

    def validate_mon_name(self, mon_name):
        if not mon_name or len(mon_name) > MAXIMUM_MONNAME_LENGTH:
            raise InvalidMonNameError
        if mon_name == "":
            raise InvalidMonNameError
        if not mon_name.replace(" ", "").isalnum():
            raise InvalidMonNameError

    def validate_comment(self, comment):
        if not comment or len(comment) > MAXIMUM_COMMENT_LENGTH:
            raise InvalidCommentError


class UserService:
    def __init__(self, sqlcenter):
        self.sqlcenter = sqlcenter
        self.validation_service = ValidationService(sqlcenter)

    def authenticate(self, username, password):
        rows = self.sqlcenter.get_user_by_username(username)
        if not rows:
            raise UnknownUserError

        user_id, password_hash = rows[0]
        if not check_password_hash(password_hash, password):
            raise InvalidPasswordError

        return user_id

    def register(self, username, password1, password2):
        if password1 != password2:
            raise InvalidCredentialsError

        self.validation_service.validate_username(username)
        self.validation_service.validate_password(password1)

        password_hash = generate_password_hash(password1)
        try:
            self.sqlcenter.create_user(username, password_hash)
        except DuplicateUsernameError as error:
            raise DuplicateUserError from error


# This service layer exists to keep logic and python out of SQLCenter and SQL out of app layer
class SQLMonService:
    ALLOWED_STATS = ALLOWED_STATS
    ALLOWED_STATES = ("Ready", "Training", "Resting")
        
    def __init__(self, sqlcenter):
        self.sqlcenter = sqlcenter
        self.validation_service = ValidationService(sqlcenter)

    def record_visit(self):
        self.sqlcenter.record_visit()
        rows = self.sqlcenter.get_visit_count()
        # Row factory makes it possible to use names instead of indexes:
        return int(rows[0][0]) if rows else 0

    def get_for_user(self, user_id):
        return self.sqlcenter.get_all_mons_for_user(user_id)

    def search_all(self, search_term=""):
        return self.sqlcenter.search_all_mons(search_term)

    def leave_comment(self, mon_id, user_id, comment):
        comment = comment.strip()
        self.validation_service.validate_comment(comment)
        if not self.sqlcenter.get_mon_data(mon_id):
            raise InvalidMonError
        self.sqlcenter.add_comment(mon_id, user_id, comment)

    def increase_stat(self, mon_id, user_id, stat):
        column = self.ALLOWED_STATS.get(stat)
        if column is None:
            raise InvalidMonError
        if not self.sqlcenter.owns_mon(mon_id, user_id):
            raise InvalidMonError
        self.sqlcenter.increase_mon_stat(mon_id, user_id, column)

    def set_state(self, mon_id, user_id, state):
        if state not in self.ALLOWED_STATES:
            raise InvalidMonError
        if not self.sqlcenter.owns_mon(mon_id, user_id):
            raise InvalidMonError
        self.sqlcenter.update_mon_state(mon_id, user_id, state)

    def delete(self, mon_id, user_id):
        if not self.sqlcenter.delete_mon_for_user(mon_id, user_id):
            raise InvalidMonError("SQL-MONia ei löydy tai se ei kuulu sinulle.")

    def get_owned_mon(self, mon_id, user_id):
        mon = self.sqlcenter.get_mon_for_user(mon_id, user_id)
        if mon is None:
            raise InvalidMonError("SQL-MONia ei löydy tai se ei kuulu sinulle.")
        return mon

    def update(self, mon_id, user_id, mon_name, vimma, sisu, kesto):
        self._validate_mon(mon_name, vimma, sisu, kesto)
        if not self.sqlcenter.update_mon_for_user(
            mon_id,
            user_id,
            mon_name,
            vimma,
            sisu,
            kesto,
        ):
            raise InvalidMonError("SQL-MONia ei löydy tai se ei kuulu sinulle.")

    # To clarify, creates a mon
    def create(self, user_id, mon_name, vimma, sisu, kesto):
        self._validate_mon(mon_name, vimma, sisu, kesto)
        self.sqlcenter.create_mon_for_user(user_id, mon_name, vimma, sisu, kesto)

    def _validate_mon(self, mon_name, vimma, sisu, kesto):
        if not mon_name or any(value < 0 for value in (vimma, sisu, kesto)):
            raise InvalidMonError("SQL-MONin arvot eivät kelpaa.")
        self.validation_service.validate_mon_name(mon_name)


class FightService:
    def __init__(self, sqlcenter):
        self.sqlcenter = sqlcenter

    def get_ready_mons_for_user(self, user_id):
        return self.sqlcenter.get_ready_mons_for_user(user_id)

    def get_challenge_target(self, target_mon_id, challenger_user_id):
        target = self.sqlcenter.get_mon_with_owner_and_state(target_mon_id)
        if (
            target is None
            or target["user_id"] == challenger_user_id
            or target["state"] != "Ready"
        ):
            raise InvalidMonError
        return target

    def start_fight(self, challenger_mon_id, target_mon_id, challenger_user_id):
        challenger = self.sqlcenter.get_mon_with_owner_and_state(challenger_mon_id)
        target = self.get_challenge_target(target_mon_id, challenger_user_id)
        if (
            challenger is None
            or challenger["user_id"] != challenger_user_id
            or challenger["state"] != "Ready"
        ):
            raise InvalidMonError

        winner_mon_id = self.fight(challenger_mon_id, target_mon_id)
        if winner_mon_id == "draw":
            winner_owner_id = "draw"
        elif winner_mon_id == challenger_mon_id:
            winner_owner_id = challenger["user_id"]
        elif winner_mon_id == target_mon_id:
            winner_owner_id = target["user_id"]
        else:
            raise InvalidMonError

        self.sqlcenter.record_battle_result(
            challenger["user_id"],
            target["user_id"],
            winner_owner_id,
        )
        return challenger, target, winner_mon_id

    def fight(self, mon1_id, mon2_id):
        mon1_data = self.sqlcenter.get_mon_data(mon1_id)
        mon2_data = self.sqlcenter.get_mon_data(mon2_id)

        if not mon1_data or not mon2_data:
            raise InvalidMonError

        # Sum of stats determines the winner as a test
        mon1_score = mon1_data[0]["vimma"] + mon1_data[0]["sisu"] + mon1_data[0]["kesto"]
        mon2_score = mon2_data[0]["vimma"] + mon2_data[0]["sisu"] + mon2_data[0]["kesto"]

        if mon1_score > mon2_score:
            return mon1_id
        elif mon2_score > mon1_score:
            return mon2_id
        else:
            return "draw"