"""
Test script to verify RBAC migration and functionality
"""
import sqlite3
from app.core.roles import Role, Permission, get_role_permissions, has_permission

def test_database_schema():
    """Verify that role and permissions columns exist"""
    print("=" * 60)
    print("Testing RBAC Database Migration")
    print("=" * 60)
    
    conn = sqlite3.connect('iblist.db')
    cursor = conn.cursor()
    
    # Check users table schema
    print("\n1. Checking users table schema...")
    cursor.execute("PRAGMA table_info(users)")
    columns = {row[1]: row for row in cursor.fetchall()}
    
    assert 'role' in columns, "role column should exist"
    assert 'permissions' in columns, "permissions column should exist"
    print("   ✅ role column exists:", columns['role'])
    print("   ✅ permissions column exists:", columns['permissions'])
    
    # Check default role value
    print("\n2. Checking default role value...")
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='users'")
    table_sql = cursor.fetchone()[0]
    assert "'user'" in table_sql or "DEFAULT 'user'" in table_sql, "Default role should be 'user'"
    print("   ✅ Default role is set to 'user'")
    
    # Check role index
    print("\n3. Checking role index...")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND tbl_name='users'")
    indexes = [row[0] for row in cursor.fetchall()]
    assert any('role' in idx for idx in indexes), "role index should exist"
    print("   ✅ Role index exists")
    
    conn.close()

def test_role_enum():
    """Verify Role enum values"""
    print("\n4. Testing Role enum...")
    assert Role.USER == "user"
    assert Role.MODERATOR == "moderator"
    assert Role.ADMIN == "admin"
    assert Role.SUPER_ADMIN == "super_admin"
    print("   ✅ All role values correct")

def test_permission_enum():
    """Verify Permission enum values"""
    print("\n5. Testing Permission enum...")
    expected_permissions = [
        ("user:read", "USER_READ"),
        ("user:create", "USER_CREATE"),
        ("user:update", "USER_UPDATE"),
        ("user:delete", "USER_DELETE"),
        ("user:ban", "USER_BAN"),
        ("role:assign", "ROLE_ASSIGN"),
        ("role:revoke", "ROLE_REVOKE"),
        ("list:read:all", "LIST_READ_ALL"),
        ("list:update:all", "LIST_UPDATE_ALL"),
        ("list:delete:all", "LIST_DELETE_ALL"),
        ("item:read:all", "ITEM_READ_ALL"),
        ("item:update:all", "ITEM_UPDATE_ALL"),
        ("item:delete:all", "ITEM_DELETE_ALL"),
        ("data:restore", "DATA_RESTORE"),
        ("data:purge", "DATA_PURGE"),
        ("config:read", "CONFIG_READ"),
        ("config:update", "CONFIG_UPDATE"),
        ("audit:read", "AUDIT_READ"),
        ("audit:export", "AUDIT_EXPORT"),
    ]
    
    for perm_value, perm_name in expected_permissions:
        assert hasattr(Permission, perm_name), f"Permission {perm_name} should exist"
    print(f"   ✅ All {len(expected_permissions)} permissions defined")

def test_role_permissions():
    """Verify role-permission mappings"""
    print("\n6. Testing role permissions...")
    
    # User has no special permissions
    user_perms = get_role_permissions(Role.USER)
    assert len(user_perms) == 0, "User should have no special permissions"
    print(f"   ✅ User role: {len(user_perms)} permissions")
    
    # Moderator has read-only permissions
    mod_perms = get_role_permissions(Role.MODERATOR)
    print(f"   DEBUG: Moderator permissions: {mod_perms}")
    assert len(mod_perms) > 0, f"Moderator should have permissions, got {len(mod_perms)}"
    assert Permission.LIST_READ_ALL in mod_perms
    assert Permission.USER_DELETE not in mod_perms
    print(f"   ✅ Moderator role: {len(mod_perms)} permissions")
    
    # Admin has management permissions
    admin_perms = get_role_permissions(Role.ADMIN)
    print(f"   DEBUG: Admin permissions count: {len(admin_perms)}")
    assert len(admin_perms) > len(mod_perms), "Admin should have more permissions than moderator"
    assert Permission.USER_BAN in admin_perms
    assert Permission.DATA_RESTORE in admin_perms
    print(f"   ✅ Admin role: {len(admin_perms)} permissions")
    
    # Super admin has all permissions
    super_perms = get_role_permissions(Role.SUPER_ADMIN)
    print(f"   DEBUG: Super admin permissions count: {len(super_perms)}")
    assert len(super_perms) > len(admin_perms), "Super admin should have more permissions than admin"
    print(f"   ✅ Super Admin role: {len(super_perms)} permissions")

def test_permission_check():
    """Verify permission checking logic"""
    print("\n7. Testing permission checking...")
    
    # User with no permissions
    assert not has_permission(Role.USER, Permission.USER_READ)
    print("   ✅ User denied admin permissions")
    
    # Admin with role permissions
    assert has_permission(Role.ADMIN, Permission.USER_READ)
    assert has_permission(Role.ADMIN, Permission.USER_BAN)
    print("   ✅ Admin granted correct permissions")
    
    # Super admin has all permissions
    assert has_permission(Role.SUPER_ADMIN, Permission.USER_READ)
    assert has_permission(Role.SUPER_ADMIN, Permission.DATA_PURGE)
    assert has_permission(Role.SUPER_ADMIN, Permission.CONFIG_UPDATE)
    print("   ✅ Super admin has all permissions")

if __name__ == "__main__":
    try:
        test_database_schema()
        test_role_enum()
        test_permission_enum()
        test_role_permissions()
        test_permission_check()
        
        print("\n" + "=" * 60)
        print("✅ All RBAC migration tests passed!")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
