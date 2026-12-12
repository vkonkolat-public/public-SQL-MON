from functools import wraps
from flask import Flask
from flask import abort, flash, redirect, render_template, request, url_for, session

import secrets
import config
import sqlcenter
from services import (
    FightService,
    SQLMonService,
    UserService,
    DuplicateUserError,
    InvalidCommentError,
    InvalidCredentialsError,
    InvalidMonError,
    InvalidMonNameError,
)

app = Flask(__name__)
app.secret_key = config.secret_key
sql_center = sqlcenter.SQLCenter()
user_service = UserService(sql_center)
mon_service = SQLMonService(sql_center)
fight_service = FightService(sql_center)


#################################################
#     DECORATORS AND APP LEVEL FUNCTIONS        #
#################################################

# EXPERIMENTAL: 2026-12-06 DINGLE CHASER
def require_login(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/")
        return func(*args, **kwargs)

    return wrapper

def csrf_failure_response():
    return render_template(
        "evil_hacker_detected.html",
        message="Invalid CSRF token.",
    ), 403

def require_csrf_token(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if request.form.get("csrf_token") != session.get("csrf_token"):
            return csrf_failure_response()
        return func(*args, **kwargs)

    return wrapper
    
################################################
#                 ERROR HANDLING               #
################################################


# This takes care of enexpected exceptions 
@app.errorhandler(Exception)
def handle_exception(error):
    print(f"Unexpected error: {error}")
    return render_template("evil_hacker_detected.html", message=error), 500

@app.errorhandler(404)
def handle_not_found(error):
    return redirect(url_for("not_found"))

@app.route("/evil_hacker_detected")
def evil_hacker_detected():
    return render_template("evil_hacker_detected.html"), 403

@app.route("/404")
def not_found():
    return render_template("404.html"), 404

################################################
#         ROUTES AND FLASK STUFF PUBLIC        #
################################################

@app.route("/")
def index():
    count = mon_service.record_visit()
    return render_template("lander.html", visit_count=count)

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    try:
        user_id = user_service.authenticate(username, password)
    except InvalidCredentialsError:
        flash("Kirjautuminen epäonnistui. Tarkista tunnus ja salasana.")
        return redirect(url_for("index"))

    session["username"] = username
    session["user_id"] = user_id
    session["csrf_token"] = secrets.token_hex(16)
    return redirect("/frontpage")

@app.route("/registration")
def registration():
    return render_template("registration.html")

@app.route("/create_user", methods=["POST"])
def create_user():
    username = request.form["username"]
    password1 = request.form["password1"]
    password2 = request.form["password2"]

    if password1 != password2:
        flash("VIRHE: salasanat eivät ole samat")
        return redirect(url_for("registration"))

    try:
        user_service.register(username, password1, password2)
    except InvalidCredentialsError:
        flash("VIRHE: tunnus tai salasana on virheellinen")
        return redirect(url_for("registration"))
    except DuplicateUserError:
        flash("VIRHE: tunnus on jo varattu")
        return redirect(url_for("registration"))
    return render_template("creation_attempt_succesful.html", message="Tunnus luotu.")


################################################
#         ROUTES AND FLASK STUFF PRIVATE       #
################################################


@app.route("/frontpage")
@require_login
def frontpage():
    mons = mon_service.get_for_user(session["user_id"])
    return render_template(
        "frontpage.html",
        mons=mons,
        mon_states=mon_service.ALLOWED_STATES,
    )

@app.get("/users/<int:user_id>/statistics")
def user_statistics(user_id):
    statistics = sql_center.get_user_statistics(user_id)
    if statistics is None:
        abort(404)
    return render_template("user_statistics.html", statistics=statistics)

# Route is the default for this decorator, get and post work too
@app.get("/mons")
@require_login
def all_mons():
    search_term = request.args.get("q", "").strip()
    mons = mon_service.search_all(search_term)
    return render_template(
        "all_mons.html",
        mons=mons,
        search_term=search_term,
    )

@app.get("/mons/<int:mon_id>")
@require_login
def mon_detail(mon_id):
    data_of_invidual_mon = sql_center.get_mon_data(mon_id)
    if not data_of_invidual_mon:
        abort(404)
    return render_template(
        "mon_detail.html",
        mon=data_of_invidual_mon[0],
        comments=sql_center.get_comments_for_mon(mon_id),
    )

@app.get("/mons/<int:target_mon_id>/challenge")
@require_login
def challenge_mon(target_mon_id):
    try:
        target = fight_service.get_challenge_target(
            target_mon_id,
            session["user_id"],
        )
    except InvalidMonError:
        abort(404)

    return render_template(
        "challenge.html",
        target=target,
        mons=fight_service.get_ready_mons_for_user(session["user_id"]),
    )

@app.post("/mons/<int:target_mon_id>/fight")
@require_login
@require_csrf_token
def fight_mon(target_mon_id):
    challenger_mon_id = request.form.get("challenger_mon_id", type=int)
    if challenger_mon_id is None:
        abort(404)

    try:
        challenger, target, winner_mon_id = fight_service.start_fight(
            challenger_mon_id,
            target_mon_id,
            session["user_id"],
        )
    except InvalidMonError:
        abort(404)

    is_draw = winner_mon_id == "draw"
    winner_name = None
    if not is_draw:
        winner = challenger if winner_mon_id == challenger["id"] else target
        winner_name = winner["mon_name"]

    return render_template(
        "fight_result.html",
        challenger=challenger,
        target=target,
        is_draw=is_draw,
        winner_name=winner_name,
    )

@app.post("/mons/<int:mon_id>/comments")
@require_login
@require_csrf_token
def comment_mon(mon_id):

    try:
        mon_service.leave_comment(
            mon_id,
            session["user_id"],
            request.form.get("comment", ""),
        )

    except InvalidCommentError:
        data_of_invidual_mon = sql_center.get_mon_data(mon_id)
        if not data_of_invidual_mon:
            abort(404)
        flash("Kommentin tulee olla 1–500 merkkiä pitkä.")
        return render_template(
            "mon_detail.html",
            mon=data_of_invidual_mon[0],
            comments=sql_center.get_comments_for_mon(mon_id),
        ), 400
    except InvalidMonError:
        abort(404)
    return redirect(url_for("mon_detail", mon_id=mon_id))


@app.post("/mons/<int:mon_id>/increase/<stat>")
@require_login
@require_csrf_token
def increase_mon_stat(mon_id, stat):

    try:
        mon_service.increase_stat(mon_id, session["user_id"], stat)
    except InvalidMonError:
        abort(404)
    return redirect(url_for("frontpage"))


@app.post("/mons/<int:mon_id>/state")
@require_login
@require_csrf_token
def set_mon_state(mon_id):

    try:
        mon_service.set_state(
            mon_id,
            session["user_id"],
            request.form.get("state", ""),
        )
    except InvalidMonError:
        abort(404)
    return redirect(url_for("frontpage"))

@app.post("/mons/<int:mon_id>/delete")
@require_login
@require_csrf_token
def delete_mon(mon_id):
    try:
        mon_service.delete(mon_id, session["user_id"])
    except InvalidMonError as error:
        return render_template(
            "evil_hacker_detected.html",
            message=str(error),
        ), 403
    return redirect(url_for("frontpage"))

@app.route("/logout")
@require_login
def logout():
    session.clear()
    return redirect("/")

################################################
#       SQL-MON CREATION/EDITING LIMBO         #
################################################
@app.route("/SQLMON_creation")
@require_login
def SQLMON_creation():
    return render_template("SQLMON_creation.html", mon=None)

@app.route("/create_mon", methods=["POST"])
@require_login
@require_csrf_token
def create_mon():

    try:
        mon_service.create(
            session["user_id"],
            request.form["mon_name"],
            int(request.form["vimma"]),
            int(request.form["sisu"]),
            int(request.form["kesto"]),
        )
    except InvalidMonNameError:
        flash("VIRHE: Nimi on virheellinen. Sallitut merkit: a-z, A-Z, 0-9 ")
        return redirect(url_for("SQLMON_creation"))
    except (ValueError, InvalidMonError):
        abort(404)
    return redirect("/frontpage")


@app.get("/mons/<int:mon_id>/edit")
@require_login
def edit_mon(mon_id):
    try:
        mon = mon_service.get_owned_mon(mon_id, session["user_id"])
    except InvalidMonError as error:
        return render_template(
            "evil_hacker_detected.html",
            message=str(error),
        ), 403
    return render_template("SQLMON_creation.html", mon=mon)

@app.post("/mons/<int:mon_id>/edit")
@require_login
@require_csrf_token
def update_mon(mon_id):
    try:
        mon_service.update(
            mon_id,
            session["user_id"],
            request.form["mon_name"],
            int(request.form["vimma"]),
            int(request.form["sisu"]),
            int(request.form["kesto"]),
        )
    except InvalidMonNameError:
        flash("VIRHE: Nimi on virheellinen. Sallitut merkit: a-z, A-Z, 0-9 ")
        return redirect(url_for("edit_mon", mon_id=mon_id))
    except InvalidMonError as error:
        return render_template(
            "evil_hacker_detected.html",
            message=str(error),
        ), 403
    except ValueError:
        return render_template(
            "evil_hacker_detected.html",
            message="Vimma-, Sisu- ja Kesto-arvojen tulee olla kokonaislukuja.",
        ), 400
    return redirect(url_for("frontpage"))
