# Expense Tracker App

A simple expense tracking application for a team of 3 users with email notifications.

## Features

- Add expenses (amount, description, reimbursed status)
- View your own expenses
- Update reimbursed status of your own expenses
- Email notification simulation when an expense is added (notifies all team members)
- Each user can only update their own expenses

## Setup

1. Make sure you have Python 3 installed
2. Save the `expense_tracker.py` file
3. Run the application using the command line interface

## Usage

### Adding an Expense

```bash
python expense_tracker.py <user> add --amount <amount> --description "<description>" --reimbursed <yes/no>
```

Example:
```bash
python expense_tracker.py user1 add --amount 25.50 --description "Lunch with client" --reimbursed no
```

### Listing Your Expenses

```bash
python expense_tracker.py <user> list
```

Example:
```bash
python expense_tracker.py user1 list
```

### Updating Reimbursement Status

```bash
python expense_tracker.py <user> update --id <expense_id> --reimbursed <yes/no>
```

Example:
```bash
python expense_tracker.py user1 update --id 1 --reimbursed yes
```

## Users

The application supports three users:
- user1
- user2
- user3

Each user can only view and update their own expenses.

## Email Notifications

When an expense is added, the application simulates sending an email notification to all team members. In a real implementation, this would be replaced with actual email functionality.

## Data Storage

Expenses are stored in a JSON file named `expenses.json` in the same directory as the script.

## Limitations

This is a simplified implementation:
- Email notifications are simulated (printed to console)
- No authentication system (users are specified via command line)
- Data is stored in a local JSON file (not suitable for production)
- No persistence of notifications