# Smart Expense Tracker — Project Plan

> Assessment: Associate Software Engineer @ Better Software
> Timeline: 48 hours
> Stack: Flask (Python) + React + SQLite + Claude AI

---

## What We're Building

A small expense tracking app where users can log expenses, and an AI (Claude) auto-categorizes them based on the description. Focused on correctness, validation, and clear structure over feature count.

---

## Phase 1 — Project Foundation & Setup
**Goal:** Working skeleton with DB connected, both servers running.

### Backend
- [ ] Flask app factory (`create_app`)
- [ ] SQLAlchemy setup with SQLite
- [ ] `Expense` model (id, description, amount, date, category, created_at)
- [ ] `Category` enum (Food, Transport, Entertainment, Health, Shopping, Utilities, Other)
- [ ] Config class (dev/test environments)
- [ ] `.env` support via `python-dotenv`
- [ ] Basic health check route `GET /api/health`

### Frontend
- [ ] Vite + React scaffold
- [ ] Tailwind CSS setup
- [ ] Base layout component
- [ ] API client utility (`src/api/client.js`)

### AI Guidance Files
- [ ] `CLAUDE.md` — coding constraints and standards for this project
- [ ] `.env.example` — document all required environment variables

---

## Phase 2 — Core API (Backend)
**Goal:** Full CRUD for expenses with strict validation.

### Endpoints
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/api/expenses` | Create expense (triggers AI categorization) |
| GET | `/api/expenses` | List all expenses (filter by category, date range) |
| GET | `/api/expenses/:id` | Get single expense |
| DELETE | `/api/expenses/:id` | Delete expense |
| GET | `/api/expenses/summary` | Totals grouped by category |

### Validation Rules (enforced by Marshmallow schemas)
- `amount` — required, must be positive float, max 2 decimal places
- `description` — required, non-empty string, max 200 chars
- `date` — required, cannot be a future date
- `category` — must be a valid enum value if provided; AI fills it if missing

### Error Handling
- Consistent JSON error format: `{ "error": "message", "field": "field_name" }`
- 400 for validation errors
- 404 for not found
- 500 with logged details for unexpected errors

---

## Phase 3 — AI Categorization
**Goal:** Claude API auto-assigns a category when an expense is created.

### How it works
1. On `POST /api/expenses`, if `category` is not provided by the user, the service calls Claude
2. Claude receives the description and returns one of the valid Category enum values
3. If the AI call fails (timeout, API error), the expense is saved with `category = "Other"` — no request failure
4. The response includes a flag `ai_categorized: true/false` so the frontend can indicate it

### Constraints
- AI is only used for categorization — no other AI-driven decisions
- AI response is always validated against the Category enum before saving
- Failures are logged but never crash the request

---

## Phase 4 — React Frontend
**Goal:** Clean, functional UI to interact with the API.

### Views
1. **Expense List** (`/`) — table of all expenses, sortable by date, filterable by category
2. **Add Expense** — form with description, amount, date fields; category shown as AI-suggested after save
3. **Summary** (`/summary`) — totals per category, simple bar chart or table

### Components
- `ExpenseForm` — controlled form with client-side validation mirroring backend rules
- `ExpenseTable` — list with delete action
- `CategoryBadge` — color-coded category pill, shows AI icon if AI-assigned
- `SummaryView` — grouped totals
- `ErrorBanner` — displays API errors clearly

### API Client
- Single `src/api/client.js` wrapping fetch — all API calls go through here
- Consistent error parsing

---

## Phase 5 — Tests & Observability
**Goal:** Prove behavior is correct and failures are visible.

### Backend Tests (Pytest)
- `test_validation.py` — test every validation rule (negative amount, future date, empty description, invalid category)
- `test_expenses.py` — test CRUD endpoints, summary endpoint
- `test_ai_categorizer.py` — test fallback behavior when AI fails (mock the Claude call)

### Observability
- Structured logging on every request (method, path, status, duration)
- Log AI categorization: description → category, with success/failure flag
- Log all validation errors with the offending field and value

### Test Coverage Target
- All validation rules covered
- Happy path + error path for each endpoint
- AI fallback behavior verified

---

## Phase 6 — README & Submission Prep
**Goal:** Clear documentation for the walkthrough.

### README sections
1. **What it does** — one paragraph
2. **How to run** — step-by-step, no assumptions
3. **Key technical decisions** — why Flask factory pattern, why Marshmallow, why SQLite, how AI fits
4. **Tradeoffs & weaknesses** — honest assessment (no auth, SQLite limits, AI latency)
5. **How to extend** — what changes if we add users, budgets, recurring expenses

### AI Guidance Files to submit
- `CLAUDE.md` — the coding standards and constraints used during development
- Any prompting rules or agent constraints

---

## Folder Structure

```
smart-expense-tracker/
├── backend/
│   ├── app/
│   │   ├── __init__.py         # App factory
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── expense.py      # Expense model + Category enum
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   └── expenses.py     # All expense endpoints
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── expense.py      # Marshmallow schemas (validation)
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── ai_categorizer.py  # Claude API integration
│   │   └── errors.py           # Error handlers + response format
│   ├── tests/
│   │   ├── conftest.py         # Pytest fixtures (test app, test client)
│   │   ├── test_validation.py
│   │   ├── test_expenses.py
│   │   └── test_ai_categorizer.py
│   ├── config.py               # Dev/Test config classes
│   ├── run.py                  # Entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.js       # All API calls
│   │   ├── components/
│   │   │   ├── ExpenseForm.jsx
│   │   │   ├── ExpenseTable.jsx
│   │   │   ├── CategoryBadge.jsx
│   │   │   ├── SummaryView.jsx
│   │   │   └── ErrorBanner.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── package.json
├── PROJECT_PLAN.md
├── README.md
├── CLAUDE.md
└── .env.example
```

---

## Risk & Mitigations

| Risk | Mitigation |
|------|-----------|
| Claude API latency slows expense creation | Categorize synchronously but fall back to "Other" on timeout (5s limit) |
| AI returns invalid category | Always validate AI response against enum before saving |
| SQLite concurrency limits | Acceptable for single-user demo; documented in README tradeoffs |
| No authentication | Explicitly documented as a known limitation |
| 48-hour crunch cuts corners | Phase 5 (tests) is non-negotiable — skip features before skipping tests |

---

## Order of Work

```
Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 → Phase 6
  (2h)       (3h)      (2h)      (4h)      (3h)      (2h)
```
Total estimated: ~16 hours of focused work
