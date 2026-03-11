from typing import List, Optional
from sqlalchemy.orm import Session
from repositories.category_repository import CategoryRepository
from models.category import Category

class CategoryService:
    """Service for category operations"""
    
    def __init__(self, db_session: Session):
        """Initialize category service"""
        self._category_repository = CategoryRepository(db_session)
        self._db_session = db_session
    
    def create_category(self, name: str, description: str = None, color: str = '#007bff') -> Category:
        """Create a new category"""
        category = Category(name=name, description=description, color=color)
        return self._category_repository.create(category)
    
    def get_all_categories(self) -> List[Category]:
        """Get all categories"""
        return self._category_repository.find_all()
    
    def get_category_by_id(self, category_id: int) -> Optional[Category]:
        """Get category by ID"""
        return self._category_repository.find_by_id(category_id)
    
    def get_category_by_name(self, name: str) -> Optional[Category]:
        """Get category by name"""
        return self._category_repository.find_by_name(name)
    
    def get_or_create_category(self, name: str, description: str = None, 
                              color: str = '#007bff') -> Category:
        """Get existing category or create new one"""
        return self._category_repository.find_or_create(name, description, color)
    
    def initialize_default_categories(self) -> List[Category]:
        """Initialize default categories if they don't exist"""
        default_categories = [
            {'name': 'Food', 'description': 'Food and dining expenses', 'color': '#ff6b6b'},
            {'name': 'Travel', 'description': 'Travel and transportation', 'color': '#4ecdc4'},
            {'name': 'Shopping', 'description': 'Shopping and retail', 'color': '#45b7d1'},
            {'name': 'Rent', 'description': 'Housing and rent', 'color': '#f9ca24'},
            {'name': 'Utilities', 'description': 'Utilities and bills', 'color': '#6c5ce7'},
            {'name': 'Entertainment', 'description': 'Entertainment and leisure', 'color': '#a29bfe'},
            {'name': 'Healthcare', 'description': 'Healthcare and medical', 'color': '#fd79a8'},
            {'name': 'Education', 'description': 'Education and learning', 'color': '#00b894'},
            {'name': 'Other', 'description': 'Other expenses', 'color': '#636e72'}
        ]
        
        created_categories = []
        for cat_data in default_categories:
            category = self.get_or_create_category(
                cat_data['name'],
                cat_data['description'],
                cat_data['color']
            )
            created_categories.append(category)
        
        return created_categories

