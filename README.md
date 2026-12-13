<<<<<<< HEAD
<<<<<<< HEAD
# IBList - To-Do List Web Application Backend

A FastAPI-based backend for a multi-user to-do list application with secure authentication and data isolation.

## Features

### Authentication
- User registration with email and password
- Secure login with JWT tokens (HttpOnly cookies)
- Session persistence with refresh tokens
- Password change functionality
- Protected API endpoints

### Security
- Passwords hashed with bcrypt
- JWT tokens with automatic refresh
- HttpOnly cookies for CSRF protection
- Rate limiting on authentication endpoints
- User data isolation (users can only access their own data)
- Security headers middleware

## Tech Stack

- **Framework**: FastAPI 0.115+
- **Database**: SQLite (development) / PostgreSQL (production)
- **ORM**: SQLAlchemy 2.0+
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose) + bcrypt
- **Validation**: Pydantic 2.9+
- **Rate Limiting**: slowapi

## Project Structure

```
Backend_IBL/
├── app/
│   ├── core/           # Security, config, rate limiting
│   ├── db/             # Database session
│   ├── models/         # SQLAlchemy models
│   ├── schemas/        # Pydantic schemas
│   ├── services/       # Business logic
│   ├── routers/        # API endpoints
│   ├── dependencies.py # Dependency injection
│   └── main.py         # FastAPI app factory
├── alembic/            # Database migrations
├── .env                # Environment variables
├── requirements.txt    # Python dependencies
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.11 or higher
- pip

### Installation

1. **Clone the repository and navigate to the project**:
   ```bash
   cd Backend_IBL
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   - Copy `.env` and update values as needed
   - Generate a secure SECRET_KEY:
     ```bash
     python -c "import secrets; print(secrets.token_hex(32))"
     ```

5. **Run database migrations**:
   ```bash
   alembic upgrade head
   ```

6. **Start the development server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at: `http://localhost:8000`

API documentation (Swagger UI): `http://localhost:8000/docs`

## API Endpoints

### Health
- `GET /health` - Basic health check
- `GET /health/db` - Database connectivity check

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login (returns JWT in cookie)
- `POST /api/auth/logout` - Logout (clears cookies)
- `GET /api/auth/me` - Get current user info
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/change-password` - Change password (authenticated)

## Development

### Running Tests
```bash
# Tests to be added
pytest
```

### Creating a Migration
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Code Style
Follow PEP 8 guidelines. Use type hints for all function signatures.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Environment (development/production) | `development` |
| `DEBUG` | Debug mode | `True` |
| `DATABASE_URL` | Database connection string | `sqlite:///./iblist.db` |
| `SECRET_KEY` | JWT signing key | (required in production) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | `60` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime | `7` |
| `BACKEND_CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |
| `FRONTEND_URL` | Frontend URL | `http://localhost:5173` |

## Security Considerations

1. **Never commit `.env` files** - They contain sensitive keys
2. **Use strong SECRET_KEY in production** - Generate with `secrets.token_hex(32)`
3. **Enable HTTPS in production** - Required for secure cookies
4. **Keep dependencies updated** - Regularly run `pip list --outdated`
5. **Review rate limits** - Adjust based on your traffic patterns

## Deployment

### Production Checklist
- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Generate and set a strong `SECRET_KEY`
- [ ] Use PostgreSQL instead of SQLite
- [ ] Configure proper CORS origins
- [ ] Enable HTTPS
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy
- [ ] Review and adjust rate limits

### Recommended Platforms
- Render
- Railway
- Fly.io
- AWS/GCP/Azure

## License

MIT License

## Contributors

- Team IBList

## Support

For issues or questions, please open an issue on the repository.
=======
=======
>>>>>>> origin/main
# To-do-list-backend
Team ImpactBridge AI to do list backend. 
Stack
-Supabase for auth services.
<<<<<<< HEAD
>>>>>>> 6c75a9cae434eb01499341154d6fa2a29b21d964
=======
>>>>>>> origin/main
