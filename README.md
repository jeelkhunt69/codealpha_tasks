# Snippy — URL Shortener

A small full-stack URL shortener: Flask backend, SQLite storage, plain HTML/CSS/JS frontend.

## Folder structure

```
url-shortener/
├── app.py                 # Flask app: routes, DB logic, redirect handling
├── requirements.txt       # Python dependencies
├── urls.db                # SQLite database (created automatically on first run)
├── templates/
│   └── index.html         # Frontend page (served by Flask)
└── static/
    ├── style.css           # Styling
    └── script.js           # Frontend logic (calls the API, updates the page)
```

## How it works

- `POST /api/shorten` — accepts `{ "url": "...", "custom_code": "..." (optional) }`, generates a random 6-character short code (or uses your custom one if free), and stores the mapping in SQLite.
- `GET /<short_code>` — looks up the code in the database and redirects to the original URL, incrementing a click counter.
- `GET /api/stats/<short_code>` — returns metadata (original URL, created date, click count) for one code.
- `GET /api/urls` — returns all stored mappings, used by the frontend to show recent links.
- `GET /` — serves the frontend page where you can paste a URL and get a short link.

## Setup

1. Make sure you have Python 3.8+ installed.
2. Open a terminal in the `url-shortener` folder.
3. Create a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # on Windows: venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running it

```bash
python app.py
```

The database file (`urls.db`) is created automatically the first time you run the app. Then open:

```
http://localhost:5000
```

in your browser. Paste a long URL, optionally give it a custom short code, and click **Shorten it**. Click the generated link to test the redirect — it'll take you straight to the original URL and you'll see the click count go up in the "Recent links" table.

## API usage (without the frontend)

```bash
# Create a short link
curl -X POST http://localhost:5000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com/some/very/long/path"}'

# Response:
# {"short_code": "aB3xY9", "short_url": "http://localhost:5000/aB3xY9", "original_url": "..."}

# Visit the short link (redirects)
curl -L http://localhost:5000/aB3xY9

# Get stats for a code
curl http://localhost:5000/api/stats/aB3xY9

# List all links
curl http://localhost:5000/api/urls
```

## Notes

- Short codes are 6 characters (mix of upper/lowercase letters and digits), giving plenty of unique combinations before collisions become likely.
- If you shorten the same URL twice without a custom code, the app returns the existing short code instead of creating a duplicate.
- Custom codes must be unique — the API returns a 409 error if one is already taken.
- To reset everything, just stop the server and delete `urls.db`; a fresh one will be created on the next run.
- For production use, you'd want to disable Flask's debug mode, use a production WSGI server (e.g. gunicorn), and possibly switch SQLite for Postgres/MongoDB if traffic grows.
