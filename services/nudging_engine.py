from typing import List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from services.analytics_service import AnalyticsService
from services.transaction_service import TransactionService

class NudgingEngine:
    """Engine for generating behavioral spending insights and nudges"""
    
    def __init__(self, db_session: Session):
        """Initialize nudging engine"""
        self._analytics_service = AnalyticsService(db_session)
        self._transaction_service = TransactionService(db_session)
        self._db_session = db_session
    
    def generate_nudges(self, user_id: int) -> List[Dict[str, Any]]:
        """Generate behavioral nudges for user"""
        nudges = []
        now = datetime.utcnow()
        current_month = now.month
        current_year = now.year
        
        # Get current month data
        current_income = self._transaction_service.get_total_income(user_id, current_month, current_year)
        current_expenses = self._transaction_service.get_total_expenses(user_id, current_month, current_year)
        current_savings = current_income - current_expenses
        
        # Get month-over-month comparison
        mom_comparison = self._analytics_service.get_month_over_month_comparison(
            user_id, current_month, current_year
        )
        
        # Get spending by category
        category_spending = self._analytics_service.get_spending_by_category(
            user_id, current_month, current_year
        )
        
        # Get previous month category spending for comparison
        if current_month == 1:
            prev_month = 12
            prev_year = current_year - 1
        else:
            prev_month = current_month - 1
            prev_year = current_year
        
        prev_category_spending = self._analytics_service.get_spending_by_category(
            user_id, prev_month, prev_year
        )
        
        # Nudge 1: Category spending increase
        for category, amount in category_spending.items():
            prev_amount = prev_category_spending.get(category, 0)
            if prev_amount > 0:
                increase_percent = ((amount - prev_amount) / prev_amount) * 100
                if increase_percent > 20:  # More than 20% increase
                    nudges.append({
                        'type': 'warning',
                        'title': f'{category} Spending Alert',
                        'message': f'Your {category.lower()} expenses are {increase_percent:.1f}% higher than last month (₹{amount:.2f} vs ₹{prev_amount:.2f})',
                        'priority': 'high' if increase_percent > 50 else 'medium'
                    })
        
        # Nudge 2: Budget threshold (50% of income)
        spending_ratio = self._analytics_service.get_spending_vs_income_ratio(
            user_id, current_month, current_year
        )
        if spending_ratio >= 50:
            nudges.append({
                'type': 'info',
                'title': 'Budget Threshold Reached',
                'message': f'You\'ve spent {spending_ratio:.1f}% of your monthly income. Consider reviewing your expenses.',
                'priority': 'medium'
            })
        
        if spending_ratio >= 80:
            nudges.append({
                'type': 'warning',
                'title': 'High Spending Alert',
                'message': f'You\'ve spent {spending_ratio:.1f}% of your monthly income. You\'re approaching your budget limit.',
                'priority': 'high'
            })
        
        # Nudge 3: Savings improvement
        if mom_comparison['savings_change_percent'] > 15:
            nudges.append({
                'type': 'success',
                'title': 'Great Savings Progress!',
                'message': f'Your savings improved by {mom_comparison["savings_change_percent"]:.1f}% compared to last month. Keep it up!',
                'priority': 'low'
            })
        elif mom_comparison['savings_change_percent'] < -10:
            nudges.append({
                'type': 'warning',
                'title': 'Savings Decline',
                'message': f'Your savings decreased by {abs(mom_comparison["savings_change_percent"]):.1f}% compared to last month. Consider reviewing your spending.',
                'priority': 'medium'
            })
        
        # Nudge 4: Highest spending category recommendation
        highest_category = self._analytics_service.get_highest_spending_category(
            user_id, current_month, current_year
        )
        if highest_category['category'] and highest_category['amount'] > current_income * 0.3:
            nudges.append({
                'type': 'info',
                'title': 'Spending Focus',
                'message': f'Your highest spending category is {highest_category["category"]} (₹{highest_category["amount"]:.2f}). Consider reducing expenses in this area.',
                'priority': 'low'
            })
        
        # Nudge 5: Burn rate analysis
        burn_rate = self._analytics_service.get_burn_rate(user_id, current_month, current_year)
        days_remaining = (datetime(current_year, current_month, 1).replace(month=current_month+1 if current_month < 12 else 1, year=current_year if current_month < 12 else current_year+1) - datetime.utcnow()).days
        projected_monthly = burn_rate * 30
        
        if projected_monthly > current_income * 1.1:
            nudges.append({
                'type': 'warning',
                'title': 'Spending Rate Alert',
                'message': f'At your current daily spending rate (₹{burn_rate:.2f}/day), you\'re projected to exceed your monthly income.',
                'priority': 'high'
            })
        
        # Nudge 6: Positive reinforcement for low spending
        if spending_ratio < 30 and current_savings > 0:
            nudges.append({
                'type': 'success',
                'title': 'Excellent Financial Management',
                'message': f'You\'re spending only {spending_ratio:.1f}% of your income. Great job maintaining a healthy savings rate!',
                'priority': 'low'
            })
        
        return nudges
    
    def get_nudge_summary(self, user_id: int) -> Dict[str, Any]:
        """Get summary of nudges with statistics"""
        nudges = self.generate_nudges(user_id)
        
        high_priority = [n for n in nudges if n['priority'] == 'high']
        medium_priority = [n for n in nudges if n['priority'] == 'medium']
        low_priority = [n for n in nudges if n['priority'] == 'low']
        
        return {
            'total_nudges': len(nudges),
            'high_priority': len(high_priority),
            'medium_priority': len(medium_priority),
            'low_priority': len(low_priority),
            'nudges': nudges
        }

