# PostgreSQL Quick Start Guide

## 🚀 Quick Setup (3 Steps)

### 1. Install PostgreSQL Driver
```bash
pip install psycopg2-binary
```

### 2. Update `.env` File
Open `c:\Users\BDIC\ATF\Backend_IBL\.env` and change this line:

**FROM:**
```env
DATABASE_URL=sqlite:///./iblist.db
```

**TO:**
```env
DATABASE_URL=postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE
```

**Example (Local PostgreSQL):**
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/iblist
```

### 3. Run Migrations
```bash
# Create the database first in PostgreSQL
createdb iblist

# Then run migrations
alembic upgrade head

# Create admin user
python -m app.scripts.create_super_admin
```

## 📝 Connection String Format

```
postgresql://[user]:[password]@[host]:[port]/[database]
```

**Common Examples:**

| Scenario | Connection String |
|----------|------------------|
| **Local Dev** | `postgresql://postgres:postgres@localhost:5432/iblist_dev` |
| **Local Prod** | `postgresql://iblist_user:strong_pass@localhost:5432/iblist` |
| **Docker** | `postgresql://postgres:postgres@db:5432/iblist` |
| **Remote Server** | `postgresql://user:pass@192.168.1.100:5432/iblist` |
| **With SSL** | `postgresql://user:pass@host:5432/db?sslmode=require` |

## 🔑 Special Characters in Password?

If your password contains special characters like `@`, `#`, `%`, etc., you need to URL-encode them:

| Character | Encoded |
|-----------|---------|
| `@` | `%40` |
| `#` | `%23` |
| `%` | `%25` |
| `&` | `%26` |
| `+` | `%2B` |
| `=` | `%3D` |

**Example:**
- Password: `p@ssw0rd!`
- Encoded: `p%40ssw0rd!`
- Connection: `postgresql://user:p%40ssw0rd!@localhost:5432/iblist`

## 🗄️ Create Database

**Option 1: Command Line**
```bash
createdb iblist
```

**Option 2: psql**
```bash
psql -U postgres
CREATE DATABASE iblist;
\q
```

**Option 3: With User**
```bash
psql -U postgres
CREATE DATABASE iblist;
CREATE USER iblist_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE iblist TO iblist_user;
\q
```

## ✅ Verify Connection

```bash
# Test database connection
python -c "from app.db.session import engine; print('✅ Connected!' if engine.connect() else '❌ Failed')"

# Check tables exist
alembic current

# View tables in PostgreSQL
psql -U your_user -d iblist -c "\dt"
```

## 🔧 Troubleshooting

### "Could not connect to server"
- ✅ Check PostgreSQL is running: `pg_isready`
- ✅ Verify host/port in connection string
- ✅ Check firewall rules

### "Password authentication failed"
- ✅ Verify username and password
- ✅ URL-encode special characters
- ✅ Check `pg_hba.conf` settings

### "Database does not exist"
```bash
createdb iblist
```

### "Permission denied"
```bash
psql -U postgres -d iblist
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_user;
\q
```

## 📋 Full `.env` Example

```env
# Environment
ENVIRONMENT=development
DEBUG=True

# Database - CHANGE THIS
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/iblist

# Security - Generate: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your_generated_secret_key_here

# JWT
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
PASSWORD_RESET_EXPIRE_HOURS=2

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]

# Frontend
FRONTEND_URL=http://localhost:5173
```

## 📚 Need More Details?

See the full guide: `POSTGRES_SETUP.md`
