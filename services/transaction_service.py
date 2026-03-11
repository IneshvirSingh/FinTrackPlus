from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from repositories.transaction_repository import TransactionRepository
from repositories.category_repository import CategoryRepository
from models.transaction import Income, Expense
from models.category import Category

class TransactionService:
    """Service for transaction operations"""
    
    def __init__(self, db_session: Session):
        """Initialize transaction service"""
        self._transaction_repository = TransactionRepository(db_session)
        self._category_repository = CategoryRepository(db_session)
        self._db_session = db_session
    
    def add_income(self, user_id: int, amount: float, description: str = None, 
                   source: str = None, transaction_date: datetime = None) -> Income:
        """Add income transaction"""
        income = Income(
            amount=amount,
            user_id=user_id,
            description=description,
            source=source,
            transaction_date=transaction_date or datetime.utcnow()
        )
        return self._transaction_repository.create(income)
    
    def add_expense(self, user_id: int, amount: float, category_id: int, 
                   description: str = None, transaction_date: datetime = None) -> Expense:
        """Add expense transaction"""
        expense = Expense(
            amount=amount,
            user_id=user_id,
            category_id=category_id,
            description=description,
            transaction_date=transaction_date or datetime.utcnow()
        )
        return self._transaction_repository.create(expense)
    
    def get_user_transactions(self, user_id: int) -> List:
        """Get all transactions for a user"""
        return self._transaction_repository.find_by_user_id(user_id)
    
    def get_user_incomes(self, user_id: int) -> List[Income]:
        """Get all income transactions for a user"""
        return self._transaction_repository.find_incomes_by_user(user_id)
    
    def get_user_expenses(self, user_id: int) -> List[Expense]:
        """Get all expense transactions for a user"""
        return self._transaction_repository.find_expenses_by_user(user_id)
    
    def get_monthly_transactions(self, user_id: int, month: int, year: int) -> List:
        """Get transactions for a specific month/year"""
        return self._transaction_repository.find_by_user_and_month(user_id, month, year)
    
    def get_total_income(self, user_id: int, month: int = None, year: int = None) -> float:
        """Get total income for user"""
        return self._transaction_repository.get_total_income_by_user(user_id, month, year)
    
    def get_total_expenses(self, user_id: int, month: int = None, year: int = None) -> float:
        """Get total expenses for user"""
        return self._transaction_repository.get_total_expenses_by_user(user_id, month, year)
    
    def delete_transaction(self, transaction_id: int) -> bool:
        """Delete a transaction"""
        return self._transaction_repository.delete(transaction_id)
    
    def get_transaction(self, transaction_id: int, user_id: int = None):
        """Get transaction by ID, optionally validate user ownership"""
        transaction = self._transaction_repository.find_by_id(transaction_id)
        if not transaction:
            return None
        if user_id and transaction.user_id != user_id:
            return None
        return transaction
    
    def update_income(self, transaction_id: int, user_id: int, amount: float, 
                     description: str = None, source: str = None) -> Income:
        """Update income transaction"""
        transaction = self.get_transaction(transaction_id, user_id)
        if not transaction or not isinstance(transaction, Income):
            raise ValueError("Transaction not found or is not an Income")
        
        transaction.amount = abs(amount)
        transaction.description = description
        transaction.source = source
        
        return self._transaction_repository.update(transaction)
    
    def update_expense(self, transaction_id: int, user_id: int, amount: float, 
                      category_id: int, description: str = None) -> Expense:
        """Update expense transaction"""
        transaction = self.get_transaction(transaction_id, user_id)
        if not transaction or not isinstance(transaction, Expense):
            raise ValueError("Transaction not found or is not an Expense")
        
        transaction.amount = abs(amount)
        transaction.category_id = category_id
        transaction.description = description
        
        return self._transaction_repository.update(transaction)
    
    def filter_transactions(self, user_id: int, category_id: int = None, 
                           sort_by: str = None, search: str = None) -> List:
        """Filter, sort, and search transactions"""
        transactions = self._transaction_repository.find_by_user_id(user_id)
        
        # Filter by category
        if category_id:
            transactions = [t for t in transactions if t.category_id == category_id]
        
        # Search in description
        if search:
            search_lower = search.lower()
            transactions = [t for t in transactions 
                          if t.description and search_lower in t.description.lower()]
        
        # Sort
        if sort_by == "date_asc":
            transactions.sort(key=lambda x: x.transaction_date or datetime.min)
        elif sort_by == "date_desc":
            transactions.sort(key=lambda x: x.transaction_date or datetime.min, reverse=True)
        elif sort_by == "amount_asc":
            transactions.sort(key=lambda x: x.amount)
        elif sort_by == "amount_desc":
            transactions.sort(key=lambda x: x.amount, reverse=True)
        
        return transactions

