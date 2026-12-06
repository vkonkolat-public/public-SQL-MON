from functools import wraps
from flask import Flask
from flask import abort, redirect, render_template, request, url_for, session

import secrets
import config
import sqlcenter
from services import (
    SQLMonService,
    UserService,
    DuplicateUserError,
    InvalidCommentError,
    InvalidCredentialsError,
    InvalidMonError,
    InvalidPasswordError,
    UnknownUserError,
)



app = Flask(__name__)
# secret_key = "00000000000000000000000000000004"
# Toivottavasti kukaan 'evil hacker' ei löydä tätä varhaisesta github commitista. Saar niiden kaiveleminen on kiellettyä.
app.secret_key = config.secret_key
sql_center = sqlcenter.SQLCenter()
user_service = UserService(sql_center)
mon_service = SQLMonService(sql_center)

# EXPERIMENTAL: 2026-12-06 DINGLE CHASER
def require_login(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/")
        return func(*args, **kwargs)

    return wrapper

################################################
#            ROUTES AND FLASK STUFF            #
################################################


# This should take care of enexpected exceptions 
# TODO: Add message=error later
@app.errorhandler(Exception)
def handle_exception(error):
    # Log the error, for now just print it.
    print(f"Unexpected error: {error}")
    return render_template("evil_hacker_detected.html", message=error), 500

@app.route("/")
def index():
    count = mon_service.record_visit()
    return render_template("lander.html", visit_count=count)

@app.route("/evil_hacker_detected")
def evil_hacker_detected():
    return render_template("evil_hacker_detected.html"), 403

@app.route("/404")
def not_found():
    return render_template("404.html"), 404

@app.errorhandler(404)
def handle_not_found(error):
    return redirect(url_for("not_found"))

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    try:
        user_id = user_service.authenticate(username, password)
    except UnknownUserError:
        return "VIRHE: käyttäjää ei löydy"
    except InvalidPasswordError:
        return "VIRHE: väärä tunnus tai salasana"

    session["username"] = username
    session["user_id"] = user_id
    # NOTE: CSRF token added to session at date 2026-11-19, sweep code for implementation
    session["csrf_token"] = secrets.token_hex(16)
    return redirect("/frontpage")

@app.route("/registration")
def registration():
    return render_template("registration.html")

# Route for creating a new user.
# TODO: Check error categories and handling for: existing username, password mismatch, invalid characters, etc. 
@app.route("/create_user", methods=["POST"])
def create_user():
    username = request.form["username"]
    password1 = request.form["password1"]
    password2 = request.form["password2"]

    # TODO: Give these a dose of that "flash", update(), get_flashed_messages() magic
    # to reload the same page or innately show what went wrong
    try:
        user_service.register(username, password1, password2)
    except InvalidCredentialsError:
        return render_template(
            "creation_attempt.html",
            message="VIRHE: salasanat eivät ole samat",
        )
    except DuplicateUserError:
        return render_template(
            "creation_attempt.html", 
            message="VIRHE: tunnus on jo varattu"
        )
    return render_template("creation_attempt_succesful.html", message="Tunnus luotu.")

# This should be the frontpage for logged in users, set aside from the lander page
# TODO: Do some magic with teh layout.html tech unlocked earlier. Login/Register/Logout button at one corner and the usual stuff at one side in a colum behind { % if "username" in session % } cajonescaca

@app.route("/frontpage")
@require_login
def frontpage():
    mons = mon_service.get_for_user(session["user_id"])
    return render_template("frontpage.html", mons=mons)

# Route is the default for this decorator, get and post work too
# TODO: Are there any routes that need both get and post? If not save space
@app.get("/mons")
def all_mons():
    if "user_id" not in session:
        return render_template("evil_hacker_detected.html", message="Kusipää yritti tehdä asioita olematta sessiossa.")
    search_term = request.args.get("q", "").strip()
    mons = mon_service.search_all(search_term)
    return render_template(
        "all_mons.html",
        mons=mons,
        search_term=search_term,
    )

# I'm starting to really shoot myself in the foot by not having a decicated MON class
# these bloody rows passed around are opaque even if you can refer to them by
# field types thanks to the record dict magic
# And so, what they didn't mention (or did they?) is that these nice url rules
# Can be used to cover huge amount of cases and create specific pages for each instance
# I'm 90% sure this isn't the real use of these but I'm here to learn about this
# The meat of the beef is that I can call mons/some_number inside the page and it will
# fly to the correct page with the help of that, and the id gets passed along
# TODO: Remove all my personal ramblings from production code
@app.get("/mons/<int:mon_id>")
@require_login
def mon_detail(mon_id):
    # TODO: Another case of rows biting my ass
    rows = sql_center.get_mon_data(mon_id)
    if not rows:
        abort(404)
    return render_template(
        "mon_detail.html",
        mon=rows[0],
        comments=sql_center.get_comments_for_mon(mon_id),
    )

@app.post("/mons/<int:mon_id>/comments")
@require_login
def comment_mon(mon_id):
    if request.form.get("csrf_token") != session.get("csrf_token"):
        abort(403)

    try:
        mon_service.leave_comment(
            mon_id,
            session["user_id"],
            request.form.get("comment", ""),
        )
    except InvalidCommentError:
        rows = sql_center.get_mon_data(mon_id)
        if not rows:
            abort(404)
        return render_template(
            "mon_detail.html",
            mon=rows[0],
            comments=sql_center.get_comments_for_mon(mon_id),
            error="Kommentin tulee olla 1–500 merkkiä pitkä.",
        ), 400
    except InvalidMonError:
        abort(404)
    return redirect(url_for("mon_detail", mon_id=mon_id))

#TODO: Add a more descriptive way to fail than abort(404)
@app.post("/mons/<int:mon_id>/increase/<stat>")
@require_login
def increase_mon_stat(mon_id, stat):
    # Porttaa tämä myös wrapperiksi
    if request.form.get("csrf_token") != session.get("csrf_token"):
        abort(403)

    # Increase_stat tarkistaa onko moni session käyttäjän omistuksessa ja heittää InvalidMOnError jos ei ole.
    try:
        mon_service.increase_stat(mon_id, session["user_id"], stat)
    except InvalidMonError:
        abort(404)
    return redirect(url_for("frontpage"))

#Simple redirect back to the lander page
# How does this handle multiple sessions?
# TODO: Mitä jos 'evil hacker' ohjaa toisen käyttäjän tänne?
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# Think about how to prevent users from creating crisscrossing mons or faking each other later. CUrrent
@app.route("/SQLMON_creation")
@require_login
def SQLMON_creation():
    return render_template("SQLMON_creation.html")

@app.route("/create_mon", methods=["POST"])
@require_login
def create_mon():
    if request.form["csrf_token"] != session["csrf_token"]:
        abort(403)
    try:
        mon_service.create(
            session["user_id"],
            request.form["mon_name"],
            int(request.form["vimma"]),
            int(request.form["sisu"]),
            int(request.form["kesto"]),
        )
    except (ValueError, InvalidMonError):
        abort(404)
    return redirect("/frontpage")