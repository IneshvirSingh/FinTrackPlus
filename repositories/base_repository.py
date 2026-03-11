from abc import ABC, abstractmethod
from typing import List, Optional, TypeVar, Generic
from sqlalchemy.orm import Session
from models.base_model import BaseModel

T = TypeVar('T', bound=BaseModel)

class BaseRepository(ABC, Generic[T]):
    """Abstract base repository with common CRUD operations"""
    
    def __init__(self, db_session: Session, model_class: type):
        """Initialize repository with database session and model class"""
        self._db_session = db_session
        self._model_class = model_class
    
    @abstractmethod
    def create(self, entity: T) -> T:
        """Abstract method to create entity"""
        pass
    
    def find_by_id(self, entity_id: int) -> Optional[T]:
        """Find entity by ID"""
        return self._db_session.query(self._model_class).filter_by(id=entity_id).first()
    
    def find_all(self) -> List[T]:
        """Find all entities"""
        return self._db_session.query(self._model_class).all()
    
    def update(self, entity: T) -> T:
        """Update entity"""
        self._db_session.merge(entity)
        self._db_session.commit()
        return entity
    
    def delete(self, entity_id: int) -> bool:
        """Delete entity by ID"""
        entity = self.find_by_id(entity_id)
        if entity:
            self._db_session.delete(entity)
            self._db_session.commit()
            return True
        return False
    
    def count(self) -> int:
        """Count total entities"""
        return self._db_session.query(self._model_class).count()

