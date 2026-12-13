# PostgreSQL Configuration Guide

This guide explains how to switch from SQLite to PostgreSQL for the IBList backend.

## Prerequisites

1. PostgreSQL server installed and running
2. Database and user credentials ready

## Step-by-Step Setup

### 1. Install PostgreSQL Driver

Add `psycopg2-binary` to your requirements:

```bash
pip install psycopg2-binary
```

Or add to `requirements.txt`:
```txt
psycopg2-binary>=2.9.0
```

Then install:
```bash
pip install -r requirements.txt
```

### 2. Update `.env` File

Open `c:\Users\BDIC\ATF\Backend_IBL\.env` and update the `DATABASE_URL`:

#### PostgreSQL Connection String Format:
```
postgresql://{user}:{password}@{host}:{port}/{database}
```

#### Example Configurations:

**Local PostgreSQL (default port 5432):**
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/iblist
```

**Remote PostgreSQL Server:**
```env
DATABASE_URL=postgresql://dbuser:dbpassword@192.168.1.100:5432/iblist_production
```

**With Special Characters in Password:**
If your password contains special characters, URL-encode them:
```env
DATABASE_URL=postgresql://user:p%40ssw0rd@localhost:5432/iblist
```
(Where `%40` = `@`)

**PostgreSQL with SSL:**
```env
DATABASE_URL=postgresql://user:password@host:5432/dbname?sslmode=require
```

**Cloud PostgreSQL (Heroku, Railway, etc):**
```env
DATABASE_URL=postgresql://user:pass@host.amazonaws.com:5432/dbname?sslmode=require
```

### 3. Create PostgreSQL Database

Connect to PostgreSQL and create the database:

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE iblist;

# Create user (optional - if not using postgres user)
CREATE USER iblist_user WITH PASSWORD 'your_secure_password';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE iblist TO iblist_user;

# Exit
\q
```

### 4. Update Alembic Configuration (Optional)

If you need to adjust Alembic settings, check `alembic.ini`:

```ini
# This line is typically not needed as we use DATABASE_URL from env
# But if you want to override:
# sqlalchemy.url = postgresql://user:pass@localhost/dbname
```

The current setup reads from `app.core.config.settings.DATABASE_URL`, so no changes needed.

### 5. Run Database Migrations

Apply all migrations to create tables in PostgreSQL:

```bash
# Check current migration status
alembic current

# Apply all migrations
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 4cbf1995db22, baseline_schema
INFO  [alembic.runtime.migration] Running upgrade 4cbf1995db22 -> 05bb4cc58ad2, add_password_changed_at_to_users
INFO  [alembic.runtime.migration] Running upgrade 05bb4cc58ad2 -> c6bc02e3dbfd, add_soft_delete_to_all_tables
INFO  [alembic.runtime.migration] Running upgrade c6bc02e3dbfd -> dbe32f110bf0, add_role_and_permissions_to_users
```

### 6. Create Super Admin User

```bash
python -m app.scripts.create_super_admin
```

### 7. Start the Server

```bash
uvicorn app.main:app --reload
```

## Common PostgreSQL Connection Strings

### Development (Local)
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/iblist_dev
```

### Production (Local)
```env
DATABASE_URL=postgresql://iblist_user:strong_password_here@localhost:5432/iblist_prod
```

### Docker Compose
```env
DATABASE_URL=postgresql://postgres:postgres@db:5432/iblist
```

### AWS RDS
```env
DATABASE_URL=postgresql://admin:password@mydb.123456.us-east-1.rds.amazonaws.com:5432/iblist
```

### Google Cloud SQL
```env
DATABASE_URL=postgresql://user:password@/dbname?host=/cloudsql/project:region:instance
```

### Heroku (automatically provided)
```env
# Heroku sets this automatically
DATABASE_URL=postgresql://user:pass@ec2-host.compute-1.amazonaws.com:5432/db?sslmode=require
```

## Environment Variables Reference

Update these in your `.env` file:

```env
# Environment
ENVIRONMENT=production
DEBUG=False

# Database - UPDATE THIS LINE
DATABASE_URL=postgresql://user:password@host:port/database

# Security - GENERATE NEW SECRET KEY
SECRET_KEY=your_generated_secret_key_here

# JWT
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
PASSWORD_RESET_EXPIRE_HOURS=2

# CORS
BACKEND_CORS_ORIGINS=["https://yourdomain.com"]

# Frontend
FRONTEND_URL=https://yourdomain.com
```

## Verification

### 1. Check Database Connection

```python
# Test connection
python -c "from app.db.session import engine; print('Connected:', engine.connect())"
```

### 2. Verify Tables Exist

```bash
# Connect to PostgreSQL
psql -U your_user -d iblist

# List all tables
\dt

# Expected tables:
# - users
# - todo_lists
# - todo_items
# - alembic_version

# Exit
\q
```

### 3. Run Tests

```bash
# Run auth tests
python test_auth.py

# Run admin tests
python test_admin.py
```

## Migrating Data from SQLite to PostgreSQL

If you have existing data in SQLite and want to migrate:

### Option 1: Using pgloader

```bash
# Install pgloader
# On Ubuntu/Debian:
sudo apt-get install pgloader

# On macOS:
brew install pgloader

# Migrate data
pgloader sqlite://./iblist.db postgresql://user:pass@localhost/iblist
```

### Option 2: Manual Export/Import

```bash
# 1. Export from SQLite
sqlite3 iblist.db .dump > backup.sql

# 2. Convert SQLite syntax to PostgreSQL (requires manual editing)
# - Change AUTOINCREMENT to SERIAL
# - Update date/time formats
# - Fix any SQLite-specific syntax

# 3. Import to PostgreSQL
psql -U user -d iblist < backup_converted.sql
```

### Option 3: Python Script

```python
# create_migration_script.py
from app.db.session import SessionLocal
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Old SQLite database
old_engine = create_engine("sqlite:///./iblist.db")
# New PostgreSQL database
new_engine = create_engine("postgresql://user:pass@localhost/iblist")

# TODO: Write migration logic to copy data
```

## Troubleshooting

### Cannot Connect to PostgreSQL

**Error**: `could not connect to server`

**Solutions**:
1. Verify PostgreSQL is running: `sudo systemctl status postgresql`
2. Check if PostgreSQL is listening: `netstat -an | grep 5432`
3. Verify host and port in connection string
4. Check firewall rules

### Authentication Failed

**Error**: `FATAL: password authentication failed`

**Solutions**:
1. Verify username and password
2. Check `pg_hba.conf` for authentication settings
3. URL-encode special characters in password

### Database Does Not Exist

**Error**: `FATAL: database "iblist" does not exist`

**Solution**:
```bash
createdb iblist
# Or using psql:
psql -U postgres -c "CREATE DATABASE iblist;"
```

### Permission Denied

**Error**: `permission denied for relation users`

**Solution**:
```bash
psql -U postgres -d iblist
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_user;
```

### SSL Required

**Error**: `FATAL: SSL connection required`

**Solution**:
Add `?sslmode=require` to connection string:
```env
DATABASE_URL=postgresql://user:pass@host:5432/db?sslmode=require
```

### Migration Fails

**Error**: Various migration errors

**Solutions**:
1. Drop all tables and re-run migrations:
```bash
# Dangerous - drops all data!
psql -U user -d iblist -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
alembic upgrade head
```

2. Check Alembic version table:
```bash
psql -U user -d iblist -c "SELECT * FROM alembic_version;"
```

## Performance Optimization

### Create Indexes

The migrations should handle this, but verify:

```sql
-- Check existing indexes
SELECT * FROM pg_indexes WHERE schemaname = 'public';

-- Users table indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_deleted_at ON users(deleted_at);

-- Todo lists indexes
CREATE INDEX IF NOT EXISTS idx_todo_lists_user_id ON todo_lists(user_id);
CREATE INDEX IF NOT EXISTS idx_todo_lists_deleted_at ON todo_lists(deleted_at);

-- Todo items indexes
CREATE INDEX IF NOT EXISTS idx_todo_items_list_id ON todo_items(list_id);
CREATE INDEX IF NOT EXISTS idx_todo_items_deleted_at ON todo_items(deleted_at);
```

### Connection Pooling

For production, configure connection pool in `app/db/session.py`:

```python
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=20,          # Number of connections to maintain
    max_overflow=10,       # Number of connections to allow beyond pool_size
    pool_pre_ping=True,    # Test connections before using
    pool_recycle=3600,     # Recycle connections after 1 hour
)
```

## Production Checklist

Before deploying to production:

- [ ] Database created with strong password
- [ ] `DATABASE_URL` updated in `.env`
- [ ] `SECRET_KEY` generated and set
- [ ] `ENVIRONMENT=production` and `DEBUG=False`
- [ ] All migrations applied successfully
- [ ] Super admin user created
- [ ] Database backups configured
- [ ] SSL/TLS enabled for database connection
- [ ] Connection pooling configured
- [ ] Monitoring and logging set up
- [ ] Firewall rules configured
- [ ] Regular backup schedule established

## Backup and Restore

### Backup Database

```bash
# Full backup
pg_dump -U user -d iblist > backup_$(date +%Y%m%d).sql

# Compressed backup
pg_dump -U user -d iblist | gzip > backup_$(date +%Y%m%d).sql.gz

# Backup specific tables
pg_dump -U user -d iblist -t users -t todo_lists > partial_backup.sql
```

### Restore Database

```bash
# Restore from backup
psql -U user -d iblist < backup.sql

# Restore from compressed backup
gunzip -c backup.sql.gz | psql -U user -d iblist
```

## Support

For PostgreSQL-specific issues:
- PostgreSQL Documentation: https://www.postgresql.org/docs/
- SQLAlchemy PostgreSQL: https://docs.sqlalchemy.org/en/20/dialects/postgresql.html
- Alembic with PostgreSQL: https://alembic.sqlalchemy.org/

For application issues, check the main README.md and RBAC_DOCUMENTATION.md.
