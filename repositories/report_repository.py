from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
from models.monthly_report import MonthlyReport
from .base_repository import BaseRepository

class ReportRepository(BaseRepository[MonthlyReport]):
    """Repository for MonthlyReport model operations"""
    
    def __init__(self, db_session: Session):
        """Initialize report repository"""
        super().__init__(db_session, MonthlyReport)
    
    def create(self, entity: MonthlyReport) -> MonthlyReport:
        """Create new monthly report"""
        self._db_session.add(entity)
        self._db_session.commit()
        self._db_session.refresh(entity)
        return entity
    
    def find_by_user_and_month(self, user_id: int, month: int, year: int) -> Optional[MonthlyReport]:
        """Find report for user in specific month/year"""
        return self._db_session.query(MonthlyReport).filter(
            and_(
                MonthlyReport.user_id == user_id,
                MonthlyReport.month == month,
                MonthlyReport.year == year
            )
        ).first()
    
    def find_all_by_user(self, user_id: int) -> List[MonthlyReport]:
        """Find all reports for a user"""
        return self._db_session.query(MonthlyReport).filter_by(
            user_id=user_id
        ).order_by(MonthlyReport.year.desc(), MonthlyReport.month.desc()).all()
    
    def find_all_reports(self) -> List[MonthlyReport]:
        """Find all reports (for admin)"""
        return self._db_session.query(MonthlyReport).order_by(
            MonthlyReport.year.desc(), MonthlyReport.month.desc()
        ).all()

