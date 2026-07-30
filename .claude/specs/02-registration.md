# Spec: Registration

## Overview
This step makes account creation functional. Currently `GET /register` only renders
`register.html`; the form posts to `/register` but nothing handles that submission.
This step adds `POST /register` so a visitor can submit their name, email, and
password, have the password hashed and the user stored in the `users` table, and
be redirected to sign in. It builds directly on the database layer from Step 1 and
is a prerequisite for the login/session step that follows.

## Depends on
Step 1 (Database Setup) — requires `users` table, `get_db()`, and `init_db()` to
already exist and work, which they do.

## Routes
- `GET /register` — renders the registration form — public (already implemented, unchanged)
- `POST /register` — validates submitted name/email/password, creates the user, and
  redirects to `/login` on success; re-renders `register.html` with an `error` on
  failure (missing fields, invalid email, password too short, or duplicate email) — public

## Database changes
No database changes. The `users` table and its UNIQUE email constraint already
exist from Step 1 (`database/db.py`). This step adds a `create_user(name, email,
password)` helper function to `database/db.py` — no schema changes.

## Templates
- **Create:** none
- **Modify:** `templates/register.html` — no structural change required; it already
  posts to `/register` and already renders `{{ error }}` when present. Values
  entered by the user (name, email) should be re-populated in the form on
  validation failure so the user doesn't have to retype them.

## Files to change
- `app.py` — change `/register` to accept `["GET", "POST"]`, add validation and
  handling logic for the POST case
- `database/db.py` — add `create_user(name, email, password)` function
- `templates/register.html` — re-populate `name`/`email` field values on error

## Files to create
None.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (`generate_password_hash`), never stored or logged in plain text
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Validate on the server even though the form has client-side `required`/`type=email` attributes
- Duplicate email must be caught and shown as a friendly error, not a raw `sqlite3.IntegrityError`
- No session/login logic in this step — a successful registration redirects to `/login`, it does not log the user in

## Definition of done
- [ ] Submitting the register form with valid, unique data creates a row in `users` with a hashed password and redirects to `/login`
- [ ] Submitting with an email already in `users` (e.g. `demo@spendly.com`) re-renders `register.html` with an error and does not create a duplicate row
- [ ] Submitting with a missing name, email, or password re-renders `register.html` with an error
- [ ] Submitting with a password under 8 characters re-renders `register.html` with an error
- [ ] On validation failure, previously entered name/email are still shown in the form
- [ ] `GET /register` still renders the empty form as before
- [ ] No plaintext passwords appear in the database or in server logs
- [ ] App starts and runs without errors on port 5001
