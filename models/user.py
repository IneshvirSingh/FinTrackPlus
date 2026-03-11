from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Column, String, Boolean, DateTime
from datetime import datetime
from .base_model import BaseModel

class User(BaseModel):
    """User model with encapsulation for password handling"""
    __tablename__ = 'users'
    
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    _password_hash = Column('password_hash', String(255), nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    
    def __init__(self, username: str, email: str, password: str, 
                 first_name: str = None, last_name: str = None, is_admin: bool = False):
        """Initialize user with password hashing"""
        self.username = username
        self.email = email
        self.set_password(password)
        self.first_name = first_name
        self.last_name = last_name
        self.is_admin = is_admin
    
    def set_password(self, password: str) -> None:
        """Encapsulated method to set password hash"""
        self._password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Encapsulated method to verify password"""
        return check_password_hash(self._password_hash, password)
    
    @property
    def password_hash(self) -> str:
        """Getter for password hash (read-only)"""
        return self._password_hash
    
    @property
    def full_name(self) -> str:
        """Computed property for full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def describe(self) -> str:
        """Describe the user instance"""
        return f"User: {self.username} ({self.email})"
    
    def to_dict(self) -> dict:
        """Convert user to dictionary (excluding password)"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "is_admin": bool(self.is_admin) if self.is_admin is not None else False,
            "full_name": self.full_name,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

class Admin(User):
    """Admin class inheriting from User with additional admin capabilities"""
    
    def __init__(self, username: str, email: str, password: str, 
                 first_name: str = None, last_name: str = None):
        """Initialize admin user"""
        super().__init__(username, email, password, first_name, last_name, is_admin=True)
    
    def describe(self) -> str:
        """Override describe method for admin"""
        return f"Admin: {self.username} ({self.email})"
    
    def can_manage_users(self) -> bool:
        """Admin-specific method"""
        return True
    
    def can_view_system_stats(self) -> bool:
        """Admin-specific method"""
        return True

