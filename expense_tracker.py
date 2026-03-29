#!/usr/bin/env python3
"""
Expense Tracker App for a team of 3 users.
Features:
- Add expense (amount, description, reimbursed status)
- View own expenses
- Update reimbursed status of own expenses
- Email notification simulation when expense is added
"""

import json
import os
import sys
import argparse
from datetime import datetime

# Configuration
TEAM_USERS = ['user1', 'user2', 'user3']
EXPENSES_FILE = 'expenses.json'

def load_expenses():
    """Load expenses from JSON file."""
    if not os.path.exists(EXPENSES_FILE):
        return []
    with open(EXPENSES_FILE, 'r') as f:
        return json.load(f)

def save_expenses(expenses):
    """Save expenses to JSON file."""
    with open(EXPENSES_FILE, 'w') as f:
        json.dump(expenses, f, indent=2)

def simulate_email_notification(expense):
    """Simulate sending email notification to all team members."""
    print("\n" + "="*50)
    print("EMAIL NOTIFICATION SENT TO ALL TEAM MEMBERS")
    print("="*50)
    print(f"From: {expense['user']}")
    print(f"Amount: ${expense['amount']:.2f}")
    print(f"Description: {expense['description']}")
    print(f"Reimbursed: {expense['reimbursed']}")
    print(f"Time: {expense['timestamp']}")
    print("="*50 + "\n")

def add_expense(current_user, args):
    """Add a new expense."""
    expenses = load_expenses()
    
    # Generate ID
    expense_id = 1
    if expenses:
        expense_id = max(exp['id'] for exp in expenses) + 1
    
    # Create expense
    expense = {
        'id': expense_id,
        'user': current_user,
        'amount': float(args.amount),
        'description': args.description,
        'reimbursed': args.reimbursed.lower(),
        'timestamp': datetime.now().isoformat()
    }
    
    # Validate reimbursed status
    if expense['reimbursed'] not in ['yes', 'no']:
        print("Error: Reimbursed status must be 'yes' or 'no'")
        return
    
    # Add expense
    expenses.append(expense)
    save_expenses(expenses)
    
    # Simulate email notification
    simulate_email_notification(expense)
    
    print(f"Expense added successfully with ID: {expense_id}")

def list_expenses(current_user, args):
    """List expenses for the current user."""
    expenses = load_expenses()
    user_expenses = [exp for exp in expenses if exp['user'] == current_user]
    
    if not user_expenses:
        print(f"No expenses found for {current_user}.")
        return
    
    print(f"\nExpenses for {current_user}:")
    print("-" * 80)
    for exp in user_expenses:
        print(f"ID: {exp['id']}")
        print(f"Amount: ${exp['amount']:.2f}")
        print(f"Description: {exp['description']}")
        print(f"Reimbursed: {exp['reimbursed']}")
        print(f"Time: {exp['timestamp']}")
        print("-" * 80)

def update_expense(current_user, args):
    """Update reimbursed status of an expense."""
    expenses = load_expenses()
    
    # Find expense
    expense = None
    for exp in expenses:
        if exp['id'] == args.id and exp['user'] == current_user:
            expense = exp
            break
    
    if not expense:
        print(f"Error: Expense with ID {args.id} not found or not owned by {current_user}.")
        return
    
    # Update reimbursed status
    if args.reimbursed.lower() not in ['yes', 'no']:
        print("Error: Reimbursed status must be 'yes' or 'no'")
        return
    
    expense['reimbursed'] = args.reimbursed.lower()
    expense['timestamp'] = datetime.now().isoformat()  # Update timestamp
    
    save_expenses(expenses)
    print(f"Expense ID {args.id} updated successfully.")

def main():
    parser = argparse.ArgumentParser(description='Expense Tracker for Team')
    parser.add_argument('user', choices=TEAM_USERS, help='Current user')
    parser.add_argument('command', choices=['add', 'list', 'update'], help='Command to execute')
    
    # Add command arguments
    parser.add_argument('--amount', type=float, help='Amount of expense (for add command)')
    parser.add_argument('--description', type=str, help='Description of expense (for add command)')
    parser.add_argument('--reimbursed', type=str, choices=['yes', 'no'], help='Reimbursed status (yes/no)')
    parser.add_argument('--id', type=int, help='Expense ID (for update command)')
    
    args = parser.parse_args()
    
    if args.command == 'add':
        if not all([args.amount, args.description, args.reimbursed]):
            print("Error: For add command, --amount, --description, and --reimbursed are required.")
            return
        add_expense(args.user, args)
    elif args.command == 'list':
        list_expenses(args.user, args)
    elif args.command == 'update':
        if not all([args.id, args.reimbursed]):
            print("Error: For update command, --id and --reimbursed are required.")
            return
        update_expense(args.user, args)

if __name__ == '__main__':
    main()