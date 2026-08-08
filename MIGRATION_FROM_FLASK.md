# What to replace from the Flask project

Old files:

```text
app.py
requirements.txt
templates/
static/
jobs.db
```

New Cloudflare structure:

```text
src/
public/
schema.sql
pyproject.toml
wrangler.jsonc
```

- `src/entry.py` replaces the Flask backend.
- `public/index.html` replaces `templates/index.html`.
- `public/style.css` replaces `static/style.css`.
- `public/app.js` sends API requests to the Python Worker.
- Cloudflare D1 replaces `jobs.db`.
