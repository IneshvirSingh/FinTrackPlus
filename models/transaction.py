from sqlalchemy import Column, Float, String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .base_model import BaseModel

class Transaction(BaseModel):
    __tablename__ = 'transactions'
    type = Column(String(50))

    amount = Column(Float, nullable=False)
    description = Column(String(255), nullable=True)
    transaction_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=True)

    user = relationship("User", backref="transactions")
    category = relationship("Category", backref="transactions")

    __mapper_args__ = {
        'polymorphic_identity': 'transaction',
        'polymorphic_on': type
    }

    def __init__(self, amount, user_id, description=None, category_id=None, transaction_date=None):
        self.amount = abs(amount)
        self.user_id = user_id
        self.description = description
        self.category_id = category_id
        self.transaction_date = transaction_date or datetime.utcnow()

    def compute_amount(self):
        raise NotImplementedError("Must be overridden in subclasses")

    def get_transaction_type(self):
        raise NotImplementedError("Must be overridden in subclasses")
    
    @property
    def transaction_type(self):
        """Property for template access"""
        return self.get_transaction_type()

    def describe(self):
        return f"{self.get_transaction_type()}: ₹{self.amount:.2f} - {self.description or 'No description'}"
    
    def to_dict(self) -> dict:
        base_dict = super().to_dict()
        category = getattr(self, "category", None)
        category_name = category.name if category and hasattr(category, 'name') else "N/A"
        
        base_dict.update({
            "amount": float(self.amount) if self.amount else 0.0,
            "description": self.description,
            "transaction_date": self.transaction_date.isoformat() if self.transaction_date else None,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "category_name": category_name,
            "transaction_type": self.get_transaction_type()
        })
        return base_dict

class Income(Transaction):
    __tablename__ = 'incomes'

    id = Column(Integer, ForeignKey('transactions.id'), primary_key=True)
    source = Column(String(100), nullable=True)

    __mapper_args__ = {
        'polymorphic_identity': 'income'
    }

    def __init__(self, amount, user_id, description=None, source=None, transaction_date=None):
        super().__init__(amount, user_id, description, None, transaction_date)
        self.source = source

    def compute_amount(self):
        return self.amount

    def get_transaction_type(self):
        return "income"

class Expense(Transaction):
    __tablename__ = 'expenses'

    id = Column(Integer, ForeignKey('transactions.id'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': 'expense'
    }

    def __init__(self, amount, user_id, category_id, description=None, transaction_date=None):
        super().__init__(amount, user_id, description, category_id, transaction_date)

    def compute_amount(self):
        return -abs(self.amount)

    def get_transaction_type(self):
        return "expense"
