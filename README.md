# Smart Expense Tracker

A small, well-structured expense tracking app where GPT-4o-mini auto-categorizes expenses from their description. Built as a software assessment submission.

**Stack:** Flask (Python) · React (Vite) · SQLite · OpenAI API

---

## What It Does

- Log expenses with a description, amount, and date
- Leave the category blank — GPT assigns it automatically (Food, Transport, Health, etc.)
- Set your own category if you prefer
- Filter expenses by category or date range
- View a spending summary broken down by category with percentage bars
- Every AI-assigned category is marked with a ✦ symbol in the UI

---

## How to Run

### Prerequisites
- Python 3.10+
- Node.js 18+
- An OpenAI API key

### 1. Clone and set up the backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp ../.env.example .env
```

Open `backend/.env` and fill in:

```
FLASK_ENV=development
SECRET_KEY=any-random-string
OPENAI_API_KEY=sk-...
```

### 3. Start the Flask server

```bash
python run.py
```

Server runs at `http://localhost:5000`. The SQLite database (`expenses.db`) is created automatically on first run.

### 4. Set up and start the frontend

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000`.

### 5. Run the backend tests

```bash
cd backend
pytest
```

Expected: **41 tests, 0 failures.**

---

## Key Technical Decisions

### Flask app factory pattern
The app is created via `create_app(config_name)` rather than a global `app` instance. This makes it straightforward to swap configs between development and testing — the test suite passes `"testing"` to get an in-memory SQLite database without touching the dev database.

### Marshmallow for input validation
All incoming request data passes through a Marshmallow schema before touching the database. Validation rules (positive amounts, no future dates, valid category enums) are declared once in the schema and enforced consistently. The schema also strips whitespace from strings before validation, so `"  "` and `""` are both rejected as empty descriptions.

### Category as a Python enum
The seven categories (`Food`, `Transport`, `Entertainment`, `Health`, `Shopping`, `Utilities`, `Other`) are defined as a `Category` enum on the model. This means the database, the schema, and the AI categorizer all reference the same source of truth. If a category is added or removed, one change propagates everywhere.

### AI as a fallback-safe service
The AI categorizer is isolated in `app/services/ai_categorizer.py` and follows three rules:
1. If the API key is missing, return `Other` immediately — no crash.
2. If the API call fails for any reason (timeout, network error, rate limit), return `Other` — the expense still saves.
3. If the AI returns a string that isn't in the Category enum, reject it and return `Other` — invalid AI output never enters the database.

Every expense records `ai_categorized: true/false` so you can always tell which category came from AI vs. a human.

### Structured request logging
Every HTTP request is logged with method, path, status code, and duration in milliseconds. Every AI call is logged with the description and resulting category. Every validation error is logged with the field name and rejected value. This means failures are diagnosable from logs without adding extra tooling.

### Tests cover behavior, not implementation
Tests are written against the HTTP interface, not internal functions. This means the test suite verifies what the system does (rejects negative amounts, falls back to Other when AI fails) rather than how it does it. Refactoring internals won't break tests unless behavior changes.

---

## Tradeoffs & Weaknesses

**No authentication.** Any request to the API can create, read, or delete any expense. This is acceptable for a single-user demo but would need to be addressed before any real deployment. Adding per-user ownership would require a `users` table, session tokens or JWTs, and row-level filtering on every query.

**SQLite in production.** SQLite is a single-file database with no concurrent write support. It's correct for this demo but would need to be replaced with PostgreSQL for any multi-user scenario. Because we use SQLAlchemy's ORM throughout, swapping the database is a one-line config change.

**Synchronous AI calls add latency.** Each expense creation waits for the OpenAI API to respond (typically 1–2 seconds). The 5-second timeout prevents hangs, but under load this would be a bottleneck. The right fix is to save the expense immediately with `category = null` and categorize asynchronously (e.g. via a task queue), then update the record. This was deferred as out of scope.

**No pagination.** The list endpoint returns all expenses. For a personal tracker with hundreds of records this is fine; for thousands it becomes slow. Adding `?page=1&per_page=50` query params to the list endpoint would be a small, isolated change.

**Client-side validation duplicates server-side rules.** The React form validates before submitting (positive amount, no future date, non-empty description). This is intentional — it gives faster feedback to the user — but the rules are written twice (schema and form). If a rule changes, it needs updating in both places.

---

## How to Extend

**Add user accounts.** Create a `User` model with a hashed password field. Add a `/api/auth/login` endpoint returning a JWT. Add a middleware function that decodes the JWT and sets `g.current_user`. Add a `user_id` foreign key to `Expense` and filter all queries by `g.current_user.id`. No existing endpoint logic changes — only the middleware and model.

**Add budgets.** Create a `Budget` model with `category`, `amount`, and `month` fields. Add a `GET /api/budgets` and `POST /api/budgets` endpoint. On each expense creation, query the budget for that category and month and compare against the running total from the summary. If the budget is exceeded, include a `budget_exceeded: true` flag in the response. No changes to the expense endpoints themselves.

**Add recurring expenses.** Add a `recurring` boolean and `recurrence_interval` field to the `Expense` model. Create a background job (e.g. using APScheduler) that runs daily, finds recurring expenses due today, and creates new expense records. The rest of the system treats them as ordinary expenses.

**Swap to PostgreSQL.** Change `DATABASE_URL` in `.env` to a PostgreSQL connection string. Run `flask db migrate` if using Flask-Migrate. No application code changes required.

**Add export to CSV.** Add `GET /api/expenses/export` that queries all expenses and returns a CSV response with `Content-Disposition: attachment`. A single new route, no changes to existing code.

---

## AI Usage in This Project

AI tools (Claude Code) were used throughout this build. Here is an honest account of how:

- **Scaffolding** — the initial folder structure, config classes, and boilerplate were AI-generated and then reviewed for correctness against the project plan.
- **Marshmallow schemas** — AI drafted the schema; the `@pre_load` whitespace-stripping and the future-date validator were verified manually against the validation test suite.
- **Test suite** — AI generated the initial test cases; edge cases (whitespace-only descriptions, zero amounts, exact boundary dates) were added after reviewing what was missing.
- **AI categorizer fallback logic** — the three-rule fallback design (missing key → exception → invalid response) was a human decision; AI wrote the implementation which was verified by the mock-based tests.

All generated code was reviewed before acceptance. The tests exist specifically to catch cases where generated code is subtly wrong.

The file `CLAUDE.md` contains the constraints used to guide AI behavior during development.
