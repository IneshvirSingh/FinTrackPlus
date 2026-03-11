from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, Response
from datetime import datetime
import json
import os

from config import Config
from utils.db import db                        
from models.base_model import Base
from models.user import User, Admin
from models.transaction import Income, Expense
from models.category import Category
from models.monthly_report import MonthlyReport

from services.auth_service import AuthService
from services.transaction_service import TransactionService
from services.category_service import CategoryService
from services.report_service import ReportService
from services.analytics_service import AnalyticsService
from services.nudging_engine import NudgingEngine

from utils.csv_exporter import CSVExporter
from utils.formatting import format_inr

app = Flask(__name__)
app.config.from_object(Config)
app.jinja_env.filters["inr"] = format_inr

db.init_app(app)

with app.app_context():
    Base.metadata.create_all(db.engine)
    
    
    try:
        from sqlalchemy import inspect, text
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('monthly_reports')]
        if 'budget' not in columns:
            db.session.execute(text('ALTER TABLE monthly_reports ADD COLUMN budget FLOAT DEFAULT 0.0'))
            db.session.commit()
    except Exception as e:
        pass

    category_service = CategoryService(db.session)
    category_service.initialize_default_categories()

    existing_admin = db.session.query(User).filter_by(username="admin").first()
    if not existing_admin:
        admin = Admin(
            username='admin',
            email='admin@fintrack.com',
            password='admin123',
            first_name='System',
            last_name='Administrator'
        )
        db.session.add(admin)
        db.session.commit()


def get_current_user():
    """Get current logged in user"""
    if 'user_id' in session:
        auth_service = AuthService(db.session)
        return auth_service.get_user_by_id(session['user_id'])
    return None

def require_login(f):
    """Decorator to require login"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def require_admin(f):
    """Decorator to require admin"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        user = get_current_user()
        if not user or getattr(user, "is_admin", False) is False:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@app.route('/')
def landing():
    """Landing page"""
    return render_template('landing.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        
        auth_service = AuthService(db.session)
        user = auth_service.register_user(username, email, password, first_name, last_name)
        
        if user:
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username or email already exists.', 'danger')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        auth_service = AuthService(db.session)
        user = auth_service.login(username, password)
        
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash(f'Welcome back, {user.username}!', 'success')
            
            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('landing'))

@app.route('/dashboard')
@require_login
def dashboard():
    """User dashboard"""
    user = get_current_user()
    now = datetime.utcnow()
    
    transaction_service = TransactionService(db.session)
    analytics_service = AnalyticsService(db.session)
    report_service = ReportService(db.session)
    
    current_income = transaction_service.get_total_income(user.id, now.month, now.year)
    current_expenses = transaction_service.get_total_expenses(user.id, now.month, now.year)
    current_savings = current_income - current_expenses
    recent_transactions = transaction_service.get_user_transactions(user.id)[:10]
    category_spending = analytics_service.get_spending_by_category(user.id, now.month, now.year)
    mom_comparison = analytics_service.get_month_over_month_comparison(user.id, now.month, now.year)
    
    usage = report_service.get_budget_usage(user.id, now.month, now.year)
    if usage["budget"] > 0 and usage["percent"] >= 80:
        flash("⚠ You have used 80% of your monthly budget!", "warning")
    
    return render_template('dashboard.html',
                         user=user,
                         current_income=current_income,
                         current_expenses=current_expenses,
                         current_savings=current_savings,
                         recent_transactions=recent_transactions,
                         category_spending=category_spending,
                         mom_comparison=mom_comparison)

@app.route('/add_income', methods=['GET', 'POST'])
@require_login
def add_income():
    """Add income transaction"""
    user = get_current_user()
    
    if request.method == 'POST':
        amount = float(request.form.get('amount'))
        description = request.form.get('description')
        source = request.form.get('source')
        
        transaction_service = TransactionService(db.session)
        transaction_service.add_income(user.id, amount, description, source)
        
        flash('Income added successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_income.html', user=user)

@app.route('/add_expense', methods=['GET', 'POST'])
@require_login
def add_expense():
    """Add expense transaction"""
    user = get_current_user()
    category_service = CategoryService(db.session)
    categories = category_service.get_all_categories()
    
    if request.method == 'POST':
        amount = float(request.form.get('amount'))
        category_id = int(request.form.get('category_id'))
        description = request.form.get('description')
        
        transaction_service = TransactionService(db.session)
        transaction_service.add_expense(user.id, amount, category_id, description)
        
        flash('Expense added successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_expense.html', user=user, categories=categories)

@app.route('/transactions')
@require_login
def transactions():
    """View all transactions"""
    user = get_current_user()
    transaction_service = TransactionService(db.session)
    category_service = CategoryService(db.session)
    
    category_id = request.args.get('category', type=int)
    sort_by = request.args.get('sort', '')
    search = request.args.get('search', '')
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    
    if month and year:
        all_transactions = transaction_service.get_monthly_transactions(user.id, month, year)
    else:
        all_transactions = transaction_service.filter_transactions(
            user.id, 
            category_id=category_id,
            sort_by=sort_by if sort_by else None,
            search=search if search else None
        )
    
    categories = category_service.get_all_categories()
    
    return render_template('transactions.html', 
                         user=user, 
                         transactions=all_transactions,
                         categories=categories)

@app.route('/analytics')
@require_login
def analytics():
    """Analytics page"""
    user = get_current_user()
    now = datetime.utcnow()
    
    analytics_service = AnalyticsService(db.session)
    transaction_service = TransactionService(db.session)
    
    category_spending = analytics_service.get_spending_by_category(user.id, now.month, now.year)
    highest_category = analytics_service.get_highest_spending_category(user.id, now.month, now.year)
    mom_comparison = analytics_service.get_month_over_month_comparison(user.id, now.month, now.year)
    avg_savings = analytics_service.get_average_savings(user.id, 3)
    burn_rate = analytics_service.get_burn_rate(user.id, now.month, now.year)
    spending_ratio = analytics_service.get_spending_vs_income_ratio(user.id, now.month, now.year)
    
    incomes = [i.to_dict() for i in transaction_service.get_user_incomes(user.id)]
    expenses = [e.to_dict() for e in transaction_service.get_user_expenses(user.id)]

    
    return render_template('analytics.html',
                         user=user,
                         category_spending=category_spending,
                         highest_category=highest_category,
                         mom_comparison=mom_comparison,
                         avg_savings=avg_savings,
                         burn_rate=burn_rate,
                         spending_ratio=spending_ratio,
                         incomes=incomes,
                         expenses=expenses)

@app.route('/nudges')
@require_login
def nudges():
    """Behavioral nudges page"""
    user = get_current_user()
    
    nudging_engine = NudgingEngine(db.session)
    nudge_summary = nudging_engine.get_nudge_summary(user.id)
    
    return render_template('nudges.html', 
                         user=user, 
                         nudge_summary=nudge_summary)

@app.route('/export_report')
@require_login
def export_report():
    """Export monthly report as CSV"""
    user = get_current_user()
    now = datetime.utcnow()
    
    month = request.args.get('month', type=int, default=now.month)
    year = request.args.get('year', type=int, default=now.year)
    
    report_service = ReportService(db.session)
    report_data = report_service.get_report_data(user.id, month, year)
    
    csv_exporter = CSVExporter()
    csv_content = csv_exporter.export_monthly_report(report_data)
    
    filename = f"monthly_report_{year}_{month:02d}.csv"
    
    return Response(
        csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )

@app.route('/transaction/<int:id>/edit', methods=['GET', 'POST'])
@require_login
def edit_transaction(id):
    """Edit transaction"""
    user = get_current_user()
    transaction_service = TransactionService(db.session)
    category_service = CategoryService(db.session)
    
    transaction = transaction_service.get_transaction(id, user.id)
    if not transaction:
        flash('Transaction not found or access denied.', 'danger')
        return redirect(url_for('transactions'))
    
    if request.method == 'POST':
        try:
            if isinstance(transaction, Income):
                amount = float(request.form.get('amount'))
                description = request.form.get('description')
                source = request.form.get('source')
                transaction_service.update_income(id, user.id, amount, description, source)
            else:  
                amount = float(request.form.get('amount'))
                category_id = int(request.form.get('category_id'))
                description = request.form.get('description')
                transaction_service.update_expense(id, user.id, amount, category_id, description)
            
            flash('Transaction updated successfully!', 'success')
            return redirect(url_for('transactions'))
        except Exception as e:
            flash(f'Error updating transaction: {str(e)}', 'danger')
    
    categories = category_service.get_all_categories()
    return render_template('edit_transaction.html', 
                         user=user, 
                         transaction=transaction,
                         categories=categories)

@app.route('/transaction/<int:id>/delete', methods=['POST'])
@require_login
def delete_transaction(id):
    """Delete transaction"""
    user = get_current_user()
    transaction_service = TransactionService(db.session)
    
    transaction = transaction_service.get_transaction(id, user.id)
    if not transaction:
        flash('Transaction not found or access denied.', 'danger')
        return redirect(url_for('transactions'))
    
    if transaction_service.delete_transaction(id):
        flash('Transaction deleted successfully!', 'success')
    else:
        flash('Error deleting transaction.', 'danger')
    
    return redirect(url_for('transactions'))

@app.route('/toggle_theme', methods=['POST'])
def toggle_theme():
    current = session.get('theme', 'light')
    session['theme'] = 'dark' if current == 'light' else 'light'
    return ('OK', 200)


@app.route('/budget', methods=['GET', 'POST'])
@require_login
def budget():
    """Monthly budget management"""
    user = get_current_user()
    now = datetime.utcnow()
    
    report_service = ReportService(db.session)
    
    if request.method == 'POST':
        amount = float(request.form.get('budget', 0))
        report_service.set_monthly_budget(user.id, now.month, now.year, amount)
        flash("Budget updated!", "success")
        return redirect(url_for('budget'))
    
    usage = report_service.get_budget_usage(user.id, now.month, now.year)
    
    return render_template('budget.html', user=user, usage=usage)


@app.route('/admin/dashboard')
@require_admin
def admin_dashboard():
    """Admin dashboard"""
    user = get_current_user()
    
    analytics_service = AnalyticsService(db.session)
    stats = analytics_service.get_system_statistics()
    
    return render_template('admin_dashboard.html', user=user, stats=stats)

@app.route('/admin/users')
@require_admin
def admin_users():
    """Admin users management"""
    user = get_current_user()
    
    from repositories.user_repository import UserRepository
    user_repository = UserRepository(db.session)
    all_users = user_repository.find_all()
    
    users = []
    for u in all_users:
        try:
            users.append(u.to_dict())
        except:
            users.append({
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "is_admin": getattr(u, "is_admin", False),
                "first_name": getattr(u, "first_name", None),
                "last_name": getattr(u, "last_name", None),
                "full_name": getattr(u, "full_name", u.username),
                "created_at": u.created_at.isoformat() if hasattr(u, 'created_at') and u.created_at else None
            })
    
    return render_template('admin_users.html', 
                         user=user, 
                         users=users)

@app.route('/admin/reports')
@require_admin
def admin_reports():
    """Admin reports"""
    user = get_current_user()
    
    analytics_service = AnalyticsService(db.session)
    stats = analytics_service.get_system_statistics()
    
    from repositories.user_repository import UserRepository
    from repositories.transaction_repository import TransactionRepository
    
    user_repository = UserRepository(db.session)
    transaction_repository = TransactionRepository(db.session)
    
    all_users = user_repository.find_all()
    recent_transactions = transaction_repository.get_all_transactions()[:50]
    
    users = []
    for u in all_users:
        try:
            users.append(u.to_dict())
        except:
            users.append({
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "is_admin": getattr(u, "is_admin", False),
                "full_name": getattr(u, "full_name", u.username)
            })
 
    transactions = []
    for t in recent_transactions:
        try:
            transactions.append(t.to_dict())
        except:
            transactions.append({
                "id": t.id,
                "user_id": t.user_id,
                "amount": float(t.amount) if t.amount else 0.0,
                "transaction_type": t.get_transaction_type() if hasattr(t, 'get_transaction_type') else 'unknown',
                "category_id": getattr(t, "category_id", None),
                "category_name": t.category.name if hasattr(t, 'category') and t.category else "N/A",
                "transaction_date": t.transaction_date.isoformat() if hasattr(t, 'transaction_date') and t.transaction_date else None,
                "description": getattr(t, "description", None)
            })
    
    return render_template('admin_reports.html',
                         user=user,
                         stats=stats,
                         users=users,
                         transactions=transactions)

@app.route('/admin/export_system_report')
@require_admin
def admin_export_system_report():
    """Export system-wide report as CSV"""
    from repositories.user_repository import UserRepository
    from repositories.transaction_repository import TransactionRepository
    
    user_repository = UserRepository(db.session)
    transaction_repository = TransactionRepository(db.session)
    
    analytics_service = AnalyticsService(db.session)
    stats = analytics_service.get_system_statistics()
    
    all_users = user_repository.find_all()
    recent_transactions = transaction_repository.get_all_transactions()[:100]
    
    csv_exporter = CSVExporter()
    csv_content = csv_exporter.export_system_report(
        [u.to_dict() for u in all_users],
        stats,
        [t.to_dict() for t in recent_transactions]
    )
    
    filename = f"system_report_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    
    return Response(
        csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5002)

