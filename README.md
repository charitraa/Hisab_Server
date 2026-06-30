# hisab_backend

Django REST Framework backend for the Hisab expense-tracking app (Flutter client).
JWT auth with phone numbers, SMS-driven transaction categorisation, and budgets
with threshold alerts.

## Stack

- Django 6 + Django REST Framework
- `djangorestframework-simplejwt` for JWT auth
- PostgreSQL (via `psycopg2-binary`)
- `django-cors-headers` (all origins allowed in dev for the Flutter client)
- `python-decouple` for env config

## Architecture

Every app follows a strict layering:

```
Model → Repository → Service → Serializer → View → URL
```

- **Repository** — the only place that touches the ORM.
- **Service** — business logic, orchestration, cross-app calls.
- **View** — thin `APIView` classes (no ViewSets), parse/serialise only.

All responses use a common envelope:

```json
{ "success": true, "data": ..., "message": "" }
```

implemented in `core/responses.py`, with errors wrapped by
`core/exceptions.py` (`EXCEPTION_HANDLER` in settings).

### Apps

| App            | Responsibility                                                        |
|----------------|-----------------------------------------------------------------------|
| `users`        | Custom phone-number `User`, JWT register/login/refresh                |
| `categories`   | Global + user spending categories, the `Other` fallback              |
| `transactions` | `Transaction` model; orchestrates categorisation + budget check       |
| `budgets`      | `Budget` + `BudgetAlert`, post-transaction threshold checks, FCM hook |
| `dashboard`    | Analytics aggregates: summary, daily trend, category/source breakdown, top merchants |

## Setup

```bash
python3 -m venv env
./env/bin/pip install -r requirements.txt
cp .env.example .env          # adjust DB credentials etc.
```

### Database

Point `.env` at a running PostgreSQL with a `hisab` database/role, then:

```bash
./env/bin/python manage.py migrate
./env/bin/python manage.py seed_categories
./env/bin/python manage.py createsuperuser           # phone_number + full_name
./env/bin/python manage.py runserver
```

> A throwaway local Postgres for development can be run without root:
> ```bash
> initdb -D .pgdata -U "$USER" --auth=trust
> pg_ctl -D .pgdata -o "-p 5432" -l .pgdata/server.log start
> psql -p 5432 -U "$USER" -d postgres -c "CREATE ROLE hisab LOGIN SUPERUSER PASSWORD 'hisab';"
> psql -p 5432 -U "$USER" -d postgres -c "CREATE DATABASE hisab OWNER hisab;"
> ```

## API

Base path: `/api/`. All endpoints require `Authorization: Bearer <access>`
**except** auth endpoints and the public SMS-template list.

### Auth (`/api/auth/`)
| Method | Path         | Body                                   |
|--------|--------------|----------------------------------------|
| POST   | `register/`  | `phone_number`, `password`, `full_name`|
| POST   | `login/`     | `phone_number`, `password`             |
| POST   | `refresh/`   | `refresh`                              |

Phone numbers must match `+977` followed by 9–10 digits.

### Categories (`/api/categories/`)
- `GET` list global + own categories · `POST` create a personal category

### Transactions (`/api/transactions/`)
- `GET` list own · `POST` create. On create, an uncategorised transaction is
  auto-categorised from its `merchant`, then budgets are re-checked.

### Budgets
- `GET /api/budgets/` — active budgets with computed `current_spent` & `percentage_used`
- `POST /api/budgets/` — create (`category` null = overall budget)
- `PUT /api/budgets/{id}/` · `DELETE /api/budgets/{id}/` (soft delete)
- `GET /api/budget-alerts/` — unread alerts
- `POST /api/budget-alerts/{id}/mark-read/`

A debit transaction crossing a budget's `alert_at_percentage` creates one
`BudgetAlert` per budget per period and calls the
`BudgetService.send_budget_alert_push()` FCM placeholder.

### Dashboard (`/api/dashboard/`)
All endpoints accept an optional `?month=YYYY-MM` query param to scope results
to a specific month (defaults to the current month).

| Method | Path               | Description                                   |
|--------|--------------------|-----------------------------------------------|
| GET    | `summary/`         | Total spent, income, net, transaction count   |
| GET    | `daily-trend/`     | Per-day spending totals for the month         |
| GET    | `by-category/`     | Spending grouped by category                  |
| GET    | `top-merchants/`   | Top merchants by total spend                  |
| GET    | `source-breakdown/`| Spending split by transaction source          |
