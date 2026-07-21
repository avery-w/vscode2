# Python Marketplace

A full-stack marketplace application built with Flask, designed for customers, merchants, and administrators.

## Features

- User authentication and roles: customers, merchants, and admin
- Product management for merchant sellers
- Shopping cart and checkout workflows
- Order tracking and status updates
- Buyer-seller messaging
- Product reviews and merchant feedback
- Image uploads for products
- Analytics dashboards for merchants and administrators

## Quick start

1. Create a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Initialize the database:
   ```powershell
   set FLASK_APP=run.py
   flask db init
   flask db migrate -m "Initial schema"
   flask db upgrade
   ```
4. Run the app:
   ```powershell
   python run.py
   ```

## Notes

- Product images are saved to `marketplace/static/uploads`.
- Administrators can review users, products, and orders from the admin dashboard.
- Merchants can manage their catalog and view sales analytics.
