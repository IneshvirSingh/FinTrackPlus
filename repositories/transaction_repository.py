from typing import List
from sqlalchemy.orm import Session, with_polymorphic
from sqlalchemy import and_, func, extract
from models.transaction import Income, Expense, Transaction
from .base_repository import BaseRepository


class TransactionRepository(BaseRepository[Transaction]):
    """Repository for Transaction model operations."""

    def __init__(self, db_session: Session):
        """Initialize repository with Transaction base."""
        super().__init__(db_session, Transaction)

        self.txn_entity = with_polymorphic(Transaction, "*")

    def create(self, entity: Transaction) -> Transaction:
        """Create a new transaction."""
        self._db_session.add(entity)
        self._db_session.commit()
        self._db_session.refresh(entity)
        return entity

    def find_by_user_id(self, user_id: int) -> List[Transaction]:
        """Return all transactions (Income + Expense) for user."""
        return (
            self._db_session.query(self.txn_entity)
            .filter(self.txn_entity.user_id == user_id)
            .order_by(self.txn_entity.transaction_date.desc())
            .all()
        )

    def find_incomes_by_user(self, user_id: int) -> List[Income]:
        """Return all income records for a user."""
        return (
            self._db_session.query(Income)
            .filter(Income.user_id == user_id)
            .order_by(Income.transaction_date.desc())
            .all()
        )

    def find_expenses_by_user(self, user_id: int) -> List[Expense]:
        """Return all expense records for a user."""
        return (
            self._db_session.query(Expense)
            .filter(Expense.user_id == user_id)
            .order_by(Expense.transaction_date.desc())
            .all()
        )

    def find_by_user_and_month(self, user_id: int, month: int, year: int):
        """Return all transactions for user in specific month/year."""
        return (
            self._db_session.query(self.txn_entity)
            .filter(
                and_(
                    self.txn_entity.user_id == user_id,
                    extract("month", self.txn_entity.transaction_date) == month,
                    extract("year", self.txn_entity.transaction_date) == year,
                )
            )
            .order_by(self.txn_entity.transaction_date.desc())
            .all()
        )

    def find_by_category(self, category_id: int):
        """Return all transactions belonging to a category."""
        return (
            self._db_session.query(self.txn_entity)
            .filter(self.txn_entity.category_id == category_id)
            .all()
        )

    def get_total_income_by_user(self, user_id: int, month: int = None, year: int = None) -> float:
        """Return total income for a user, optionally filtered by month/year."""
        query = self._db_session.query(func.sum(Income.amount)).filter(Income.user_id == user_id)

        if month and year:
            query = query.filter(
                and_(
                    extract("month", Income.transaction_date) == month,
                    extract("year", Income.transaction_date) == year,
                )
            )

        result = query.scalar()
        return float(result or 0.0)

    def get_total_expenses_by_user(self, user_id: int, month: int = None, year: int = None) -> float:
        """Return total expenses for a user, optionally filtered by month/year."""
        query = self._db_session.query(func.sum(Expense.amount)).filter(Expense.user_id == user_id)

        if month and year:
            query = query.filter(
                and_(
                    extract("month", Expense.transaction_date) == month,
                    extract("year", Expense.transaction_date) == year,
                )
            )

        result = query.scalar()
        return float(result or 0.0)

    def get_all_transactions(self):
        """Return all transactions for admin."""
        return (
            self._db_session.query(self.txn_entity)
            .order_by(self.txn_entity.transaction_date.desc())
            .all()
        )
    
    def find_by_id(self, transaction_id: int):
        """Find transaction by ID, returning correct polymorphic class (Income/Expense)"""
        income = self._db_session.query(Income).filter(Income.id == transaction_id).first()
        if income:
            return income
        expense = self._db_session.query(Expense).filter(Expense.id == transaction_id).first()
        if expense:
            return expense
        return None
    
    def update(self, entity: Transaction) -> Transaction:
        """Update transaction entity"""
        self._db_session.merge(entity)
        self._db_session.commit()
        self._db_session.refresh(entity)
        return entity
    
    def delete(self, transaction_id: int) -> bool:
        """Delete transaction by ID"""
        transaction = self.find_by_id(transaction_id)
        if transaction:
            self._db_session.delete(transaction)
            self._db_session.commit()
            return True
        return False
