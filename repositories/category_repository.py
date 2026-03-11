from typing import Optional, List
from sqlalchemy.orm import Session
from models.category import Category
from .base_repository import BaseRepository

class CategoryRepository(BaseRepository[Category]):
    """Repository for Category model operations"""
    
    def __init__(self, db_session: Session):
        """Initialize category repository"""
        super().__init__(db_session, Category)
    
    def create(self, entity: Category) -> Category:
        """Create new category"""
        self._db_session.add(entity)
        self._db_session.commit()
        self._db_session.refresh(entity)
        return entity
    
    def find_by_name(self, name: str) -> Optional[Category]:
        """Find category by name"""
        return self._db_session.query(Category).filter_by(name=name).first()
    
    def find_or_create(self, name: str, description: str = None, color: str = '#007bff') -> Category:
        """Find category by name or create if not exists"""
        category = self.find_by_name(name)
        if not category:
            category = Category(name=name, description=description, color=color)
            return self.create(category)
        return category

