# IBList Backend - Quick Start Guide

## 🚀 Getting Started

### Prerequisites
- Python 3.11 or higher
- pip

### Setup (Already Done!)

The project has been set up and is currently running. Here's what was done:

1. ✅ Created virtual environment
2. ✅ Installed all dependencies
3. ✅ Created database and ran migrations
4. ✅ Started development server

### Current Status

**Server is running at**: http://localhost:8000

**API Documentation**: http://localhost:8000/docs

**Health Check**: http://localhost:8000/health

---

## 📡 Testing the API

### Using the Interactive Docs (Swagger UI)

Visit http://localhost:8000/docs in your browser to interact with the API visually.

### Using curl

#### 1. Health Check
```bash
curl http://localhost:8000/health
```

#### 2. Register a User
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "password123"
  }'
```

#### 3. Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }' \
  -c cookies.txt
```

#### 4. Get Current User (Authenticated)
```bash
curl http://localhost:8000/api/auth/me \
  -b cookies.txt
```

#### 5. Logout
```bash
curl -X POST http://localhost:8000/api/auth/logout \
  -b cookies.txt
```

### Using Python (httpx)

Run the included test script:
```bash
.\venv\Scripts\Activate.ps1
python test_auth.py
```

---

## 🛠️ Development Commands

### Start the Server
```bash
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Database Migrations

#### Create a new migration
```bash
.\venv\Scripts\Activate.ps1
alembic revision --autogenerate -m "description of changes"
```

#### Apply migrations
```bash
.\venv\Scripts\Activate.ps1
alembic upgrade head
```

#### Rollback last migration
```bash
.\venv\Scripts\Activate.ps1
alembic downgrade -1
```

#### View migration history
```bash
.\venv\Scripts\Activate.ps1
alembic history
```

### Database Management

#### Reset database (development only)
```bash
# Delete the database file
Remove-Item iblist.db

# Recreate and run migrations
.\venv\Scripts\Activate.ps1
alembic upgrade head
```

#### View database content (SQLite)
```bash
# Install sqlite3 or use a GUI tool like DB Browser for SQLite
sqlite3 iblist.db
```

---

## 📂 Project Structure

```
Backend_IBL/
├── app/                    # Application code
│   ├── core/              # Configuration, security, rate limiting
│   ├── db/                # Database session
│   ├── models/            # SQLAlchemy models (User, Token)
│   ├── schemas/           # Pydantic schemas (request/response)
│   ├── services/          # Business logic (auth_service)
│   ├── routers/           # API endpoints (auth, health)
│   ├── dependencies.py    # Shared dependencies
│   └── main.py            # Application factory
├── alembic/               # Database migrations
├── venv/                  # Virtual environment
├── .env                   # Environment variables
├── alembic.ini            # Alembic configuration
├── requirements.txt       # Python dependencies
├── test_auth.py           # Authentication tests
└── README.md              # Full documentation
```

---

## 🔑 Available API Endpoints

### Health
- `GET /health` - Basic health check
- `GET /health/db` - Database connectivity check

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login (returns JWT cookies)
- `POST /api/auth/logout` - Logout (clears cookies)
- `GET /api/auth/me` - Get current user info
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/change-password` - Change password

---

## 🧪 Testing

### Manual Testing
Use the test script:
```bash
.\venv\Scripts\Activate.ps1
python test_auth.py
```

### Interactive Testing
Visit http://localhost:8000/docs and use the "Try it out" feature.

---

## 📝 Environment Variables

Edit `.env` file to configure:

```env
ENVIRONMENT=development          # development or production
DEBUG=True                       # Enable debug mode
DATABASE_URL=sqlite:///./iblist.db  # Database connection
SECRET_KEY=change-me-in-production  # JWT signing key (CHANGE IN PRODUCTION!)
ACCESS_TOKEN_EXPIRE_MINUTES=60   # Access token lifetime
REFRESH_TOKEN_EXPIRE_DAYS=7      # Refresh token lifetime
```

---

## 🚨 Common Issues

### Port Already in Use
```bash
# Windows: Kill process on port 8000
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process

# Or use a different port
uvicorn app.main:app --reload --port 8001
```

### Import Errors
```bash
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies if needed
pip install -r requirements.txt
```

### Database Locked
```bash
# Close any applications using the database
# Or reset the database
Remove-Item iblist.db
alembic upgrade head
```

---

## 🎯 Next Steps

1. **Phase 3**: Build the To-Do Lists feature
   - Create TodoList model
   - Add list CRUD endpoints
   - Test list operations

2. **Phase 4**: Build the To-Do Items feature
   - Create TodoItem model
   - Add item CRUD endpoints
   - Implement toggle done/undone
   - Add open items counter

3. **Testing**: Create comprehensive test suite

4. **Deployment**: Deploy to production platform

---

## 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLAlchemy Documentation**: https://docs.sqlalchemy.org/
- **Alembic Documentation**: https://alembic.sqlalchemy.org/
- **Pydantic Documentation**: https://docs.pydantic.dev/

---

## 💡 Tips

- Always activate the virtual environment before running commands
- Use the interactive docs at `/docs` for quick testing
- Check server logs in the terminal for debugging
- Use Alembic for all database schema changes
- Keep `.env` out of version control (already in `.gitignore`)

---

## 🎉 You're All Set!

The backend is running and ready for development. Start building the to-do lists and items features next!
