from typing import Optional
from sqlalchemy.orm import Session
from repositories.user_repository import UserRepository
from models.user import User

class AuthService:
    """Service for authentication operations"""
    
    def __init__(self, db_session: Session):
        """Initialize auth service"""
        self._user_repository = UserRepository(db_session)
        self._db_session = db_session
    
    def register_user(self, username: str, email: str, password: str, 
                     first_name: str = None, last_name: str = None) -> Optional[User]:
        """Register a new user"""
        # Check if username or email already exists
        if self._user_repository.find_by_username(username):
            return None
        if self._user_repository.find_by_email(email):
            return None
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        return self._user_repository.create(user)
    
    def login(self, username: str, password: str) -> Optional[User]:
        """Authenticate user"""
        user = self._user_repository.find_by_username(username)
        if user and user.check_password(password):
            return user
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self._user_repository.find_by_id(user_id)
    
    def is_admin(self, user: User) -> bool:
        """Check if user is admin"""
        return user.is_admin if user else False

