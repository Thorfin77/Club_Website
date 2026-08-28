# Cyber × Backend Club — Django + DRF + Frontend

A single Django project containing:

- Django backend
- Django REST Framework API
- JWT authentication
- Member registration/login
- Member profile + XP + level
- Badge system
- Point transactions
- Admin dashboard
- Admin-only XP awarding
- Automatic badge unlocking
- Live leaderboard
- Responsive club frontend
- Discord section

## 1. Create and activate a virtual environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

## 2. Install packages

```bash
pip install -r requirements.txt
```

## 3. Apply migrations

```bash
python manage.py migrate
```

## 4. Create the first admin

```bash
python manage.py createsuperuser
```

The superuser is also a club admin because Django gives it `is_staff=True`.

## 5. Start the server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

Django serves the frontend and the DRF API from the same project.

## Authentication flow

The frontend sends:

POST `/api/auth/register/`

and

POST `/api/auth/login/`

The backend returns a JWT access token + refresh token.

The browser stores those tokens in localStorage for this learning project and sends:

`Authorization: Bearer <access_token>`

to protected API endpoints.

For a production deployment, consider a safer cookie-based token strategy, HTTPS, secure cookies and additional CSRF/security hardening.

## Admin XP flow

1. Create a normal member account.
2. Log in as the superuser/admin.
3. Open Dashboard → Admin Dashboard.
4. Select a member.
5. Enter points and an achievement reason.
6. Django creates a `PointTransaction`.
7. The member's XP is updated.
8. Any badge whose `min_xp` is reached is automatically created for that member.
9. The leaderboard immediately reflects the new XP.

Example:

`Completed XSS Lab #1` → `+30 XP`

If the member reaches 250 XP, the `Operator` badge is automatically awarded.

## Important production changes

Before deploying:

- Change `SECRET_KEY`.
- Set `DEBUG=False`.
- Configure `ALLOWED_HOSTS`.
- Use PostgreSQL instead of SQLite for a real deployment.
- Use HTTPS.
- Review JWT storage and consider HttpOnly secure cookies.
- Configure proper CORS/CSRF rules if frontend and backend are split.
- Add rate limiting, email verification and password reset.
- Keep Django admin protected separately.

## API endpoints

### Public

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/refresh/`
- `GET /api/leaderboard/`

### Authenticated member

- `GET /api/me/`
- `GET /api/me/transactions/`

### Club admin only

- `GET /api/admin/members/`
- `POST /api/admin/award-points/`

Example award request:

```json
{
  "member_id": 3,
  "points": 50,
  "reason": "Solved weekly SQL challenge"
}
```
