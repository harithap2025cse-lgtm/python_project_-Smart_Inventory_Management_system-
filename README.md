# Smart Inventory Management System

A web-based inventory and order management application built with Django. The system helps administrators maintain product records, monitor stock levels, process orders, and review sales information through a dashboard.

## Features

### 1. User Authentication and Roles
- User registration and login.
- Session-based authentication using Django's authentication system.
- Separate dashboards for administrators and regular users.
- Logout through a protected POST request.
- Only an existing administrator can create another administrator account.
- Regular users cannot access administrator-only order and report pages.

### 2. Product and Inventory Management
- Add, update, and delete product records (administrator only).
- Store product name, category, quantity, price, and reorder level.
- View the product inventory while logged in.
- Search products by name.
- Filter products by category and low-stock status.
- Highlight products whose quantity is at or below their reorder level.
- Prevent deletion of products that are referenced by existing orders.

### 3. Order Management
- Create orders by selecting a product and entering a quantity.
- Check available stock before placing an order.
- Automatically deduct the ordered quantity from inventory.
- Store the product's unit price at the time the order is created.
- Calculate each order's total from its recorded unit price and quantity.
- Delete an order and restore its quantity to inventory.
- Search orders and filter them by date range.
- View the total sales value for the displayed orders.

### 4. Dashboard and Reports
- Display total stock quantity, number of products, and low-stock product count.
- Show inventory charts on the dashboards.
- Provide an administrator-only sales report.
- View sales for all dates, a selected day, or a selected month.
- Display a chart of product quantities sold and the corresponding sales total.

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, Django |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Charts | Chart.js |
| Authentication | Django built-in authentication and sessions |
| Styling | Custom CSS |

## User Roles and Permissions

| Feature | Administrator | Regular User |
|---|---:|---:|
| View dashboard | Yes | Yes |
| View inventory | Yes | Yes |
| Search and filter products | Yes | Yes |
| Add products | Yes | No |
| Edit products | Yes | No |
| Delete products | Yes | No |
| View orders | Yes | No |
| Create orders | Yes | No |
| Delete orders | Yes | No |
| View sales reports | Yes | No |
| Register a regular account | Yes | Yes |
| Create an administrator account | Yes, while logged in | No |

An administrator is a Django user with the `is_superuser` flag enabled. A regular account is a normal Django user.

## Project Structure

```text
Smart Inventory Management System/
|
|-- inventory/
|   |-- migrations/          # Database schema migrations
|   |-- static/
|   |   `-- css/
|   |       `-- style.css    # Application styles
|   |-- templates/           # Django HTML templates
|   |-- admin.py             # Django admin configuration
|   |-- apps.py              # Inventory app configuration
|   |-- forms.py             # Product and order forms
|   |-- models.py            # Product and Order models
|   |-- tests.py             # Automated tests
|   |-- urls.py              # Inventory application routes
|   `-- views.py             # Authentication, inventory, orders and reports
|
|-- smart_inventory/
|   |-- settings.py          # Django project settings
|   |-- urls.py              # Main URL configuration
|   |-- asgi.py
|   `-- wsgi.py
|
|-- manage.py                # Django management commands
|-- requirements.txt         # Python dependencies
|-- README.md
`-- .gitignore
```

## Requirements

- Python 3.12 or newer.
- pip (Python package installer).
- Git (only required if cloning or pushing the project).
- A modern web browser.

The project uses SQLite, which is included with Python. You do not need to install or configure a separate database server for local development.

## Installation and Setup

### 1. Get the project

Clone the GitHub repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd <PROJECT_FOLDER>
```

Alternatively, extract the project ZIP and open the folder containing `manage.py` in VS Code.

### 2. Check Python

```bash
python --version
```

Use Python 3.12 or newer.

### 3. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks virtual-environment activation, run this in the current terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Create the database tables

```bash
python manage.py migrate
```

This creates the local SQLite database file (`db.sqlite3`) and applies the project's migrations.

### 6. Create an administrator account

For a fresh installation, create the first administrator account:

```bash
python manage.py createsuperuser
```

Follow the prompts to enter a username, email address (if requested), and password.

You can then start the application and sign in using this account. Regular users can register from the application's signup page.

### 7. Run the development server

```bash
python manage.py runserver
```

Open the application in your browser:

**http://127.0.0.1:8000/**

The root page redirects logged-in users to the appropriate dashboard and unauthenticated visitors to the login page.

To stop the development server, press `Ctrl+C` in the terminal.

## Application Routes

| Route | Purpose | Access |
|---|---|---|
| `/` | Redirect to the appropriate dashboard or login | Public entry |
| `/login/` | Sign in | Public |
| `/signup/` | Register an account | Public; admin creation is restricted |
| `/logout/` | Log out | Authenticated users; POST |
| `/admin-dashboard/` | Administrator dashboard | Administrator |
| `/user-dashboard/` | User dashboard | Authenticated user |
| `/inventory/` | View and filter products | Authenticated users |
| `/add/` | Add a product | Administrator |
| `/update/<id>/` | Update a product | Administrator |
| `/delete/<id>/` | Delete a product | Administrator; POST |
| `/orders/` | View and search orders | Administrator |
| `/create-order/` | Create an order | Administrator |
| `/delete-order/<id>/` | Delete an order and restore stock | Administrator; POST |
| `/reports/` | View sales reports | Administrator |
| `/admin/` | Django administration site | Django staff/superuser account |

## Running Tests

Run the automated test suite:

```bash
python manage.py test
```

The tests cover key inventory and order behaviour, access permissions, stock updates, order price history, and protection against users assigning themselves administrator privileges.

You can also run Django's configuration checks:

```bash
python manage.py check
```

## Important Behaviour

- A product is considered low in stock when its quantity is less than or equal to its configured reorder level.
- An order records the product's unit price when the order is placed. Later changes to the product price do not change the historical order total.
- An order cannot be placed when the requested quantity exceeds available stock.
- Deleting an order restores the ordered quantity to the product's stock.
- A product with existing orders cannot be deleted because the order's product relationship uses protected deletion.
- Product search and the order date-range filters are applied in the browser to the records displayed by the page.
- The sales report's day and month filters are applied to the order data provided to the page.

## Configuration and Security Notes

The current settings are intended for local development:

- `DEBUG` defaults to `True`.
- `SECRET_KEY` has a development-only fallback value.
- `ALLOWED_HOSTS` defaults to `127.0.0.1,localhost`.
- The application uses a local SQLite database.

For deployment, set a unique secret key through the `SECRET_KEY` environment variable, set `DEBUG` to `False`, and configure `ALLOWED_HOSTS` with the actual host names. Do not publish secret keys, passwords, or a database containing personal or account information.

The project settings read `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` from environment variables. The `.env` entry in `.gitignore` does not by itself load a `.env` file; configure environment variables in your shell or deployment environment unless dotenv loading is added to the project.

## Database and Git

The local SQLite database is stored in `db.sqlite3`. It is useful for local development but should not be committed to a public repository. The `.gitignore` file includes `db.sqlite3`, `venv/`, Python cache files, and `.env`.

If `db.sqlite3` was committed previously, adding it to `.gitignore` is not enough to stop Git tracking it. Remove it from the Git index before committing the updated project:

```bash
git rm --cached db.sqlite3
```

This stops tracking the database in the next commit but does not erase it from earlier Git history. If the database contained real user information or password hashes and the repository is public, review the repository history and consider replacing the exposed credentials and cleaning the history before sharing it further.

## Future Improvements

Possible future enhancements include:
- Exporting inventory and sales reports.
- Adding supplier and purchase management.
- Adding pagination for large product and order lists.
- Introducing more detailed audit logs.
- Preparing production deployment settings and static-file configuration.

## License

No license has currently been specified for this project. Add a license file if you intend to allow others to reuse, modify, or distribute the code.
