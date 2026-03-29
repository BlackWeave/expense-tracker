#!/usr/bin/env python3
"""
Expense Tracker Web App for a team of 3 users.
Features:
- Add expense (amount, description, reimbursed status)
- View own expenses
- Update reimbursed status of own expenses
- Email notification simulation when expense is added
- Persistent storage using SQLite
- Web UI with Bootstrap styling
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

# Configuration
app = Flask(__name__)
app.config['SECRET_KEY'] = 'expense-tracker-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Team users with passwords (in production, use hashed passwords!)
USER_CREDENTIALS = {
    'Pulkit': 'password1',
    'Shidhit': 'password2', 
    'Raghav': 'password3'
}

# Expense Model
class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    reimbursed = db.Column(db.String(3), nullable=False)  # 'yes' or 'no'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Expense {self.id} - {self.user}: ${self.amount}>'

# Create tables
with app.app_context():
    db.create_all()

def simulate_email_notification(expense):
    """Simulate sending email notification to all team members."""
    print("\n" + "="*50)
    print("EMAIL NOTIFICATION SENT TO ALL TEAM MEMBERS")
    print("="*50)
    print(f"From: {expense.user}")
    print(f"Amount: ₹{expense.amount:.2f}")
    print(f"Description: {expense.description}")
    print(f"Reimbursed: {expense.reimbursed}")
    print(f"Time: {expense.timestamp}")
    print("="*50 + "\n")

@app.before_request
def require_user():
    """Ensure user is selected before accessing any route except index, set_user, login, and static."""
    if request.endpoint in ['index', 'set_user', 'login', 'static']:
        return
    if 'user' not in session:
        return redirect(url_for('index'))

@app.route('/')
def index():
    """Show user selection page."""
    return render_template('index.html', users=list(USER_CREDENTIALS.keys()))

@app.route('/set_user', methods=['POST'])
def set_user():
    """Set the current user in session."""
    user = request.form.get('user')
    if user in USER_CREDENTIALS:
        session['pending_user'] = user
        return redirect(url_for('login'))
    flash('Invalid user selected', 'error')
    return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login with password."""
    if request.method == 'POST':
        password = request.form.get('password')
        pending_user = session.get('pending_user')
        
        if pending_user and pending_user in USER_CREDENTIALS:
            if USER_CREDENTIALS[pending_user] == password:
                session['user'] = pending_user
                session.pop('pending_user', None)
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid password', 'error')
        else:
            flash('Invalid session', 'error')
    
    return render_template('login.html', pending_user=session.get('pending_user'))

@app.route('/dashboard')
def dashboard():
    """Display all expenses, but current user can only edit their own."""
    # Show all expenses for all users
    expenses = Expense.query.order_by(Expense.timestamp.desc()).all()
    return render_template('dashboard.html', expenses=expenses, user=session['user'])

@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    """Add a new expense."""
    if request.method == 'POST':
        try:
            amount = float(request.form['amount'])
            description = request.form['description'].strip()
            reimbursed = request.form['reimbursed']

            # Validate
            if amount <= 0:
                flash('Amount must be greater than zero', 'error')
                return render_template('add_expense.html')
            if not description:
                flash('Description is required', 'error')
                return render_template('add_expense.html')
            if reimbursed not in ['yes', 'no']:
                flash('Reimbursed status must be yes or no', 'error')
                return render_template('add_expense.html')

            # Create expense
            expense = Expense(
                user=session['user'],
                amount=amount,
                description=description,
                reimbursed=reimbursed
            )
            db.session.add(expense)
            db.session.commit()

            # Simulate email notification
            simulate_email_notification(expense)

            flash('Expense added successfully!', 'success')
            return redirect(url_for('dashboard'))
        except ValueError:
            flash('Invalid amount entered', 'error')
            return render_template('add_expense.html')
    
    return render_template('add_expense.html')

@app.route('/update/<int:expense_id>', methods=['GET', 'POST'])
def update_expense(expense_id):
    """Update expense details including amount, description, and reimbursed status."""
    expense = Expense.query.filter_by(id=expense_id, user=session['user']).first_or_404()
    
    if request.method == 'POST':
        amount = request.form['amount']
        description = request.form['description'].strip()
        reimbursed = request.form['reimbursed']
        
        # Validate
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                flash('Amount must be greater than zero', 'error')
                return render_template('update_expense.html', expense=expense)
        except ValueError:
            flash('Invalid amount entered', 'error')
            return render_template('update_expense.html', expense=expense)
            
        if not description:
            flash('Description is required', 'error')
            return render_template('update_expense.html', expense=expense)
        if reimbursed not in ['yes', 'no']:
            flash('Reimbursed status must be yes or no', 'error')
            return render_template('update_expense.html', expense=expense)
        
        # Update expense
        expense.amount = amount_float
        expense.description = description
        expense.reimbursed = reimbursed
        expense.timestamp = datetime.utcnow()
        db.session.commit()
        
        flash('Expense updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('update_expense.html', expense=expense)

@app.route('/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    """Delete an expense - only the user who added it can delete it."""
    expense = Expense.query.filter_by(id=expense_id, user=session['user']).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    """Clear user session."""
    session.pop('user', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)