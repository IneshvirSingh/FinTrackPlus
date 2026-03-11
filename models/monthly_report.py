from sqlalchemy import Column, Float, Integer, String, DateTime
from datetime import datetime
from .base_model import BaseModel

class MonthlyReport(BaseModel):
    __tablename__ = 'monthly_reports'
    
    user_id = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)  
    year = Column(Integer, nullable=False)
    total_income = Column(Float, default=0.0, nullable=False)
    total_expenses = Column(Float, default=0.0, nullable=False)
    net_savings = Column(Float, default=0.0, nullable=False)
    budget = Column(Float, default=0.0, nullable=True)
    report_data = Column(String, nullable=True)  
    generated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __init__(self, user_id: int, month: int, year: int, 
                 total_income: float = 0.0, total_expenses: float = 0.0,
                 report_data: str = None):
        """Initialize monthly report"""
        self.user_id = user_id
        self.month = month
        self.year = year
        self.total_income = total_income
        self.total_expenses = total_expenses
        self.net_savings = total_income - total_expenses
        self.report_data = report_data
        self.generated_at = datetime.utcnow()
    
    def describe(self) -> str:
        
        return f"Monthly Report: {self.month}/{self.year} - Savings: ₹{self.net_savings:.2f}"
    
    def to_dict(self) -> dict:
        base_dict = super().to_dict()
        base_dict.update({
            'user_id': self.user_id,
            'month': self.month,
            'year': self.year,
            'total_income': self.total_income,
            'total_expenses': self.total_expenses,
            'net_savings': self.net_savings,
            'report_data': self.report_data,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None
        })
        return base_dict

