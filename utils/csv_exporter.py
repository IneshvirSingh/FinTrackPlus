import csv
import io
from typing import List, Dict, Any
from datetime import datetime

class CSVExporter:
    """Utility class for exporting data to CSV format"""
    
    @staticmethod
    def export_monthly_report(data: Dict[str, Any], filename: str = None) -> str:
        """Export monthly report data to CSV format"""
        if not filename:
            month = data['report']['month']
            year = data['report']['year']
            filename = f"monthly_report_{year}_{month:02d}.csv"
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Monthly Financial Report'])
        writer.writerow([f"Month: {data['report']['month']}/{data['report']['year']}"])
        writer.writerow([])
        
        # Write summary
        writer.writerow(['Summary'])
        writer.writerow(['Total Income', f"₹{data['report']['total_income']:.2f}"])
        writer.writerow(['Total Expenses', f"₹{data['report']['total_expenses']:.2f}"])
        writer.writerow(['Net Savings', f"₹{data['report']['net_savings']:.2f}"])
        writer.writerow(['Spending Ratio', f"{data['spending_ratio']:.2f}%"])
        writer.writerow(['Daily Burn Rate', f"₹{data['burn_rate']:.2f}"])
        writer.writerow([])
        
        # Write category breakdown
        writer.writerow(['Category Spending Breakdown'])
        writer.writerow(['Category', 'Amount'])
        for category, amount in data['category_spending'].items():
            writer.writerow([category, f"₹{amount:.2f}"])
        writer.writerow([])
        
        # Write transactions
        writer.writerow(['Transactions'])
        writer.writerow(['Date', 'Type', 'Amount', 'Category', 'Description'])
        for transaction in data['transactions']:
            date = transaction.get('transaction_date', '')
            if date:
                try:
                    date_obj = datetime.fromisoformat(date.replace('Z', '+00:00'))
                    date = date_obj.strftime('%Y-%m-%d')
                except:
                    pass
            
            writer.writerow([
                date,
                transaction.get('transaction_type', ''),
                f"₹{transaction.get('amount', 0):.2f}",
                transaction.get('category', {}).get('name', 'N/A') if isinstance(transaction.get('category'), dict) else 'N/A',
                transaction.get('description', '')
            ])
        
        csv_content = output.getvalue()
        output.close()
        
        return csv_content
    
    @staticmethod
    def export_system_report(users: List[Dict], statistics: Dict[str, Any], 
                            transactions: List[Dict] = None) -> str:
        """Export system-wide report for admin"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['FinTrack+ System Report'])
        writer.writerow([f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}"])
        writer.writerow([])
        
        # Write statistics
        writer.writerow(['System Statistics'])
        writer.writerow(['Total Users', statistics.get('total_users', 0)])
        writer.writerow(['Total Transactions', statistics.get('total_transactions', 0)])
        writer.writerow(['Total Income', f"₹{statistics.get('total_income', 0):.2f}"])
        writer.writerow(['Total Expenses', f"₹{statistics.get('total_expenses', 0):.2f}"])
        writer.writerow(['Average Expense per User', f"₹{statistics.get('average_expense_per_user', 0):.2f}"])
        writer.writerow([])
        
        # Write users
        writer.writerow(['Users'])
        writer.writerow(['ID', 'Username', 'Email', 'Full Name', 'Is Admin'])
        for user in users:
            writer.writerow([
                user.get('id', ''),
                user.get('username', ''),
                user.get('email', ''),
                user.get('full_name', ''),
                'Yes' if user.get('is_admin', False) else 'No'
            ])
        writer.writerow([])
        
        # Write transactions if provided
        if transactions:
            writer.writerow(['Recent Transactions'])
            writer.writerow(['ID', 'User', 'Type', 'Amount', 'Date', 'Category', 'Description'])
            for transaction in transactions[:100]:  # Limit to 100 most recent
                # Safely get category name
                category_name = transaction.get('category_name', 'N/A')
                if not category_name or category_name == 'N/A':
                    if isinstance(transaction.get('category'), dict):
                        category_name = transaction.get('category', {}).get('name', 'N/A')
                    else:
                        category_name = 'N/A'
                
                # Safely get user
                user_name = 'N/A'
                if isinstance(transaction.get('user'), dict):
                    user_name = transaction.get('user', {}).get('username', 'N/A')
                elif transaction.get('user_id'):
                    user_name = f"User ID: {transaction.get('user_id')}"
                
                writer.writerow([
                    transaction.get('id', ''),
                    user_name,
                    transaction.get('transaction_type', ''),
                    f"₹{transaction.get('amount', 0):.2f}",
                    transaction.get('transaction_date', ''),
                    category_name,
                    transaction.get('description', '')
                ])
        
        csv_content = output.getvalue()
        output.close()
        
        return csv_content
    
    @staticmethod
    def save_csv_to_file(csv_content: str, filepath: str) -> bool:
        """Save CSV content to file"""
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                f.write(csv_content)
            return True
        except Exception as e:
            print(f"Error saving CSV file: {e}")
            return False

