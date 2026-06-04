from flask import Flask, render_template
import sqlite3
import requests
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

# Create database and table
def init_db():
    conn = sqlite3.connect("quotes.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quote TEXT NOT NULL,
        author TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

@app.route("/")
def home():
    try:
        # Fetch random quote from API
        response = requests.get(
            "https://dummyjson.com/quotes/random",
            verify=False
        )

        data = response.json()

        quote = data["quote"]
        author = data["author"]

        # Save quote to database
        conn = sqlite3.connect("quotes.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO quotes (quote, author) VALUES (?, ?)",
            (quote, author)
        )

        conn.commit()

        # Get quote history
        cursor.execute(
            "SELECT quote, author FROM quotes ORDER BY id DESC"
        )

        history = cursor.fetchall()

        conn.close()

    except Exception as e:
        quote = "Error fetching quote."
        author = str(e)
        history = []

    return render_template(
        "index.html",
        quote=quote,
        author=author,
        history=history
    )

if __name__ == "__main__":
    init_db()
    app.run(debug=True)