
import os
import secrets
import hmac

from datetime import datetime, date
from zoneinfo import ZoneInfo

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, abort
)

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.getenv("RENDER"))
)

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"]
)

FRIENDS = {
    "Khushi": os.environ["KHUSHI_CODE"],
    "Jacob": os.environ["JACOB_CODE"],
    "Hiya": os.environ["HIYA_CODE"],
    "Pruthvish": os.environ["PRUTHVISH_CODE"]
}

DEADLINE = date(2026, 12, 24)
REVEAL_DATE = date(2026, 12, 25)


def today():
    return datetime.now(
        ZoneInfo("America/Toronto")
    ).date()


@app.before_request
def security():

    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(32)

    if request.method == "POST":

        token = request.form.get("csrf", "")

        if not hmac.compare_digest(
            token, session["csrf"]
        ):
            abort(403)


def get_target(user):

    result = (
        supabase.table("assignments")
        .select("target")
        .eq("santa", user)
        .execute()
        .data
    )

    return result[0]["target"] if result else None


@app.route("/")
def home():

    user = session.get("user")

    if not user:
        return render_template(
            "index.html",
            friends=FRIENDS,
            user=None
        )

    target = get_target(user)

    incoming = (
        supabase.table("challenges")
        .select("challenge,completed,guess,sender")
        .eq("recipient", user)
        .execute()
        .data
    )

    outgoing = (
        supabase.table("challenges")
        .select("recipient,challenge")
        .eq("sender", user)
        .execute()
        .data
    )

    received = incoming[0] if incoming else None
    sent = outgoing[0] if outgoing else None

    reveal = today() >= REVEAL_DATE

    santa = (
        received["sender"]
        if received and reveal
        else None
    )

    if received:
        received.pop("sender", None)

    return render_template(
        "index.html",
        user=user,
        friends=FRIENDS,
        target=target,
        received=received,
        sent=sent,
        santa=santa,
        reveal=reveal,
        closed=today() > DEADLINE
    )


@app.route("/login", methods=["POST"])
def login():

    name = request.form.get("name", "")
    code = request.form.get("code", "")

    if name in FRIENDS and hmac.compare_digest(
        code, FRIENDS[name]
    ):

        session.clear()
        session["user"] = name
        session["csrf"] = secrets.token_hex(32)

    else:
        flash("Incorrect access code. Try again!")

    return redirect(url_for("home"))


@app.route("/draw", methods=["POST"])
def draw():

    user = session.get("user")

    if not user:
        abort(403)

    if today() > DEADLINE:
        flash("The name draw is closed.")
        return redirect(url_for("home"))

    supabase.rpc(
        "generate_assignments"
    ).execute()

    flash("Your secret person is ready!")

    return redirect(url_for("home"))


@app.route("/send", methods=["POST"])
def send():

    user = session.get("user")

    if not user:
        abort(403)

    if today() > DEADLINE:
        flash("Challenge submissions are closed.")
        return redirect(url_for("home"))

    recipient = get_target(user)

    if not recipient:
        flash("Draw your secret person first!")
        return redirect(url_for("home"))

    challenge = request.form.get(
        "challenge", ""
    ).strip()

    if not challenge or len(challenge) > 500:

        flash("Please enter a valid challenge.")
        return redirect(url_for("home"))

    try:

        supabase.table("challenges").insert({
            "sender": user,
            "recipient": recipient,
            "challenge": challenge
        }).execute()

        flash("Your anonymous challenge has been delivered!")

    except Exception:

        flash(
            "Could not send the challenge. "
            "You may have already submitted one."
        )

    return redirect(url_for("home"))


@app.route("/complete", methods=["POST"])
def complete():

    user = session.get("user")

    if not user:
        abort(403)

    if today() <= DEADLINE:

        supabase.table("challenges").update({
            "completed": True
        }).eq("recipient", user).execute()

        flash("Mission accomplished!")

    return redirect(url_for("home"))


@app.route("/guess", methods=["POST"])
def guess():

    user = session.get("user")

    if not user:
        abort(403)

    guessed_name = request.form.get("guess", "")

    if (
        guessed_name in FRIENDS
        and guessed_name != user
        and today() < REVEAL_DATE
    ):

        supabase.table("challenges").update({
            "guess": guessed_name
        }).eq(
            "recipient", user
        ).eq(
            "completed", True
        ).execute()

        flash("Your guess has been saved!")

    return redirect(url_for("home"))


@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run()
