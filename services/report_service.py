from typing import Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from repositories.report_repository import ReportRepository
from repositories.transaction_repository import TransactionRepository
from models.monthly_report import MonthlyReport
from services.transaction_service import TransactionService
from services.analytics_service import AnalyticsService

class ReportService:
    """Service for report generation and management"""
    
    def __init__(self, db_session: Session):
        """Initialize report service"""
        self._report_repository = ReportRepository(db_session)
        self._transaction_service = TransactionService(db_session)
        self._analytics_service = AnalyticsService(db_session)
        self._db_session = db_session
    
    def generate_monthly_report(self, user_id: int, month: int, year: int) -> MonthlyReport:
        """Generate or retrieve monthly report for user"""
        # Check if report already exists
        existing_report = self._report_repository.find_by_user_and_month(user_id, month, year)
        if existing_report:
            return existing_report
        
        # Calculate totals
        total_income = self._transaction_service.get_total_income(user_id, month, year)
        total_expenses = self._transaction_service.get_total_expenses(user_id, month, year)
        net_savings = total_income - total_expenses
        
        # Get additional analytics data
        category_spending = self._analytics_service.get_spending_by_category(user_id, month, year)
        spending_ratio = self._analytics_service.get_spending_vs_income_ratio(user_id, month, year)
        burn_rate = self._analytics_service.get_burn_rate(user_id, month, year)
        
        # Create report data JSON string (simplified)
        import json
        report_data = json.dumps({
            'category_spending': category_spending,
            'spending_ratio': spending_ratio,
            'burn_rate': burn_rate
        })
        
        # Create report
        report = MonthlyReport(
            user_id=user_id,
            month=month,
            year=year,
            total_income=total_income,
            total_expenses=total_expenses,
            report_data=report_data
        )
        
        return self._report_repository.create(report)
    
    def get_user_reports(self, user_id: int) -> list:
        """Get all reports for a user"""
        return self._report_repository.find_all_by_user(user_id)
    
    def get_report(self, user_id: int, month: int, year: int) -> Optional[MonthlyReport]:
        """Get specific monthly report"""
        return self._report_repository.find_by_user_and_month(user_id, month, year)
    
    def get_report_data(self, user_id: int, month: int, year: int) -> Dict[str, Any]:
        """Get comprehensive report data for export"""
        report = self.generate_monthly_report(user_id, month, year)
        
        transactions = self._transaction_service.get_monthly_transactions(user_id, month, year)
        category_spending = self._analytics_service.get_spending_by_category(user_id, month, year)
        highest_category = self._analytics_service.get_highest_spending_category(user_id, month, year)
        
        return {
            'report': report.to_dict(),
            'transactions': [t.to_dict() for t in transactions],
            'category_spending': category_spending,
            'highest_category': highest_category,
            'spending_ratio': self._analytics_service.get_spending_vs_income_ratio(user_id, month, year),
            'burn_rate': self._analytics_service.get_burn_rate(user_id, month, year)
        }
    
    def _get_or_create_report(self, user_id: int, month: int, year: int) -> MonthlyReport:
        """Get or create monthly report"""
        report = self._report_repository.find_by_user_and_month(user_id, month, year)
        if not report:
            report = self.generate_monthly_report(user_id, month, year)
        return report
    
    def set_monthly_budget(self, user_id: int, month: int, year: int, amount: float) -> MonthlyReport:
        """Set monthly budget for user"""
        report = self._get_or_create_report(user_id, month, year)
        report.budget = amount
        self._db_session.commit()
        return report
    
    def get_budget_usage(self, user_id: int, month: int, year: int) -> Dict[str, Any]:
        """Get budget usage information"""
        report = self._get_or_create_report(user_id, month, year)
        expenses = float(report.total_expenses or 0)
        budget = float(report.budget or 0)
        
        return {
            "budget": budget,
            "expenses": expenses,
            "remaining": max(budget - expenses, 0),
            "percent": (expenses / budget * 100) if budget > 0 else 0
        }

