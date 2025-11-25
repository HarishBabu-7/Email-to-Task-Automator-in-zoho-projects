# Splitwise Clone

A simplified clone of Splitwise, a tool for splitting expenses with friends and groups.

## Features

- User registration
- Group creation and management
- Add expenses and split them among group members
- Track balances between users
- Simple web interface

## Setup

1. **Prerequisites**
   - Python 3.7+
   - pip (Python package manager)

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your web browser and go to `http://localhost:5000`

## Usage

1. **Create Users**
   - Fill in the "Create User" form to register new users
   - Note down the user IDs that are assigned

2. **Create Groups**
   - Use the "Create Group" form to create a new group
   - Specify the user ID of the group creator

3. **Add Expenses**
   - Fill in the expense details
   - Add splits to specify how the expense should be divided
   - Click "Add Expense" to save

4. **Check Balances**
   - Enter a user ID and click "Get Balances" to see who owes whom

## API Endpoints

- `POST /api/users` - Create a new user
- `POST /api/groups` - Create a new group
- `POST /api/expenses` - Add a new expense
- `GET /api/users/<int:user_id>/balances` - Get balances for a user

## Database

The application uses SQLite and will automatically create a `splitwise.db` file in the project directory.
