# Class Design Documentation

## Overview

This document describes all classes in the FinTrack+ system, organized by package.

## Models Package

### 1. BaseModel (Abstract)
**Location:** `models/base_model.py`

**Purpose:** Abstract base class for all models providing common fields and methods.

**Attributes:**
- `id` (Integer): Primary key
- `created_at` (DateTime): Creation timestamp
- `updated_at` (DateTime): Last update timestamp

**Methods:**
- `describe()` (abstract): Must be implemented by subclasses
- `to_dict()`: Converts model to dictionary

**OOP Principle:** Abstraction

---

### 2. User
**Location:** `models/user.py`

**Purpose:** Represents a user in the system with authentication capabilities.

**Inheritance:** Inherits from `BaseModel`

**Attributes:**
- `username` (String): Unique username
- `email` (String): Unique email address
- `_password_hash` (String): Private password hash (encapsulation)
- `is_admin` (Boolean): Admin flag
- `first_name` (String): User's first name
- `last_name` (String): User's last name

**Methods:**
- `set_password(password)`: Encapsulated method to hash and set password
- `check_password(password)`: Encapsulated method to verify password
- `password_hash` (property): Read-only getter for password hash
- `full_name` (property): Computed property returning full name
- `describe()`: Returns user description
- `to_dict()`: Converts user to dictionary (excludes password)

**OOP Principles:** Encapsulation (private `_password_hash`), Inheritance

---

### 3. Admin
**Location:** `models/user.py`

**Purpose:** Admin user with additional privileges.

**Inheritance:** Inherits from `User`

**Methods:**
- `can_manage_users()`: Returns True (admin capability)
- `can_view_system_stats()`: Returns True (admin capability)
- `describe()`: Overrides parent method

**OOP Principle:** Inheritance, Polymorphism (method overriding)

---

### 4. Transaction (Abstract)
**Location:** `models/transaction.py`

**Purpose:** Abstract base class for all financial transactions.

**Inheritance:** Inherits from `BaseModel`

**Attributes:**
- `amount` (Float): Transaction amount
- `description` (String): Transaction description
- `transaction_date` (DateTime): Transaction date
- `user_id` (Integer): Foreign key to User
- `category_id` (Integer): Foreign key to Category (optional)

**Methods:**
- `compute_amount()` (abstract): Must be implemented by subclasses
- `get_transaction_type()` (abstract): Must return transaction type
- `describe()`: Returns transaction description
- `to_dict()`: Converts transaction to dictionary

**OOP Principle:** Abstraction, Polymorphism

---

### 5. Income
**Location:** `models/transaction.py`

**Purpose:** Represents an income transaction.

**Inheritance:** Inherits from `Transaction`

**Attributes:**
- `source` (String): Income source (e.g., Salary, Freelance)

**Methods:**
- `compute_amount()`: Returns positive amount (polymorphism)
- `get_transaction_type()`: Returns "income"
- `describe()`: Overrides parent method with source information

**OOP Principle:** Inheritance, Polymorphism

---

### 6. Expense
**Location:** `models/transaction.py`

**Purpose:** Represents an expense transaction.

**Inheritance:** Inherits from `Transaction`

**Methods:**
- `compute_amount()`: Returns negative amount for calculations (polymorphism)
- `get_transaction_type()`: Returns "expense"
- `describe()`: Overrides parent method with category information

**OOP Principle:** Inheritance, Polymorphism

---

### 7. Category
**Location:** `models/category.py`

**Purpose:** Represents a transaction category.

**Inheritance:** Inherits from `BaseModel`

**Attributes:**
- `name` (String): Category name (unique)
- `description` (Text): Category description
- `color` (String): Hex color code for UI

**Methods:**
- `describe()`: Returns category description
- `to_dict()`: Converts category to dictionary

**OOP Principle:** Inheritance

---

### 8. MonthlyReport
**Location:** `models/monthly_report.py`

**Purpose:** Stores generated monthly financial reports.

**Inheritance:** Inherits from `BaseModel`

**Attributes:**
- `user_id` (Integer): Foreign key to User
- `month` (Integer): Month (1-12)
- `year` (Integer): Year
- `total_income` (Float): Total income for the month
- `total_expenses` (Float): Total expenses for the month
- `net_savings` (Float): Calculated savings
- `report_data` (String): JSON string with additional data
- `generated_at` (DateTime): Report generation timestamp

**Methods:**
- `describe()`: Returns report description
- `to_dict()`: Converts report to dictionary

**OOP Principle:** Inheritance

---

## Repositories Package

### 9. BaseRepository (Abstract, Generic)
**Location:** `repositories/base_repository.py`

**Purpose:** Abstract base repository with common CRUD operations.

**Type Parameters:** `T` (bound to `BaseModel`)

**Attributes:**
- `_db_session` (Session): Database session
- `_model_class` (type): Model class type

**Methods:**
- `create(entity)` (abstract): Must be implemented by subclasses
- `find_by_id(id)`: Find entity by ID
- `find_all()`: Find all entities
- `update(entity)`: Update entity
- `delete(id)`: Delete entity by ID
- `count()`: Count total entities

**OOP Principle:** Abstraction, Generics

---

### 10. UserRepository
**Location:** `repositories/user_repository.py`

**Purpose:** Repository for User model operations.

**Inheritance:** Inherits from `BaseRepository[User]`

**Methods:**
- `create(user)`: Create new user
- `find_by_username(username)`: Find user by username
- `find_by_email(email)`: Find user by email
- `find_all_admins()`: Find all admin users
- `find_all_regular_users()`: Find all regular users

**OOP Principle:** Inheritance

---

### 11. TransactionRepository
**Location:** `repositories/transaction_repository.py`

**Purpose:** Repository for Transaction model operations.

**Inheritance:** Inherits from `BaseRepository[Transaction]`

**Methods:**
- `create(transaction)`: Create new transaction
- `find_by_user_id(user_id)`: Find all transactions for user
- `find_incomes_by_user(user_id)`: Find all income transactions
- `find_expenses_by_user(user_id)`: Find all expense transactions
- `find_by_user_and_month(user_id, month, year)`: Find monthly transactions
- `find_by_category(category_id)`: Find transactions by category
- `get_total_income_by_user(user_id, month, year)`: Calculate total income
- `get_total_expenses_by_user(user_id, month, year)`: Calculate total expenses
- `get_all_transactions()`: Get all transactions (admin)

**OOP Principle:** Inheritance

---

### 12. CategoryRepository
**Location:** `repositories/category_repository.py`

**Purpose:** Repository for Category model operations.

**Inheritance:** Inherits from `BaseRepository[Category]`

**Methods:**
- `create(category)`: Create new category
- `find_by_name(name)`: Find category by name
- `find_or_create(name, description, color)`: Find or create category

**OOP Principle:** Inheritance

---

### 13. ReportRepository
**Location:** `repositories/report_repository.py`

**Purpose:** Repository for MonthlyReport model operations.

**Inheritance:** Inherits from `BaseRepository[MonthlyReport]`

**Methods:**
- `create(report)`: Create new report
- `find_by_user_and_month(user_id, month, year)`: Find specific report
- `find_all_by_user(user_id)`: Find all user reports
- `find_all_reports()`: Find all reports (admin)

**OOP Principle:** Inheritance

---

## Services Package

### 14. AuthService
**Location:** `services/auth_service.py`

**Purpose:** Handles user authentication and registration.

**Dependencies:** `UserRepository`

**Methods:**
- `register_user(username, email, password, first_name, last_name)`: Register new user
- `login(username, password)`: Authenticate user
- `get_user_by_id(user_id)`: Get user by ID
- `is_admin(user)`: Check if user is admin

**OOP Principle:** Service Layer Pattern

---

### 15. TransactionService
**Location:** `services/transaction_service.py`

**Purpose:** Handles transaction operations.

**Dependencies:** `TransactionRepository`, `CategoryRepository`

**Methods:**
- `add_income(user_id, amount, description, source, date)`: Add income
- `add_expense(user_id, amount, category_id, description, date)`: Add expense
- `get_user_transactions(user_id)`: Get all user transactions
- `get_user_incomes(user_id)`: Get all user incomes
- `get_user_expenses(user_id)`: Get all user expenses
- `get_monthly_transactions(user_id, month, year)`: Get monthly transactions
- `get_total_income(user_id, month, year)`: Get total income
- `get_total_expenses(user_id, month, year)`: Get total expenses
- `delete_transaction(transaction_id)`: Delete transaction

**OOP Principle:** Service Layer Pattern

---

### 16. CategoryService
**Location:** `services/category_service.py`

**Purpose:** Handles category operations.

**Dependencies:** `CategoryRepository`

**Methods:**
- `create_category(name, description, color)`: Create category
- `get_all_categories()`: Get all categories
- `get_category_by_id(category_id)`: Get category by ID
- `get_category_by_name(name)`: Get category by name
- `get_or_create_category(name, description, color)`: Get or create category
- `initialize_default_categories()`: Initialize default categories

**OOP Principle:** Service Layer Pattern

---

### 17. ReportService
**Location:** `services/report_service.py`

**Purpose:** Handles report generation and management.

**Dependencies:** `ReportRepository`, `TransactionService`, `AnalyticsService`

**Methods:**
- `generate_monthly_report(user_id, month, year)`: Generate or retrieve report
- `get_user_reports(user_id)`: Get all user reports
- `get_report(user_id, month, year)`: Get specific report
- `get_report_data(user_id, month, year)`: Get comprehensive report data

**OOP Principle:** Service Layer Pattern

---

### 18. AnalyticsService
**Location:** `services/analytics_service.py`

**Purpose:** Performs financial analytics and calculations.

**Dependencies:** `TransactionRepository`, `UserRepository`

**Methods:**
- `get_spending_by_category(user_id, month, year)`: Get spending breakdown
- `get_highest_spending_category(user_id, month, year)`: Get highest category
- `get_month_over_month_comparison(user_id, month, year)`: Compare months
- `get_average_savings(user_id, months)`: Calculate average savings
- `get_burn_rate(user_id, month, year)`: Calculate daily spending rate
- `get_spending_vs_income_ratio(user_id, month, year)`: Calculate ratio
- `get_system_statistics()`: Get system-wide stats (admin)

**OOP Principle:** Service Layer Pattern

---

### 19. NudgingEngine
**Location:** `services/nudging_engine.py`

**Purpose:** Generates behavioral spending insights and recommendations.

**Dependencies:** `AnalyticsService`, `TransactionService`

**Methods:**
- `generate_nudges(user_id)`: Generate all nudges for user
- `get_nudge_summary(user_id)`: Get summary with statistics

**OOP Principle:** Service Layer Pattern

---

## Utils Package

### 20. CSVExporter
**Location:** `utils/csv_exporter.py`

**Purpose:** Handles CSV file export operations.

**Methods (Static):**
- `export_monthly_report(data, filename)`: Export monthly report to CSV
- `export_system_report(users, statistics, transactions)`: Export system report
- `save_csv_to_file(csv_content, filepath)`: Save CSV to file

**OOP Principle:** Utility Class Pattern

---

## Class Count Summary

**Total Classes: 20**

- Models: 8 classes
- Repositories: 5 classes
- Services: 6 classes
- Utils: 1 class

## OOP Principles Summary

1. **Inheritance:** User→Admin, Transaction→Income/Expense, BaseRepository→All repositories, BaseModel→All models
2. **Polymorphism:** `compute_amount()`, `describe()`, `get_transaction_type()` methods
3. **Abstraction:** BaseModel, BaseRepository, Transaction (abstract classes)
4. **Encapsulation:** Private `_password_hash` in User, getter/setter methods

