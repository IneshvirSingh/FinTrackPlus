# FinTrack+: Smart Personal Finance Manager & Behavioral Spending Insights Dashboard

A comprehensive Flask-based personal finance management system with behavioral analytics and intelligent spending insights.

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Steps

1. **Clone or navigate to the project directory**
   ```bash
   cd "OOPS New project"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your browser and navigate to: `http://localhost:5000`
   - Default admin credentials:
     - Username: `admin`
     - Password: `admin123`

## 📋 Technologies Used

- **Backend Framework:** Flask 3.0.0
- **Database:** SQLite with SQLAlchemy ORM
- **Frontend:** Bootstrap 5.3.0
- **Charts:** Chart.js 4.4.0
- **Icons:** Bootstrap Icons
- **Password Hashing:** Werkzeug

## ✨ Features

### User Features
- ✅ User registration and authentication
- ✅ Add income transactions
- ✅ Add expense transactions with categorization
- ✅ View transaction history
- ✅ Dashboard with financial overview
- ✅ Analytics and charts
- ✅ Behavioral spending insights (nudges)
- ✅ Monthly report generation
- ✅ CSV export of reports

### Admin Features
- ✅ View all users
- ✅ System-wide statistics
- ✅ View all transactions
- ✅ Export system-wide analytics CSV

## 🏗️ Architecture

The project follows a clean architecture with:

- **Models:** Data models with OOP principles (inheritance, polymorphism, abstraction, encapsulation)
- **Repositories:** Data access layer with repository pattern
- **Services:** Business logic layer
- **Utils:** Utility classes for file handling and exports
- **Templates:** Jinja2 templates with Bootstrap UI

## 📁 Project Structure

```
OOPS New project/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── models/               # Data models
│   ├── base_model.py
│   ├── user.py
│   ├── transaction.py
│   ├── category.py
│   └── monthly_report.py
├── repositories/         # Data access layer
│   ├── base_repository.py
│   ├── user_repository.py
│   ├── transaction_repository.py
│   ├── category_repository.py
│   └── report_repository.py
├── services/             # Business logic
│   ├── auth_service.py
│   ├── transaction_service.py
│   ├── category_service.py
│   ├── analytics_service.py
│   ├── report_service.py
│   └── nudging_engine.py
├── utils/                # Utilities
│   └── csv_exporter.py
├── templates/            # HTML templates
│   ├── base.html
│   ├── landing.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── add_income.html
│   ├── add_expense.html
│   ├── transactions.html
│   ├── analytics.html
│   ├── nudges.html
│   ├── admin_dashboard.html
│   ├── admin_users.html
│   └── admin_reports.html
├── static/               # Static files
│   └── css/
│       └── custom.css
└── docs/                 # Documentation
    ├── README.md
    ├── CLASS_DESIGN.md
    ├── UML_DIAGRAMS.md
    └── FLOW_OF_EXECUTION.md
```

## 🎯 OOP Principles Implementation

### Inheritance
- `User` → `Admin` (Admin inherits from User)
- `Transaction` → `Income` and `Expense`
- `BaseRepository` → All repository classes
- `BaseModel` → All model classes

### Polymorphism
- `compute_amount()` method in Transaction subclasses
- `describe()` method across all models
- Repository pattern with generic base class

### Abstraction
- `BaseModel` abstract class
- `BaseRepository` abstract class
- `Transaction` abstract class

### Encapsulation
- Private `_password_hash` in User model
- Getter/setter methods for password
- Protected repository methods

## 📊 Behavioral Analytics

The system includes a sophisticated behavioral analysis engine that:

- Compares month-over-month spending
- Identifies spending patterns by category
- Calculates burn rate (daily average spending)
- Generates personalized nudges and recommendations
- Tracks savings improvements

## 📝 Default Categories

The system initializes with the following default categories:
- Food
- Travel
- Shopping
- Rent
- Utilities
- Entertainment
- Healthcare
- Education
- Other

## 🔐 Security

- Password hashing using Werkzeug
- Session management
- Admin access control
- Input validation

## 📈 Future Enhancements

- Machine learning-based spending predictions
- Budget setting and tracking
- Recurring transaction management
- Multi-currency support
- Mobile app integration
- Email notifications for nudges

## 👤 Author

Developed as a comprehensive OOP project demonstrating:
- Object-Oriented Programming principles
- Clean Architecture
- Repository Pattern
- Service Layer Pattern
- File Handling
- Database Management

## 📄 License

This project is created for educational purposes.

## 🔗 LinkedIn Post

[Add your LinkedIn post link here after publishing]

---

**Note:** This is a development version. For production use, update the `SECRET_KEY` in `config.py` and use a proper database like PostgreSQL.

