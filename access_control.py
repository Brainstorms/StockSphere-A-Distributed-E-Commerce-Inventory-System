"""
Security and Access Control Module for StockSphere ADBMS.

This module implements comprehensive security features:
1. Authentication - User identity verification
2. Authorization - Access control and permissions
3. Data Encryption - Sensitive data protection
4. Audit Logging - Track all database operations
5. Role-Based Access Control (RBAC)
6. Semantic Integrity Control
"""

import sqlite3
import hashlib
import secrets
from typing import List, Dict, Any, Optional, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path


class Role(Enum):
    """User roles in the system"""
    ADMIN = "Administrator"
    WAREHOUSE_MANAGER = "Warehouse Manager"
    INVENTORY_STAFF = "Inventory Staff"
    LOGISTICS_CLERK = "Logistics Clerk"
    AUDITOR = "Auditor"
    READONLY = "Read-Only User"


class Permission(Enum):
    """Permissions for database operations"""
    SELECT = "SELECT"
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    GRANT = "GRANT"


@dataclass
class User:
    """User account"""
    username: str
    password_hash: str
    role: Role
    warehouse_id: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_login: Optional[str] = None
    is_active: bool = True


@dataclass
class AuditLog:
    """Audit log entry"""
    timestamp: str
    username: str
    operation: str
    table_name: str
    record_id: Optional[str]
    status: str
    ip_address: str = "localhost"


class SecurityManager:
    """
    Manages security and access control for the distributed database.
    """
    
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.audit_logs: List[AuditLog] = []
        self.role_permissions: Dict[Role, Set[Permission]] = {}
        self._initialize_roles()
        self._create_default_users()
    
    def _initialize_roles(self) -> None:
        """Define permissions for each role."""
        
        self.role_permissions = {
            Role.ADMIN: {
                Permission.SELECT, Permission.INSERT, Permission.UPDATE,
                Permission.DELETE, Permission.GRANT
            },
            Role.WAREHOUSE_MANAGER: {
                Permission.SELECT, Permission.INSERT, Permission.UPDATE
            },
            Role.INVENTORY_STAFF: {
                Permission.SELECT, Permission.INSERT, Permission.UPDATE
            },
            Role.LOGISTICS_CLERK: {
                Permission.SELECT, Permission.INSERT
            },
            Role.AUDITOR: {
                Permission.SELECT
            },
            Role.READONLY: {
                Permission.SELECT
            }
        }
    
    def _create_default_users(self) -> None:
        """Create default system users."""
        self.create_user("admin", "admin123", Role.ADMIN)
        self.create_user("manager_east", "manager123", Role.WAREHOUSE_MANAGER, "EAST")
        self.create_user("auditor", "audit123", Role.AUDITOR)
    
    def hash_password(self, password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """Hash a password using SHA-256 with salt."""
        if salt is None:
            salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return password_hash, salt
    
    def create_user(
        self,
        username: str,
        password: str,
        role: Role,
        warehouse_id: Optional[str] = None
    ) -> User:
        """Create a new user account."""
        if username in self.users:
            # Don't raise error, just print for demo
            print(f"[WARN] User '{username}' already exists. Skipping creation.")
            return self.users[username]
        
        password_hash, salt = self.hash_password(password)
        password_hash = f"{password_hash}:{salt}"
        
        user = User(
            username=username,
            password_hash=password_hash,
            role=role,
            warehouse_id=warehouse_id
        )
        self.users[username] = user
        
        self.log_operation(
            username="SYSTEM",
            operation="CREATE_USER",
            table_name="users",
            record_id=username,
            status="SUCCESS"
        )
        print(f"[OK] User '{username}' created with role: {role.value}")
        return user
    
    def authenticate(self, username: str, password: str) -> bool:
        """Authenticate a user."""
        user = self.users.get(username)
        
        if not user or not user.is_active:
            self.log_operation(username, "LOGIN", "users", username, "FAILED")
            return False
        
        stored_hash, salt = user.password_hash.split(':')
        computed_hash, _ = self.hash_password(password, salt)
        
        if computed_hash == stored_hash:
            user.last_login = datetime.now().isoformat()
            self.log_operation(username, "LOGIN", "users", username, "SUCCESS")
            return True
        else:
            self.log_operation(username, "LOGIN", "users", username, "FAILED")
            return False
    
    def authorize(self, username: str, permission: Permission, table_name: str = "") -> bool:
        """Check if user is authorized for an operation."""
        user = self.users.get(username)
        if not user or not user.is_active:
            return False
        
        if permission in self.role_permissions.get(user.role, set()):
            return True
        
        self.log_operation(
            username=username,
            operation=f"UNAUTHORIZED_{permission.value}",
            table_name=table_name,
            status="FAILED"
        )
        return False
    
    def encrypt_data(self, data: str, key: str = "stocksphere_key") -> str:
        """Simple XOR encryption for sensitive data (demonstration only)."""
        key_bytes = key.encode()
        data_bytes = data.encode()
        encrypted = bytearray()
        for i, byte in enumerate(data_bytes):
            encrypted.append(byte ^ key_bytes[i % len(key_bytes)])
        return encrypted.hex()
    
    def decrypt_data(self, encrypted_hex: str, key: str = "stocksphere_key") -> str:
        """Decrypt data encrypted with encrypt_data."""
        key_bytes = key.encode()
        encrypted = bytes.fromhex(encrypted_hex)
        decrypted = bytearray()
        for i, byte in enumerate(encrypted):
            decrypted.append(byte ^ key_bytes[i % len(key_bytes)])
        return decrypted.decode()
    
    def log_operation(
        self,
        username: str,
        operation: str,
        table_name: str,
        record_id: Optional[str] = None,
        status: str = "SUCCESS"
    ) -> None:
        """Log a database operation for audit trail."""
        log_entry = AuditLog(
            timestamp=datetime.now().isoformat(),
            username=username,
            operation=operation,
            table_name=table_name,
            record_id=record_id,
            status=status
        )
        self.audit_logs.append(log_entry)
    
    def get_audit_logs(
        self,
        username: Optional[str] = None,
        table_name: Optional[str] = None,
        limit: int = 50
    ) -> List[AuditLog]:
        """Retrieve audit logs with optional filters."""
        logs = self.audit_logs
        if username:
            logs = [log for log in logs if log.username == username]
        if table_name:
            logs = [log for log in logs if log.table_name == table_name]
        return sorted(logs, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def print_audit_logs(self, logs: List[AuditLog]) -> None:
        """Print formatted audit logs."""
        print("\n" + "="*70)
        print("AUDIT LOG")
        print("="*70)
        if not logs:
            print("No logs found.")
            return
        
        for log in logs:
            print(f"\n[{log.timestamp}] {log.status}")
            print(f"  User: {log.username}")
            print(f"  Operation: {log.operation}")
            print(f"  Table: {log.table_name}")
            if log.record_id:
                print(f"  Record ID: {log.record_id}")
        print("="*70)
    
    def semantic_integrity_check(
        self,
        table_name: str,
        data: Dict[str, Any]
    ) -> Tuple[bool, List[str]]:
        """Perform semantic integrity checks on data."""
        violations = []
        
        if table_name == "products":
            if 'category' in data and not data['category']:
                violations.append("Category cannot be empty")
            if 'warehouse_id' in data:
                if data['warehouse_id'] not in ['EAST', 'WEST']:
                    violations.append("Invalid warehouse ID (must be EAST or WEST)")
        
        elif table_name == "suppliers_contracts":
            if 'tax_id' in data:
                if not data['tax_id'] or len(data['tax_id']) < 5:
                    violations.append("Tax ID must be at least 5 characters")
        
        return len(violations) == 0, violations
    
    def list_users(self) -> None:
        """List all users in the system."""
        print("\n" + "="*70)
        print("SYSTEM USERS")
        print("="*70)
        for username, user in self.users.items():
            status = "[OK] Active" if user.is_active else "[FAIL] Inactive"
            print(f"\n[USER] {username} ({status})")
            print(f"   Role: {user.role.value}")
            if user.warehouse_id:
                print(f"   Warehouse: {user.warehouse_id}")
            print(f"   Created: {user.created_at}")
        print("="*70)
    
    def print_role_permissions(self) -> None:
        """Print permissions for each role."""
        print("\n" + "="*70)
        print("ROLE-BASED ACCESS CONTROL (RBAC)")
        print("="*70)
        for role, permissions in self.role_permissions.items():
            print(f"\n[ROLE] {role.value}")
            print("   Permissions:")
            for perm in sorted(permissions, key=lambda x: x.value):
                print(f"     - {perm.value}")
        print("="*70)


def demonstrate_access_control() -> None:
    """Demonstrate security features."""
    
    print("\n" + "="*70)
    print("SECURITY AND ACCESS CONTROL DEMONSTRATION")
    print("="*70)
    
    security = SecurityManager()
    security.list_users()
    security.print_role_permissions()
    
    print("\n\n>> Testing Authentication")
    print("Authenticating 'manager_east'...")
    if security.authenticate("manager_east", "manager123"):
        print("[OK] Authentication successful")
    else:
        print("[FAIL] Authentication failed")
    
    print("\n\n>> Testing Authorization")
    print("Can 'manager_east' SELECT from products?")
    if security.authorize("manager_east", Permission.SELECT, "products"):
        print("[OK] Authorized")
    else:
        print("[FAIL] Not authorized")
    
    print("\nCan 'manager_east' GRANT permission?")
    if security.authorize("manager_east", Permission.GRANT, "users"):
        print("[OK] Authorized")
    else:
        print("[FAIL] Not authorized (expected)")
    
    print("\n\n>> Testing Data Encryption")
    sensitive_data = "Supplier Bank Account: 9876-5432-10"
    encrypted = security.encrypt_data(sensitive_data)
    decrypted = security.decrypt_data(encrypted)
    print(f"Original: {sensitive_data}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
    
    print("\n\n>> Testing Semantic Integrity Control")
    invalid_product = {
        'sku': 'SKU_INVALID',
        'product_name': 'Test Item',
        'category': 'Test',
        'warehouse_id': 'NORTH'  # Invalid warehouse!
    }
    is_valid, violations = security.semantic_integrity_check('products', invalid_product)
    print(f"Invalid product data: {'[OK] Pass' if is_valid else '[FAIL] Fail (expected)'}")
    if violations:
        print("Violations detected:")
        for v in violations:
            print(f"  - {v}")
    
    print("\n\n>> Audit Logs")
    logs = security.get_audit_logs(limit=10)
    security.print_audit_logs(logs)
    
    print("\n[OK] Security demonstration complete!")