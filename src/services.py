from werkzeug.security import check_password_hash, generate_password_hash

from sqlcenter import DuplicateUsernameError
from config import MAXIMUM_USERNAME_LENGTH, MAXIMUM_MONNAME_LENGTH, MAXIMUM_COMMENT_LENGTH, MINIMUM_PASSWORD_LENGTH, ALLOWED_STATS


# Hook these up to a custom page on app.py or handle at appropriate levels and code points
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


class InvalidCommentError(Exception):
    pass

# Offers a service for validating user input for several categories
# General input to be extra sure, no whitespaces, no special characters, no emojis, alphanumeric only
# Usernames are allowed to bo be alphanumeric and underscores
# passwirds are kind of required to have special characters later in the dev cycles but no whitespace there either
# Mon names should be alphanumeric but allow spaces like "Mikko the Terrible" or "Mikko the Great 2.0"
# But the length of the usernames and monsters should be capped. Limits not yet decided, TODO: make a config file to
# draw these values from.




# Offers a service to validate strings. Expect either True or an exception.
class ValidationService:
    def __init__(self, sqlcenter):
        self.sqlcenter = sqlcenter

    def validate_fight_status(self, status):
        # TODO: to be implemented. Essentially databasequeries can a mon fight
        pass

    def validate_username(self, username):
        if not username or len(username) > MAXIMUM_USERNAME_LENGTH:
            raise InvalidCredentialsError
        if not username.isalnum():
            raise InvalidCredentialsError
        return True

    def validate_password(self, password):
        # TODO: Implement smartly later
        # if not password or len(password) < MINUMUM_PASSWORD_LENGTH:
        #     raise InvalidCredentialsError
        if " " in password:
            raise InvalidCredentialsError
        return True

    # Muistio arvostelijalle: nimen "Mikko the Great 2.0" on ehdottomasti oltava sallittu"
    # Tapetaan kuitenkin kaikki yritykset joissa on muita erikoismerttekjä kuin välilyönti, piste tai alaviiva ()
    def validate_mon_name(self, mon_name):
        if not mon_name or len(mon_name) > MAXIMUM_MONNAME_LENGTH:
            raise InvalidMonError
        if mon_name == "":
            raise InvalidMonError
        if not mon_name.replace(" ", "").isalnum():
            raise InvalidMonError
        return True

    # TODO: Ehkä laita paikallinen valitus erityistapaukselle että viesti ei voi olla tyjä?
    def validate_comment(self, comment):
        if not comment or len(comment) > MAXIMUM_COMMENT_LENGTH:
            raise InvalidCommentError
        return True




# This service layer exists to keep logic and python out of SQLCenter and SQL out of app layer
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


class SQLMon:
    # Class representing a single SQL-MON entity on the python side of code WIP
    # Hey wait a moment, shouldn't this be inside SQLMONservice or in separate file?
    pass

class SQLMonService:
    # TODO: Move SQLMON statline to a separate class and build everything reliant on the stats from that source.
    # TODO: The stats are supposed to be in english in the first place, cull the variant who used finnish placeholders
    ALLOWED_STATS = ALLOWED_STATS
    ALLOWED_STATES = ("Ready", "Training", "Resting")
        
    def __init__(self, sqlcenter):
        self.sqlcenter = sqlcenter

    def record_visit(self):
        self.sqlcenter.record_visit()
        rows = self.sqlcenter.get_visit_count()
        # Row factory makes it possible to use names instead of indexes:
        # return int(rows[0]["count"]) if rows else 0
        return int(rows[0][0]) if rows else 0

    def get_for_user(self, user_id):
        return self.sqlcenter.get_all_mons_for_user(user_id)

    def search_all(self, search_term=""):
        return self.sqlcenter.search_all_mons(search_term)

    def leave_comment(self, mon_id, user_id, comment):
        comment = comment.strip()
        if not comment or len(comment) > MAXIMUM_COMMENT_LENGTH: # Validated twice currently
            raise InvalidCommentError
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

    # TODO: Create what? A mon for certain user. Look into this later. Definitely name better
    def create(self, user_id, mon_name, vimma, sisu, kesto):
        if not mon_name or any(value < 0 for value in (vimma, sisu, kesto)):
            raise InvalidMonError
        self.sqlcenter.create_mon_for_user(user_id, mon_name, vimma, sisu, kesto)




class FightService:
    def __init__(self, sqlcenter):
        self.sqlcenter = sqlcenter

    # Curren implementation is a placeholder. Clarify the structure of using ids or ojbcets firts 
    def fight(self, mon1_id, mon2_id):
        mon1_data = self.sqlcenter.get_mon_data(mon1_id)
        mon2_data = self.sqlcenter.get_mon_data(mon2_id)

        if not mon1_data or not mon2_data:
            raise InvalidMonError

        # Sum of stats determines the winner as a test
        # later on they should be referred to as mon1.["stat"] or get_stat, look up mon class design, finish the fooken SQLMon class
        # In fact should it be in it's own file?
        mon1_score = mon1_data[0]["vimma"] + mon1_data[0]["sisu"] + mon1_data[0]["kesto"]
        mon2_score = mon2_data[0]["vimma"] + mon2_data[0]["sisu"] + mon2_data[0]["kesto"]

        if mon1_score > mon2_score:
            return mon1_id
        elif mon2_score > mon1_score:
            return mon2_id
        else:
            return '''draw'''