# Personal Journal API

A simple REST API built with FastAPI and PostgreSQL for managing personal journal entries with mood tracking, tagging, and weekly summaries.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| FastAPI | Web framework |
| PostgreSQL | Database |
| SQLAlchemy | ORM |
| Pydantic v2 | Data validation |
| psycopg2 | PostgreSQL adapter |
| Uvicorn | ASGI server |

---

## Project Structure

```
app/
├── main.py                  # App entry point, table creation, router registration
├── db/
│   ├── base.py              # SQLAlchemy declarative base
│   └── session.py           # DB engine and session factory
├── models/
│   ├── user.py              # User model
│   ├── journal.py           # JournalEntry model + entry_tags association table
│   ├── tag.py               # Tag model
│   └── summary.py           # WeeklySummary model
├── schemas/
│   ├── journal.py           # Journal request/response schemas
│   ├── tag.py               # Tag request/response schemas
│   └── summary.py           # Summary request/response schemas
├── api/
│   ├── users.py             # User creation endpoints
│   ├── journal.py           # Journal CRUD endpoints
│   ├── tags.py              # Tag management endpoints
│   ├── summary.py           # Weekly summary endpoints
│   └── insights.py          # Analytics endpoints
└── services/
    └── summary_service.py   # Business logic for generating summaries
```

---

## Setup Instructions

### 1. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

---

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Install PostgreSQL

Download and install from: https://www.postgresql.org/download/

During installation, set a password for the `postgres` user. Remember it — you'll need it below.

---

### 4. Create the database

Open a terminal and connect to PostgreSQL:

```bash
psql -U postgres
```

Then run:

```sql
CREATE DATABASE journaldb;
\q
```

---

### 5. Configure the database connection

Copy the example env file:

```bash
cp .env.example .env
```

Edit `.env` and replace `password` with your actual PostgreSQL password:

```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/journaldb
```

> If you use a different username, host, or port, update accordingly.

---

### 6. Create database tables

Tables are created **automatically** when the app starts. No migration tool needed.

The line in `app/main.py` that does this:

```python
Base.metadata.create_all(bind=engine)
```

---

### 7. Run the server

```bash
uvicorn app.main:app --reload
```

The API will be live at: **http://localhost:8000**

---

### 8. Access Swagger Docs

Open your browser and go to:

**http://localhost:8000/docs**

All endpoints are listed there and can be tested interactively.

---

## Example API Flow

Follow these steps in Swagger to try the API end to end.

### Step 1 — Create a user

```
POST /users/
{
  "name": "Alice"
}
```

Copy the `id` from the response. You will use it as `user_id` in every other request.

---

### Step 2 — Create some tags

```
POST /tags/
{ "name": "work" }

POST /tags/
{ "name": "personal" }

POST /tags/
{ "name": "ideas" }
```

Copy each tag's `id` for use when creating journal entries.

---

### Step 3 — Create a journal entry

```
POST /journal/
{
  "user_id": "<your-user-id>",
  "title": "A productive Monday",
  "content": "Finished the project report and felt really accomplished.",
  "mood": "happy",
  "is_favorite": false,
  "tag_ids": ["<tag-id-for-work>"]
}
```

---

### Step 4 — List entries with filters

```
GET /journal/?user_id=<user-id>
GET /journal/?user_id=<user-id>&mood=happy
GET /journal/?user_id=<user-id>&tag=work
GET /journal/?user_id=<user-id>&from_date=2024-01-01T00:00:00
```

---

### Step 5 — Update an entry

```
PUT /journal/<entry-id>
{
  "mood": "neutral",
  "is_favorite": true
}
```

---

### Step 6 — Generate a weekly summary

```
POST /summary/generate
{
  "user_id": "<user-id>",
  "week_start": "2024-01-01",
  "week_end": "2024-01-07"
}
```

Response includes `total_entries`, `dominant_mood`, and `most_used_tags`.

---

### Step 7 — View insights

```
GET /insights/mood-distribution?user_id=<user-id>
GET /insights/top-tags?user_id=<user-id>
GET /insights/entries-per-day?user_id=<user-id>
```

---

## API Endpoints Reference

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users/` | Create a user |
| GET | `/users/` | List all users |

### Journal
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/journal/` | Create a journal entry |
| GET | `/journal/` | List entries (filter by mood, tag, date) |
| GET | `/journal/{id}` | Get a single entry |
| PUT | `/journal/{id}` | Update an entry |
| DELETE | `/journal/{id}` | Delete an entry |

### Tags
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tags/` | Create a tag |
| GET | `/tags/` | List all tags |
| DELETE | `/tags/{id}` | Delete a tag |

### Summary
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/summary/generate` | Generate a weekly summary |
| GET | `/summary/latest` | Get the latest summary |
| GET | `/summary/history` | Get all summaries |

### Insights
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/insights/mood-distribution` | Count of entries per mood |
| GET | `/insights/top-tags` | Top 10 most used tags |
| GET | `/insights/entries-per-day` | Entry count per calendar day |

---

## Notes

- All IDs are UUIDs — copy them from responses when making follow-up requests.
- `mood` is a free-text field. Common values: `happy`, `sad`, `neutral`, `anxious`, `excited`.
- Deleting a user cascades to their entries and summaries.
- Deleting a tag removes it from all entries (junction table rows are deleted via CASCADE).
- The weekly summary computes: total entries, dominant mood, and top 3 tags — all from the database.
