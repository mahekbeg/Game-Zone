import sqlite3, random
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "gamezone-secret-key"   # Remember the logged-in player
DB = "game.db"

RPS_ID, GUESS_ID = 1, 2                                
LEVELS = {"easy": 10, "medium": 50, "hard": 100}       
CHOICES = {"rock": "✊", "paper": "✋", "scissors": "✌️"}
BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}   


#DATABASE
def run(sql, args=()):
    """Run ANY SQL command and return the rows. We use this one helper everywhere."""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row          
    rows = con.execute(sql, args).fetchall()
    con.commit()
    con.close()
    return rows


def create_tables():
    run("""CREATE TABLE IF NOT EXISTS players (
             id INTEGER PRIMARY KEY AUTOINCREMENT,
             name TEXT UNIQUE NOT NULL,
             password TEXT NOT NULL)""")
    run("""CREATE TABLE IF NOT EXISTS games (
             id INTEGER PRIMARY KEY AUTOINCREMENT,
             game_name TEXT NOT NULL)""")
    run("""CREATE TABLE IF NOT EXISTS scores (
             id INTEGER PRIMARY KEY AUTOINCREMENT,
             player_id INTEGER NOT NULL,
             game_id INTEGER NOT NULL,
             score INTEGER NOT NULL,
             played_on TEXT NOT NULL,
             FOREIGN KEY (player_id) REFERENCES players(id),
             FOREIGN KEY (game_id) REFERENCES games(id))""")
    if not run("SELECT * FROM games"):
        run("INSERT INTO games (game_name) VALUES ('Rock Paper Scissors')")
        run("INSERT INTO games (game_name) VALUES ('Guess the Number')")


def save_score(game_id, score):
    run("INSERT INTO scores (player_id, game_id, score, played_on) VALUES (?, ?, ?, ?)",
        (session["player_id"], game_id, score, datetime.now().strftime("%d %b %Y, %H:%M")))


def login_required(page):
    """Put @login_required above a route to block visitors who are not logged in."""
    @wraps(page)
    def checker(*args, **kwargs):
        if "player_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return page(*args, **kwargs)
    return checker


#SCREEN 1-3: HOME, REGISTER, LOGIN
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        password = request.form["password"]
        if not name or len(password) < 4:
            flash("Enter a name and a password of at least 4 characters.")
        elif run("SELECT id FROM players WHERE name = ?", (name,)):
            flash("That name is taken. Try another one.")
        else:
            run("INSERT INTO players (name, password) VALUES (?, ?)",
                (name, generate_password_hash(password)))   
            flash("Account created. Log in to play!")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        rows = run("SELECT * FROM players WHERE name = ?", (request.form["name"].strip(),))
        if rows and check_password_hash(rows[0]["password"], request.form["password"]):
            session["player_id"] = rows[0]["id"]     
            session["name"] = rows[0]["name"]
            return redirect(url_for("menu"))
        flash("Wrong name or password.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


#SCREEN 4: DASHBOARD
@app.route("/menu")
@login_required
def menu():
    pid = session["player_id"]
    mine = run("""SELECT COUNT(*) AS played, COALESCE(SUM(score), 0) AS total,
                         COALESCE(MAX(score), 0) AS best
                  FROM scores WHERE player_id = ?""", (pid,))[0]
    ranking = run("SELECT player_id FROM scores GROUP BY player_id ORDER BY SUM(score) DESC")
    rank = next((i + 1 for i, r in enumerate(ranking) if r["player_id"] == pid), "-")
    recent = run("""SELECT games.game_name, scores.score, scores.played_on
                    FROM scores JOIN games ON games.id = scores.game_id
                    WHERE scores.player_id = ? ORDER BY scores.id DESC LIMIT 5""", (pid,))
    return render_template("menu.html", mine=mine, rank=rank, recent=recent)


#SCREEN 5-6: GUESS THE NUMBER
@app.route("/difficulty")
@login_required
def difficulty():
    return render_template("difficulty.html", levels=LEVELS)


@app.route("/guess/<level>")
@login_required
def start_guess(level):
    if level not in LEVELS:
        return redirect(url_for("difficulty"))
    session["max"] = LEVELS[level]
    session["secret"] = random.randint(1, LEVELS[level])
    session["tries"] = 0
    return redirect(url_for("guess"))


@app.route("/guess", methods=["GET", "POST"])
@login_required
def guess():
    if "secret" not in session:
        return redirect(url_for("difficulty"))
    hint = ""
    if request.method == "POST":
        number = request.form.get("number", type=int)
        if number is None:
            hint = "Please type a whole number."
        else:
            session["tries"] += 1
            if number < session["secret"]:
                hint = "Too low. Try a bigger number."
            elif number > session["secret"]:
                hint = "Too high. Try a smaller number."
            else:                                   
                tries = session["tries"]
                score = max(10, 100 - (tries - 1) * 10)      
                save_score(GUESS_ID, score)
                session["result"] = {"game": "Guess the Number", "emoji": "🏆",
                                     "title": "You got it!", "score": score, "again": "difficulty",
                                     "detail": f"The number was {session['secret']}. You needed {tries} tries."}
                for key in ("secret", "tries", "max"):
                    session.pop(key)
                return redirect(url_for("result"))
    return render_template("guess.html", hint=hint)


#SCREEN 7: ROCK PAPER SCISSORS
@app.route("/rps", methods=["GET", "POST"])
@login_required
def rps():
    if request.method == "POST":
        player = request.form["choice"]
        if player not in CHOICES:
            return redirect(url_for("rps"))
        computer = random.choice(list(CHOICES))              
        if player == computer:
            title, emoji, score = "It's a draw", "🤝", 5
        elif BEATS[player] == computer:
            title, emoji, score = "You win!", "🎉", 10
        else:
            title, emoji, score = "You lose", "😅", 0
        save_score(RPS_ID, score)
        session["result"] = {"game": "Rock Paper Scissors", "emoji": emoji, "title": title,
                             "score": score, "again": "rps",
                             "detail": f"You: {CHOICES[player]} {player}  |  Computer: {CHOICES[computer]} {computer}"}
        return redirect(url_for("result"))
    return render_template("rps.html", choices=CHOICES)


#SCREEN 8-10: RESULT, LEADERBOARD, PROFILE 
@app.route("/result")
@login_required
def result():
    if "result" not in session:
        return redirect(url_for("menu"))
    return render_template("result.html", r=session.pop("result"))


@app.route("/leaderboard")
@login_required
def leaderboard():
    rows = run("""SELECT players.name, SUM(scores.score) AS total,
                         COUNT(*) AS played, MAX(scores.score) AS best
                  FROM scores JOIN players ON players.id = scores.player_id
                  GROUP BY players.id ORDER BY total DESC LIMIT 10""")
    return render_template("leaderboard.html", rows=rows)


@app.route("/profile")
@login_required
def profile():
    history = run("""SELECT games.game_name, scores.score, scores.played_on
                     FROM scores JOIN games ON games.id = scores.game_id
                     WHERE scores.player_id = ? ORDER BY scores.id DESC""", (session["player_id"],))
    return render_template("profile.html", history=history)


create_tables()          

if __name__ == "__main__":
    app.run(debug=False, use_reloader=False, port=5001)
