# 🎮 Game Zone – Gaming Management System

A Flask web application where players register, log in, play games against the computer, earn points and compete on a leaderboard. Built with Python, Flask and SQLite.

![Dashboard](screenshots/4_dashboard.png)

## Features
- **User registration and login** with hashed passwords (Werkzeug) and session-based access control
- **Two games against the computer:** Rock Paper Scissors and Guess the Number (Easy / Medium / Hard)
- **Score tracking:** every game result is saved to the database with date and time
- **Leaderboard:** top 10 players ranked by total score
- **Player dashboard:** games played, total score, best score, current rank and recent games
- **Profile page** with full game history

## Tech Stack
Python · Flask · SQLite · HTML · CSS · Jinja2 templates

## Scoring
| Game | Rule |
|------|------|
| Rock Paper Scissors | Win = 10, Draw = 5, Lose = 0 |
| Guess the Number | 100 points for a first-try win, minus 10 per extra try (minimum 10) |
| Difficulty | Easy: 1-10, Medium: 1-50, Hard: 1-100 |

## Database Design
- `players` (id, name, password)
- `games` (id, game_name)
- `scores` (id, player_id, game_id, score, played_on) with foreign keys to players and games

The database file is created automatically on the first run.

## Screenshots
| Home | Dashboard |
|------|-----------|
| ![Home](screenshots/1_home.png) | ![Dashboard](screenshots/4_dashboard.png) |

| Rock Paper Scissors | Result |
|------|-----------|
| ![RPS](screenshots/5_rock_paper_scissors.png) | ![Result](screenshots/6_result.png) |

| Difficulty | Leaderboard |
|------|-----------|
| ![Difficulty](screenshots/7_difficulty.png) | ![Leaderboard](screenshots/8_leaderboard.png) |

## Project Structure
```
game-zone/
├── app.py            # routes, database helpers, game logic
├── templates/        # HTML pages (home, login, register, menu, games, leaderboard, profile)
├── static/style.css  # styling
├── screenshots/      # images used in this README
├── requirements.txt
└── README.md
```

## How to Run
```bash
pip install -r requirements.txt
python app.py
```
Open **http://localhost:5001** in your browser, register a new player and start playing.

## What I Learned
- Building a multi-page web app with Flask routes and Jinja2 templates
- Designing a relational database with foreign keys and writing SQL joins and aggregates
- Secure password storage and login sessions
- Structuring game logic and score tracking

## Author
Mahek Beg
