from typing import Dict, List, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, and_
from repositories.transaction_repository import TransactionRepository
from repositories.user_repository import UserRepository
from models.transaction import Expense, Income
from models.category import Category

class AnalyticsService:
    """Service for analytics and data analysis"""
    
    def __init__(self, db_session: Session):
        """Initialize analytics service"""
        self._transaction_repository = TransactionRepository(db_session)
        self._user_repository = UserRepository(db_session)
        self._db_session = db_session
    
    def get_spending_by_category(self, user_id: int, month: int = None, year: int = None) -> Dict[str, float]:
        """Get spending breakdown by category"""
        # Query expenses with category join to avoid lazy loading issues
        query = self._db_session.query(
            Expense.amount,
            Category.name.label('category_name')
        ).outerjoin(Category, Expense.category_id == Category.id).filter(Expense.user_id == user_id)
        
        if month and year:
            query = query.filter(
                and_(
                    extract('month', Expense.transaction_date) == month,
                    extract('year', Expense.transaction_date) == year
                )
            )
        
        results = query.all()
        
        category_spending = {}
        for amount, category_name in results:
            category_name = category_name if category_name else "Uncategorized"
            category_spending[category_name] = category_spending.get(category_name, 0) + float(amount)
        
        return category_spending
    
    def get_highest_spending_category(self, user_id: int, month: int = None, year: int = None) -> Dict[str, Any]:
        """Get category with highest spending"""
        spending = self.get_spending_by_category(user_id, month, year)
        if not spending:
            return {'category': None, 'amount': 0.0}
        
        max_category = max(spending.items(), key=lambda x: x[1])
        return {'category': max_category[0], 'amount': max_category[1]}
    
    def get_month_over_month_comparison(self, user_id: int, current_month: int, 
                                        current_year: int) -> Dict[str, Any]:
        """Compare current month with previous month"""
        current_income = float(self._transaction_repository.get_total_income_by_user(
            user_id, current_month, current_year
        ))
        current_expenses = float(self._transaction_repository.get_total_expenses_by_user(
            user_id, current_month, current_year
        ))
        
        # Calculate previous month
        if current_month == 1:
            prev_month = 12
            prev_year = current_year - 1
        else:
            prev_month = current_month - 1
            prev_year = current_year
        
        prev_income = float(self._transaction_repository.get_total_income_by_user(
            user_id, prev_month, prev_year
        ))
        prev_expenses = float(self._transaction_repository.get_total_expenses_by_user(
            user_id, prev_month, prev_year
        ))
        
        income_change = ((current_income - prev_income) / prev_income * 100) if prev_income > 0 else 0.0
        expense_change = ((current_expenses - prev_expenses) / prev_expenses * 100) if prev_expenses > 0 else 0.0
        
        current_savings = current_income - current_expenses
        prev_savings = prev_income - prev_expenses
        savings_change = ((current_savings - prev_savings) / prev_savings * 100) if prev_savings > 0 else 0.0
        
        return {
            'current_month': {
                'income': current_income,
                'expenses': current_expenses,
                'savings': current_savings
            },
            'previous_month': {
                'income': prev_income,
                'expenses': prev_expenses,
                'savings': prev_savings
            },
            'income_change_percent': income_change,
            'expense_change_percent': expense_change,
            'savings_change_percent': savings_change
        }
    
    def get_average_savings(self, user_id: int, months: int = 3) -> float:
        """Calculate average savings over last N months"""
        now = datetime.utcnow()
        total_savings = 0.0
        count = 0
        
        for i in range(months):
            month = now.month - i
            year = now.year
            while month <= 0:
                month += 12
                year -= 1
            
            income = float(self._transaction_repository.get_total_income_by_user(user_id, month, year))
            expenses = float(self._transaction_repository.get_total_expenses_by_user(user_id, month, year))
            savings = income - expenses
            total_savings += savings
            count += 1
        
        return float(total_savings / count if count > 0 else 0.0)
    
    def get_burn_rate(self, user_id: int, month: int = None, year: int = None) -> float:
        """Calculate daily average spending (burn rate)"""
        if not month or not year:
            now = datetime.utcnow()
            month = now.month
            year = now.year
        
        total_expenses = float(self._transaction_repository.get_total_expenses_by_user(user_id, month, year))
        
        # Calculate days in month
        if month == 12:
            next_month = 1
            next_year = year + 1
        else:
            next_month = month + 1
            next_year = year
        
        first_day = datetime(year, month, 1)
        last_day = datetime(next_year, next_month, 1) - timedelta(days=1)
        days_in_month = last_day.day
        
        return float(total_expenses / days_in_month if days_in_month > 0 else 0.0)
    
    def get_spending_vs_income_ratio(self, user_id: int, month: int = None, year: int = None) -> float:
        """Calculate spending to income ratio"""
        income = float(self._transaction_repository.get_total_income_by_user(user_id, month, year))
        expenses = float(self._transaction_repository.get_total_expenses_by_user(user_id, month, year))
        
        if income == 0:
            return 0.0
        
        return float((expenses / income) * 100)
    
    def get_system_statistics(self) -> Dict[str, Any]:
        """Get system-wide statistics (for admin)"""
        total_users = self._user_repository.count()
        total_transactions = self._transaction_repository.count()
        
        all_expenses = self._db_session.query(func.sum(Expense.amount)).scalar() or 0.0
        all_incomes = self._db_session.query(func.sum(Income.amount)).scalar() or 0.0
        
        avg_expense_per_user = all_expenses / total_users if total_users > 0 else 0.0
        
        # Get top categories overall
        category_totals = self._db_session.query(
            Expense.category_id,
            func.sum(Expense.amount).label('total')
        ).group_by(Expense.category_id).order_by(func.sum(Expense.amount).desc()).limit(5).all()
        
        return {
            'total_users': total_users,
            'total_transactions': total_transactions,
            'total_expenses': all_expenses,
            'total_income': all_incomes,
            'average_expense_per_user': avg_expense_per_user,
            'top_categories': category_totals
        }

