import sqlite3
import string
import random
from flask import Flask, request, jsonify, redirect, render_template, g

app = Flask(__name__)

DATABASE = "urls.db"
SHORT_CODE_LENGTH = 6
CHAR_SET = string.ascii_letters + string.digits


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        db = get_db()
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                clicks INTEGER DEFAULT 0
            )
            """
        )
        db.commit()


def generate_short_code(length=SHORT_CODE_LENGTH):
    db = get_db()
    while True:
        code = "".join(random.choices(CHAR_SET, k=length))
        existing = db.execute(
            "SELECT id FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        if not existing:
            return code


def is_valid_url(url):
    return url.startswith("http://") or url.startswith("https://")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json(silent=True)
    if not data or "url" not in data:
        return jsonify({"error": "Missing 'url' field in request body"}), 400

    original_url = data["url"].strip()

    if not original_url:
        return jsonify({"error": "URL cannot be empty"}), 400

    if not is_valid_url(original_url):
        return jsonify({"error": "URL must start with http:// or https://"}), 400

    custom_code = data.get("custom_code", "").strip()

    db = get_db()

    if custom_code:
        existing = db.execute(
            "SELECT id FROM urls WHERE short_code = ?", (custom_code,)
        ).fetchone()
        if existing:
            return jsonify({"error": "Custom code already taken"}), 409
        short_code = custom_code
    else:
        existing_row = db.execute(
            "SELECT short_code FROM urls WHERE original_url = ?", (original_url,)
        ).fetchone()
        if existing_row:
            short_code = existing_row["short_code"]
            return jsonify({
                "short_code": short_code,
                "short_url": request.host_url + short_code,
                "original_url": original_url,
                "note": "This URL was already shortened previously"
            }), 200
        short_code = generate_short_code()

    db.execute(
        "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
        (short_code, original_url),
    )
    db.commit()

    return jsonify({
        "short_code": short_code,
        "short_url": request.host_url + short_code,
        "original_url": original_url,
    }), 201


@app.route("/<short_code>")
def redirect_to_original(short_code):
    db = get_db()
    row = db.execute(
        "SELECT original_url FROM urls WHERE short_code = ?", (short_code,)
    ).fetchone()

    if row is None:
        return render_template("index.html", error=f"No URL found for code '{short_code}'"), 404

    db.execute(
        "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (short_code,)
    )
    db.commit()

    return redirect(row["original_url"])


@app.route("/api/stats/<short_code>")
def get_stats(short_code):
    db = get_db()
    row = db.execute(
        "SELECT short_code, original_url, created_at, clicks FROM urls WHERE short_code = ?",
        (short_code,),
    ).fetchone()

    if row is None:
        return jsonify({"error": "Short code not found"}), 404

    return jsonify(dict(row))


@app.route("/api/urls")
def list_urls():
    db = get_db()
    rows = db.execute(
        "SELECT short_code, original_url, created_at, clicks FROM urls ORDER BY created_at DESC"
    ).fetchall()
    return jsonify([dict(row) for row in rows])


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
