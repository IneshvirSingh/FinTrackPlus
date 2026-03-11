from typing import Optional, List
from sqlalchemy.orm import Session
from models.user import User, Admin
from .base_repository import BaseRepository

class UserRepository(BaseRepository[User]):
    """Repository for User model operations"""
    
    def __init__(self, db_session: Session):
        """Initialize user repository"""
        super().__init__(db_session, User)
    
    def create(self, entity: User) -> User:
        """Create new user"""
        self._db_session.add(entity)
        self._db_session.commit()
        self._db_session.refresh(entity)
        return entity
    
    def find_by_username(self, username: str) -> Optional[User]:
        """Find user by username"""
        return self._db_session.query(User).filter_by(username=username).first()
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        return self._db_session.query(User).filter_by(email=email).first()
    
    def find_all_admins(self) -> List[User]:
        """Find all admin users"""
        return self._db_session.query(User).filter_by(is_admin=True).all()
    
    def find_all_regular_users(self) -> List[User]:
        """Find all regular (non-admin) users"""
        return self._db_session.query(User).filter_by(is_admin=False).all()

