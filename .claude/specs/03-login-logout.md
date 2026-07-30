# Spec: Login and Logout

## Overview
This feature implements real authentication for Spendly: a working `POST /login` that verifies a user's email and password against the `users` table and starts a signed-cookie session, and a working `GET /logout` that ends that session. It builds directly on the registration feature (Step 2), which already creates hashed-password user accounts but deliberately stops short of logging anyone in. Without this step, there is no way for a registered user to actually access any part of the app that depends on knowing who they are — this is the foundation every later authenticated feature (profile, expenses) depends on.

## Depends on
- Step 1 — Database Setup (`get_db()`, `init_db()`, `users` table schema)
- Step 2 — Registration (`create_user()`, working `POST /register`, `login.html` / `register.html` templates already in place)

## Routes
- `GET /login` — renders the login form — public (already implemented, no change needed)
- `POST /login` — verifies email + password, starts session on success, re-renders form with error on failure — public
- `GET /logout` — clears the session and redirects to `/` — logged-in (safe no-op if already logged out: just redirect to `/`)

## Database changes
No database changes. The `users` table (from `database/db.py`) already has everything needed: `id`, `name`, `email`, `password_hash`. This step adds a new **function**, not a schema change:
- `get_user_by_email(email)` in `database/db.py` — parameterized `SELECT` returning the user row (or `None`) so `app.py` can verify credentials without inlining SQL in the route.

## Templates
- **Create:** none — `templates/login.html` already exists and already posts to `/login` with `email` + `password` fields and an `{% if error %}` block; no template changes needed for the form itself.
- **Modify:**
  - `templates/base.html` — nav currently always shows "Sign in" / "Get started" regardless of auth state. Add a session check (e.g. `{% if session.user_id %}`) so logged-in users see "Profile" / "Logout" links instead. `session` must be passed to templates or accessed via Flask's default Jinja `session` global (Flask injects `session` into template context automatically, so no extra `render_template` argument is required).

## Files to change
- `app.py` — set `app.secret_key`; change `/login` to accept `GET, POST`; implement credential verification and session creation; implement `/logout` to clear session and redirect (replacing the raw string stub)
- `database/db.py` — add `get_user_by_email(email)`
- `templates/base.html` — conditional nav based on `session.user_id`
- `CLAUDE.md` — update the routes table: `GET /logout` moves from "Stub — Step 3" to "Implemented"; clarify `/login` covers both GET and POST

## Files to create
None.

## New dependencies
No new dependencies. `werkzeug.security.check_password_hash` (companion to the already-used `generate_password_hash`) covers credential verification, and Flask's built-in `session` (signed cookie, needs only `app.secret_key`) covers session state. Both are already available via `flask` and `werkzeug` in `requirements.txt`.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only (`?` placeholders, no f-strings in SQL)
- Passwords hashed with werkzeug — verify with `check_password_hash`, never compare plaintext, never log password values
- Use CSS variables — never hardcode hex values (reuse existing `.auth-*` classes already styled in `style.css`; no new CSS should be needed)
- All templates extend `base.html`
- `app.secret_key` must be set before any `session` write, or Flask will raise `RuntimeError`
- On failed login, show a single generic error (e.g. "Invalid email or password") — do not reveal whether the email exists or the password was wrong, and do not repopulate the password field
- `GET /logout` must render/redirect properly, not return a raw string, per the "no raw string returns once implemented" rule
- DB logic (the new `get_user_by_email`) belongs only in `database/db.py`, never inlined in `app.py`

## Definition of done
- [ ] Visiting `/login` and submitting valid credentials for a seeded/registered user redirects to `/` (or another sensible landing point) and the session persists across requests
- [ ] Visiting `/login` and submitting an invalid email or wrong password re-renders `login.html` with a generic "Invalid email or password" error, and the password field is not repopulated
- [ ] After logging in, the nav in `base.html` shows "Profile" / "Logout" instead of "Sign in" / "Get started"
- [ ] Visiting `/logout` while logged in clears the session and redirects to `/`, after which the nav reverts to "Sign in" / "Get started"
- [ ] Visiting `/logout` while already logged out does not error — it redirects to `/` cleanly
- [ ] Restarting the Flask dev server does not log the user out unexpectedly within the same browser session (cookie-based session persists as expected)
- [ ] No plaintext password ever appears in server logs, redirects, or rendered HTML
- [ ] `pytest` passes with no regressions to existing registration tests
