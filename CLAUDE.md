# CLAUDE.md — AI Coding Constraints for Smart Expense Tracker

This file defines the rules and constraints that govern AI-assisted development on this project.
All generated code must be critically reviewed against these standards before being accepted.

---

## Project Context

A Flask + React expense tracker where Claude API auto-categorizes expenses.
The goal is a small, well-structured system — not a large feature-rich one.

---

## General Constraints

- **Simple > clever.** If two solutions exist, pick the one a junior dev can read in 30 seconds.
- **No premature abstractions.** Don't create helpers, base classes, or utilities unless used in 3+ places.
- **No speculative features.** Only build what is in PROJECT_PLAN.md. Do not add "nice to have" features.
- **No backwards-compatibility hacks.** If something is removed, remove it completely.
- **Never suppress errors silently.** All caught exceptions must be logged before continuing.

---

## Backend Rules (Flask / Python)

### Structure
- Use the Flask app factory pattern (`create_app` in `app/__init__.py`). Never use a global `app` instance.
- All route logic lives in `routes/`. Business logic lives in `services/`. Data shape lives in `schemas/`.
- Config is always read from environment variables via `config.py`. No hardcoded values.

### Validation
- All incoming request data is validated by a Marshmallow schema before touching the database.
- Validation errors return HTTP 400 with format: `{ "error": "...", "field": "..." }`
- The `amount` field must always be a positive number. Reject zero and negative values.
- The `date` field must never be in the future. Reject future dates at the schema level.
- The `category` field, if provided, must be one of the valid Category enum values.

### Database
- Use SQLAlchemy models. Never write raw SQL strings.
- Never delete data with `db.drop_all()` in production config. Only in test config.
- All DB changes go through model methods or direct ORM calls — no ad-hoc queries in route handlers.

### Error Responses
- All error responses use this exact format:
  ```json
  { "error": "Human-readable message", "field": "field_name_or_null" }
  ```
- Use HTTP 400 for validation errors, 404 for not found, 500 for unexpected server errors.
- 500 errors must log the full exception traceback before returning the response.

### AI Integration (ai_categorizer.py)
- The AI categorizer may only be called from `services/ai_categorizer.py`. Never call the Claude API directly from a route.
- The categorizer must have a hard timeout (5 seconds). If it exceeds this, return `"Other"`.
- The AI response must always be validated against the Category enum. If the AI returns an invalid category, use `"Other"` and log a warning.
- AI failures must never cause the expense creation request to fail. The expense saves with `"Other"` as fallback.

### Logging
- Log every request: method, path, response status, duration.
- Log every AI categorization: description → category, and whether it was AI or fallback.
- Log every validation error: the field and the rejected value.
- Use Python's standard `logging` module. No print statements in application code.

---

## Frontend Rules (React)

### Structure
- All API calls go through `src/api/client.js`. No direct `fetch` calls in components.
- Components are in `src/components/`. Each component is one file, one default export.
- No component exceeds 150 lines. If it does, split it.

### Validation
- The form must validate client-side before submitting (mirrors backend rules).
- Amount must be a positive number. Description must be non-empty. Date must not be future.
- Client-side validation does not replace server-side validation — both must exist.

### Error Handling
- All API errors must be caught and displayed via the `ErrorBanner` component.
- Never swallow errors silently. Never log and ignore.

### State
- Use React's built-in `useState` and `useEffect`. No external state library needed.
- No global state. Each page manages its own state.

---

## Testing Rules

- Every validation rule in the backend must have at least one test case.
- Every endpoint must have a happy-path and an error-path test.
- The AI categorizer fallback (AI failure → returns "Other") must be tested with a mock.
- Tests use a separate in-memory SQLite database — never the development database.
- Tests must pass before any phase is considered complete.

---

## What AI Should NOT Do

- Do not add authentication or user sessions (out of scope).
- Do not add pagination (out of scope for this assessment).
- Do not add a frontend routing library (React Router) unless explicitly planned.
- Do not use TypeScript — this project is JavaScript only on the frontend.
- Do not use async SQLAlchemy — use the synchronous ORM.
- Do not add Docker or deployment config unless asked.
- Do not modify `PROJECT_PLAN.md` — it is the source of truth for scope.
