from sqlalchemy import Column, String, Text
from .base_model import BaseModel

class Category(BaseModel):
    __tablename__ = 'categories'
    
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    color = Column(String(7), nullable=True, default='#007bff')  
    
    def __init__(self, name: str, description: str = None, color: str = '#007bff'):
        self.name = name
        self.description = description
        self.color = color
    
    def describe(self) -> str:
        return f"Category: {self.name}"
    
    def to_dict(self) -> dict:
        base_dict = super().to_dict()
        base_dict.update({
            'name': self.name,
            'description': self.description,
            'color': self.color
        })
        return base_dict

