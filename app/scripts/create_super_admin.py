"""
Script to create a Super Admin user

Usage:
    python -m app.scripts.create_super_admin

This script creates the first super admin user for the system.
Run this after initial deployment to set up system administration.
"""

import sys
from getpass import getpass
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.admin_service import AdminService
from app.core.roles import Role


def create_super_admin():
    """Interactive script to create a super admin user"""
    
    print("=" * 60)
    print("IBList - Create Super Admin User")
    print("=" * 60)
    print()
    print("This script will create a super admin user with full system access.")
    print("Super admins can:")
    print("  - Manage all users and roles")
    print("  - Access and modify all content")
    print("  - Recover deleted data")
    print("  - Configure system settings")
    print()
    
    # Get user input
    name = input("Enter admin name: ").strip()
    if not name:
        print("❌ Error: Name cannot be empty")
        sys.exit(1)
    
    email = input("Enter admin email: ").strip()
    if not email:
        print("❌ Error: Email cannot be empty")
        sys.exit(1)
    
    if "@" not in email:
        print("❌ Error: Invalid email format")
        sys.exit(1)
    
    password = getpass("Enter admin password (min 8 characters): ")
    if len(password) < 8:
        print("❌ Error: Password must be at least 8 characters")
        sys.exit(1)
    
    password_confirm = getpass("Confirm password: ")
    if password != password_confirm:
        print("❌ Error: Passwords do not match")
        sys.exit(1)
    
    print()
    print("Creating super admin user...")
    
    # Create user in database
    db: Session = SessionLocal()
    try:
        user = AdminService.create_admin_user(
            db=db,
            name=name,
            email=email,
            password=password,
            role=Role.SUPER_ADMIN
        )
        
        print()
        print("✅ Super admin user created successfully!")
        print()
        print(f"  ID:    {user.id}")
        print(f"  Name:  {user.name}")
        print(f"  Email: {user.email}")
        print(f"  Role:  {user.role}")
        print()
        print("You can now log in with these credentials.")
        print()
        
    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    create_super_admin()
