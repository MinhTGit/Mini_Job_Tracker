# Free Cloudflare Python Job Tracker

This version replaces Flask + local SQLite with:

- Cloudflare Python Workers
- FastAPI
- Cloudflare D1
- Cloudflare Static Assets

## Project structure

```text
src/
  entry.py
public/
  index.html
  style.css
  app.js
schema.sql
pyproject.toml
wrangler.jsonc
.gitignore
README.md
```

## 1. Check prerequisites

```powershell
node --version
npm --version
uv --version
git --version
```

## 2. Log in to Cloudflare

```powershell
npx wrangler login
```

## 3. Create D1

```powershell
npx wrangler d1 create job-tracker-db
```

Copy the database ID printed by Cloudflare.

Then open `wrangler.jsonc` and replace:

```text
PASTE_YOUR_DATABASE_ID_HERE
```

with the real database ID.

## 4. Create the table

```powershell
npx wrangler d1 execute job-tracker-db --remote --file=./schema.sql
```

## 5. Install/sync the Python Worker environment

```powershell
uv sync
```

## 6. Test locally in the Workers runtime

```powershell
uv run pywrangler dev
```

## 7. Deploy

```powershell
uv run pywrangler deploy
```

Cloudflare will print a public `workers.dev` URL.

## 8. Push the converted project to GitHub

```powershell
git add .
git commit -m "Convert job tracker to Cloudflare Workers"
git push
```

## API

```text
GET    /api/health
GET    /api/jobs
POST   /api/jobs
PATCH  /api/jobs/{id}/status
DELETE /api/jobs/{id}
```

FastAPI docs:

```text
/api/docs
```
